#!/usr/bin/env python3
"""Show screenshot sets the way the App Store shows them.

For each set, draws an iPhone search result (the first three frames, as search shows them)
next to a product-page row (the first five frames), and saves one comparison image.

  python3 mockup.py --name "App: Tagline" --subtitle "Subtitle" --icon icon.png \
      --set "Light first screen=sets/a/frames" --set "Dark first screen=sets/b/frames" \
      --out store-mockup.png [--query "recipe saver"]

Each --set is LABEL=FOLDER, where FOLDER holds the frames as 01.png, 02.png, ...
A set may mix folders: LABEL=dirA/01.png,dirB/02.png,dirB/03.png
Uses Playwright's Chromium, or the browser in SHOTS_CHROME when set.
"""
import argparse, html, os, sys
from pathlib import Path


def frames_of(spec):
    if "," in spec or spec.endswith(".png"):
        return [Path(p).resolve() for p in spec.split(",")]
    return sorted(Path(spec).resolve().glob("[0-9][0-9].png"))


CSS = """body{margin:0;background:#0b0b0c;color:#fff;font-family:-apple-system,"SF Pro Text",Inter,system-ui,sans-serif;padding:40px;width:2200px}
.lbl{font-size:34px;font-weight:600;margin:0 0 20px}.sec{display:flex;gap:40px;align-items:flex-start;margin-bottom:60px}
.iphone{width:393px;height:852px;border-radius:58px;background:#1b1b1d;padding:12px;box-shadow:0 0 0 2px #3a3a3c;flex:none}
.scr{width:100%;height:100%;border-radius:48px;background:#fff;color:#000;overflow:hidden}
.sb{display:flex;justify-content:space-between;padding:18px 30px 0;font-size:16px;font-weight:600}
.nav{padding:14px 16px 6px;color:#007aff;font-size:17px}
.field{margin:4px 16px 14px;background:#eeeef0;border-radius:11px;padding:9px 12px;font-size:17px}
.row{display:flex;align-items:center;gap:12px;padding:0 16px 12px}.ic{width:62px;height:62px;border-radius:14px;box-shadow:0 0 0 .5px rgb(0 0 0/.2);background:#e5e5ea}
.meta{flex:1;display:flex;flex-direction:column;gap:2px}.meta b{font-size:16px}.meta span{font-size:13px;color:#6c6c70}
.get{background:#eeeef0;color:#007aff;font-weight:700;font-size:15px;padding:6px 20px;border-radius:999px}
.shots{display:flex;gap:8px;padding:0 16px 22px}.shots img,.shots div{width:114px;height:248px;border-radius:12px;object-fit:cover;box-shadow:0 0 0 .5px rgb(0 0 0/.15);background:#ececef}
.gb{display:block;width:150px;height:14px;background:#e5e5ea;border-radius:4px}.gs{display:block;width:110px;height:11px;background:#efeff2;border-radius:4px;margin-top:6px}
.page{flex:1;background:#1c1c1e;border-radius:28px;padding:40px}
.hdr{display:flex;gap:30px;align-items:center;margin-bottom:34px}.bic{width:170px;height:170px;border-radius:38px;background:#333}
.hdr h1{margin:0;font-size:48px}.hdr h2{margin:6px 0 0;font-size:28px;color:#8e8e93;font-weight:600}
.row5{display:flex;gap:22px}.row5 img{width:300px;border-radius:30px;box-shadow:0 0 0 1px rgb(255 255 255/.08)}"""


def section(label, frames, a):
    e = html.escape
    icon = f'<img class="ic" src="{a.icon.resolve().as_uri()}">' if a.icon else '<div class="ic"></div>'
    big = f'<img class="bic" src="{a.icon.resolve().as_uri()}">' if a.icon else '<div class="bic"></div>'
    img = lambda f: f'<img src="{f.as_uri()}">'
    return (f'<p class="lbl">{e(label)}</p><div class="sec"><div class="iphone"><div class="scr">'
            f'<div class="sb"><span>9:41</span><span>●●●</span></div><div class="nav">‹ Search</div>'
            f'<div class="field">🔍&nbsp; {e(a.query)}</div>'
            f'<div class="row">{icon}<div class="meta"><b>{e(a.name)}</b><span>{e(a.subtitle)}</span></div><span class="get">Get</span></div>'
            f'<div class="shots">{"".join(img(f) for f in frames[:3])}</div>'
            '<div class="row"><div class="ic"></div><div class="meta"><b class="gb"></b><span class="gs"></span></div><span class="get">Get</span></div>'
            '<div class="shots"><div></div><div></div><div></div></div></div></div>'
            f'<div class="page"><div class="hdr">{big}<div><h1>{e(a.name)}</h1><h2>{e(a.subtitle)}</h2></div></div>'
            f'<div class="row5">{"".join(img(f) for f in frames[:5])}</div></div></div>')


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--name", required=True); p.add_argument("--subtitle", default="")
    p.add_argument("--icon", type=Path); p.add_argument("--query", default="")
    p.add_argument("--set", action="append", required=True, metavar="LABEL=FOLDER")
    p.add_argument("--out", type=Path, default=Path("store-mockup.png"))
    a = p.parse_args()
    body = ""
    for s in a.set:
        label, _, spec = s.partition("=")
        fr = frames_of(spec)
        if not fr:
            sys.exit(f"no frames found for {s}")
        body += section(label, fr, a)
    page = a.out.with_suffix(".html")
    page.write_text(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{body}")
    from playwright.sync_api import sync_playwright
    chrome = os.environ.get("SHOTS_CHROME")
    with sync_playwright() as pw:
        b = pw.chromium.launch(**({"executable_path": chrome} if chrome else {}))
        pg = b.new_page(viewport={"width": 2280, "height": 1000})
        pg.goto(page.resolve().as_uri()); pg.wait_for_timeout(600)
        pg.screenshot(path=str(a.out), full_page=True); b.close()
    print(f"{a.out}  (+ {page.name})")


if __name__ == "__main__":
    main()
