#!/usr/bin/env python3
"""Replace an app's App Store screenshots through the official App Store Connect API.

Dry run by default: it checks the images, finds the app, the editable version and the
screenshot sets, and prints what it would do. Nothing changes until you pass --apply.

  python3 asc_upload.py --bundle-id com.example.app --frames out/frames \
      [--display-type APP_IPHONE_67] [--locales en-US,ja] [--backup DIR] [--apply]

Credentials come from the environment (or the matching flags), never from the repo:
  ASC_KEY_ID      the API key's ID
  ASC_ISSUER_ID   the issuer ID shown above the key list in App Store Connect
                  (Users and Access > Integrations > App Store Connect API)
  ASC_KEY_PATH    path to the AuthKey_<KEY_ID>.p8 file
Any of them not set in the environment are read from ~/.config/asc/credentials.env
(KEY=value lines; override the path with ASC_CREDENTIALS). Keep that file outside every repo.

With --apply it, per localization:
  1. downloads the screenshots already in the set to the backup folder,
  2. deletes them, uploads the new frames in order (reserve, PUT parts, commit with MD5),
  3. waits until each one is COMPLETE, then sets the order.
It never touches app previews, other display types, the build, metadata or review submission.

Needs: pip install "pyjwt[crypto]" requests pillow
"""
import argparse, datetime as dt, hashlib, os, sys, time

import requests
from pathlib import Path

API = "https://api.appstoreconnect.apple.com"
# Accepted pixel sizes per display type (portrait; landscape is the same pair swapped).
SIZES = {
    "APP_IPHONE_67": [(1320, 2868), (1290, 2796), (1260, 2736)],
    "APP_IPHONE_65": [(1284, 2778), (1242, 2688)],
    "APP_IPHONE_61": [(1206, 2622), (1179, 2556)],
    "APP_IPHONE_55": [(1242, 2208)],
    "APP_IPAD_PRO_3GEN_129": [(2064, 2752), (2048, 2732)],
    "APP_IPAD_PRO_129": [(2048, 2732)],
}
EDITABLE = {"PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED", "INVALID_BINARY"}


def die(msg):
    sys.exit(f"error: {msg}")


def preflight(frames, display_type):
    from PIL import Image
    if not 1 <= len(frames) <= 10:
        die(f"need 1 to 10 images, found {len(frames)}")
    ok = SIZES.get(display_type)
    for f in frames:
        with Image.open(f) as im:
            w, h = im.size
            if ok and (w, h) not in ok and (h, w) not in ok:
                die(f"{f.name} is {w}x{h}; {display_type} takes {', '.join(f'{a}x{b}' for a, b in ok)}")
            alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
            if alpha:
                die(f"{f.name} has an alpha channel; save it as RGB (App Store Connect rejects transparency)")
            if im.format not in ("PNG", "JPEG"):
                die(f"{f.name} is {im.format}; use PNG or JPEG")
        print(f"  ok  {f.name}  {w}x{h}")


class ASC:
    def __init__(self, key_id, issuer, key_path):
        import jwt, requests
        self.s = requests.Session()
        self.key_id, self.issuer, self.key = key_id, issuer, Path(key_path).expanduser().read_text()
        self.jwt, self.exp = jwt, 0

    def _auth(self):
        if time.time() > self.exp - 60:
            self.exp = int(time.time()) + 15 * 60
            tok = self.jwt.encode({"iss": self.issuer, "exp": self.exp, "aud": "appstoreconnect-v1"},
                                  self.key, algorithm="ES256", headers={"kid": self.key_id, "typ": "JWT"})
            self.s.headers["Authorization"] = f"Bearer {tok}"

    def req(self, method, path, **kw):
        self._auth()
        r = self.s.request(method, path if path.startswith("http") else API + path, timeout=60, **kw)
        if r.status_code >= 400:
            die(f"{method} {path} -> {r.status_code}: {r.text[:500]}")
        return r.json() if r.content else {}

    def all(self, path, params=None):
        out, url = [], path
        while url:
            j = self.req("GET", url, params=params); params = None
            out += j.get("data", []); url = j.get("links", {}).get("next")
        return out


def load_credentials_file():
    f = Path(os.environ.get("ASC_CREDENTIALS", "~/.config/asc/credentials.env")).expanduser()
    if f.is_file():
        for line in f.read_text().splitlines():
            k, sep, v = line.strip().partition("=")
            if sep and not k.startswith("#") and k.strip() not in os.environ:
                os.environ[k.strip()] = v.strip().strip('"\'')


def main():
    load_credentials_file()
    p = argparse.ArgumentParser()
    p.add_argument("--bundle-id", required=True)
    p.add_argument("--frames", required=True, type=Path, help="folder of images, uploaded in file-name order")
    p.add_argument("--display-type", default="APP_IPHONE_67")
    p.add_argument("--locales", default="all", help="comma list, or 'all' (default)")
    p.add_argument("--backup", type=Path, default=Path.home() / "Desktop" / f"asc-screenshot-backup-{dt.date.today()}")
    p.add_argument("--key-id", default=os.environ.get("ASC_KEY_ID"))
    p.add_argument("--issuer-id", default=os.environ.get("ASC_ISSUER_ID"))
    p.add_argument("--key-path", default=os.environ.get("ASC_KEY_PATH"))
    p.add_argument("--apply", action="store_true", help="actually change App Store Connect")
    a = p.parse_args()

    frames = sorted(f for f in a.frames.iterdir() if f.suffix.lower() in (".png", ".jpg", ".jpeg"))
    print(f"Preflight ({a.display_type}):"); preflight(frames, a.display_type)
    missing = [n for n, v in (("ASC_KEY_ID", a.key_id), ("ASC_ISSUER_ID", a.issuer_id), ("ASC_KEY_PATH", a.key_path)) if not v]
    if missing:
        die(f"missing {', '.join(missing)}. Ask the owner for them; the issuer ID is shown above the key list in "
            "App Store Connect > Users and Access > Integrations > App Store Connect API.")
    try:
        asc = ASC(a.key_id, a.issuer_id, a.key_path)
    except ImportError:
        die('install the dependencies first: pip install "pyjwt[crypto]" requests pillow')

    apps = asc.all("/v1/apps", {"filter[bundleId]": a.bundle_id})
    if not apps:
        die(f"no app with bundle ID {a.bundle_id}")
    app = apps[0]; print(f"App: {app['attributes']['name']} ({app['id']})")
    versions = asc.all(f"/v1/apps/{app['id']}/appStoreVersions", {"filter[platform]": "IOS", "limit": 10})
    editable = [v for v in versions if (v["attributes"].get("appStoreState") or v["attributes"].get("appVersionState")) in EDITABLE
                or v["attributes"].get("appVersionState") == "PREPARE_FOR_SUBMISSION"]
    if not editable:
        die("no editable iOS version; states: " + ", ".join(f"{v['attributes']['versionString']}={v['attributes'].get('appStoreState')}" for v in versions))
    ver = editable[0]
    print(f"Version: {ver['attributes']['versionString']} ({ver['attributes'].get('appStoreState')}, {ver['id']})")

    locs = asc.all(f"/v1/appStoreVersions/{ver['id']}/appStoreVersionLocalizations")
    wanted = None if a.locales == "all" else set(a.locales.split(","))
    for loc in locs:
        code = loc["attributes"]["locale"]
        if wanted and code not in wanted:
            continue
        sets = asc.all(f"/v1/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets")
        print(f"\n[{code}] display types here: {', '.join(s['attributes']['screenshotDisplayType'] for s in sets) or 'none'}")
        sset = next((s for s in sets if s["attributes"]["screenshotDisplayType"] == a.display_type), None)
        old = asc.all(f"/v1/appScreenshotSets/{sset['id']}/appScreenshots") if sset else []
        print(f"  {a.display_type}: {len(old)} existing -> replace with {len(frames)}")
        if not a.apply:
            continue
        if not sset:
            sset = asc.req("POST", "/v1/appScreenshotSets", json={"data": {"type": "appScreenshotSets",
                "attributes": {"screenshotDisplayType": a.display_type},
                "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": loc["id"]}}}}})["data"]
        bdir = a.backup / code; bdir.mkdir(parents=True, exist_ok=True)
        for i, s in enumerate(old, 1):
            asset = s["attributes"].get("imageAsset") or {}
            if asset.get("templateUrl"):
                url = asset["templateUrl"].replace("{w}", str(asset["width"])).replace("{h}", str(asset["height"])).replace("{f}", "png")
                (bdir / f"{i:02d}-{s['attributes'].get('fileName') or s['id']}").write_bytes(requests.get(url, timeout=60).content)
        print(f"  backed up {len(old)} to {bdir}")
        # Upload before deleting, so a failed upload never leaves the set empty.
        # Only when old + new would pass the 10-image limit do the old ones go first.
        delete_first = len(old) + len(frames) > 10
        if delete_first:
            for s in old:
                asc.req("DELETE", f"/v1/appScreenshots/{s['id']}")
        new_ids = []
        for f in frames:
            data = f.read_bytes()
            shot = asc.req("POST", "/v1/appScreenshots", json={"data": {"type": "appScreenshots",
                "attributes": {"fileName": f.name, "fileSize": len(data)},
                "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": sset["id"]}}}}})["data"]
            for op in shot["attributes"]["uploadOperations"]:
                hdrs = {h["name"]: h["value"] for h in op.get("requestHeaders", [])}
                # Plain request: the storage URL rejects the App Store Connect Bearer token.
                r = requests.request(op["method"], op["url"], headers=hdrs, data=data[op["offset"]:op["offset"] + op["length"]], timeout=120)
                if r.status_code >= 400:
                    die(f"upload part for {f.name} -> {r.status_code}")
            asc.req("PATCH", f"/v1/appScreenshots/{shot['id']}", json={"data": {"type": "appScreenshots", "id": shot["id"],
                "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
            new_ids.append((f.name, shot["id"]))
        for name, sid in new_ids:
            for _ in range(60):
                st = asc.req("GET", f"/v1/appScreenshots/{sid}")["data"]["attributes"].get("assetDeliveryState", {})
                if st.get("state") in ("COMPLETE", "FAILED"):
                    break
                time.sleep(5)
            print(f"  {name}: {st.get('state')} {st.get('errors') or ''}")
            if st.get("state") != "COMPLETE":
                die(f"{name} did not finish processing; the old screenshots are still in the set")
        if not delete_first:
            for s in old:
                asc.req("DELETE", f"/v1/appScreenshots/{s['id']}")
        asc.req("PATCH", f"/v1/appScreenshotSets/{sset['id']}/relationships/appScreenshots",
                json={"data": [{"type": "appScreenshots", "id": sid} for _, sid in new_ids]})
        print("  order set")
    if not a.apply:
        print("\nDry run: nothing changed. Re-run with --apply to replace the screenshots.")


if __name__ == "__main__":
    main()
