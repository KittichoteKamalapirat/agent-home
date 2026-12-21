"""Make or edit one keyframe still with a Gemini image model (Nano Banana).

Usage (load the key first: set -a; . <env file>; set +a):
    python3 -I gemini-edit.py [options] <model> <out.png> "<prompt>" [in1.png in2.jpg ...]

Calls the Interactions API (POST /v1beta/interactions), the current Gemini API
surface. Standard library only, so it runs anywhere python3 does.

Options:
    --aspect-ratio R     default 9:16 (one of ASPECT_RATIOS)
    --image-size S       1K (default when omitted), 2K, 4K; 512 on 3.1 Flash Image;
                         8K on gemini-nano-banana-3 only
    --png                ask for lossless PNG output (otherwise the model picks;
                         the file extension is fixed to match what comes back)
    --thinking-level L   minimal | medium | high (Nano Banana 2.1 / 3 only)
    --previous ID        continue from an earlier interaction id (multi-turn edit;
                         the server keeps the model's reasoning and thought
                         signatures, so nothing has to be passed back by hand)
    --no-store           do not store the interaction (disables --previous later)
    --retries N          retries on 429 rate limit / 500 / 503 (default 2)
    --timeout SEC        HTTP timeout, default 300 (docs: >= 300 for 4K)
    --dry-run            print the request with the key and image bytes redacted;
                         send nothing

Exit codes: 0 saved, 1 API or network error, 2 usage error or no image returned
(blocked, refused or incomplete), 3 spend cap or billing block (do not retry:
switch to Gemini in the browser, SKILL.md section 1).
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from typing import Any

API_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
API_REVISION = "2026-05-20"

ASPECT_RATIOS = ["1:1", "2:3", "3:2", "3:4", "4:3", "4:5", "5:4", "9:16", "16:9",
                 "21:9", "1:8", "8:1", "1:4", "4:1"]
IMAGE_SIZES = ["512", "1K", "2K", "4K", "8K"]
THINKING_LEVELS = ["minimal", "medium", "high"]
MAX_INPUT_IMAGES = 14
MAX_INLINE_BYTES = 14 * 1024 * 1024  # raw bytes across all inputs (~20 MB base64 body cap)

# USD per output image, paid tier standard, from the model pages (December 2026).
# Estimates only: billing is by tokens and also counts input and thinking tokens.
PRICE_PER_IMAGE: dict[str, dict[str, float]] = {
    "gemini-3.1-flash-image": {"512": 0.045, "1K": 0.067, "2K": 0.101, "4K": 0.151},
    "gemini-3-pro-image": {"1K": 0.134, "2K": 0.134, "4K": 0.24},
    "gemini-nano-banana-2.1": {"1K": 0.0336, "2K": 0.0504, "4K": 0.113},
    "gemini-nano-banana-3": {"1K": 0.0336, "2K": 0.0504, "4K": 0.113, "8K": 0.3402},
}
SIZES_BY_MODEL: dict[str, set[str]] = {m: set(p) for m, p in PRICE_PER_IMAGE.items()}
THINKING_MODELS = {"gemini-nano-banana-2.1", "gemini-nano-banana-3"}
RETRYABLE_HTTP = {429, 500, 503}
EXT_BY_MIME = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}


class UsageError(Exception):
    pass


class ApiError(Exception):
    def __init__(self, code: int, status: str, message: str):
        super().__init__(f"HTTP {code} {status}: {message}")
        self.code, self.status, self.message = code, status, message

    @property
    def billing_block(self) -> bool:
        m = self.message.lower()
        return "spend cap" in m or "billing" in m or "prepayment" in m or "credits are depleted" in m

    @property
    def retryable(self) -> bool:
        return self.code in RETRYABLE_HTTP and not self.billing_block


def sniff_mime(data: bytes) -> str:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    raise UsageError("unsupported input image type (use PNG, JPEG or WebP)")


def load_inputs(paths: list[str]) -> list[tuple[str, bytes]]:
    if len(paths) > MAX_INPUT_IMAGES:
        raise UsageError(f"{len(paths)} input images; the models take at most {MAX_INPUT_IMAGES}")
    out, total = [], 0
    for p in paths:
        with open(p, "rb") as f:
            data = f.read()
        try:
            mime = sniff_mime(data)
        except UsageError as e:
            raise UsageError(f"{p}: {e}") from None
        total += len(data)
        out.append((mime, data))
    if total > MAX_INLINE_BYTES:
        raise UsageError(f"inputs total {total / 1e6:.1f} MB; inline limit is about 14 MB. Downscale them.")
    return out


def build_request(model: str, prompt: str, images: list[tuple[str, bytes]], *, aspect_ratio: str = "9:16",
                  image_size: str | None = None, png: bool = False, thinking_level: str | None = None,
                  previous: str | None = None, store: bool = True) -> dict[str, Any]:
    if image_size and model in SIZES_BY_MODEL and image_size not in SIZES_BY_MODEL[model]:
        raise UsageError(f"{model} does not support image size {image_size}")
    if thinking_level and model not in THINKING_MODELS:
        raise UsageError(f"--thinking-level is only for {', '.join(sorted(THINKING_MODELS))}")
    if previous and not store:
        raise UsageError("--previous needs a stored interaction; drop --no-store")
    content: list[dict[str, Any]] = [{"type": "text", "text": prompt}]
    content += [{"type": "image", "mime_type": mime, "data": base64.b64encode(data).decode()}
                for mime, data in images]
    fmt: dict[str, Any] = {"type": "image", "aspect_ratio": aspect_ratio}
    if image_size:
        fmt["image_size"] = image_size
    if png:
        fmt["mime_type"] = "image/png"
    body: dict[str, Any] = {"model": model, "input": content, "response_format": fmt}
    # Never send generation_config.max_output_tokens to image models (docs: it can fail the request).
    if thinking_level:
        body["generation_config"] = {"thinking_level": thinking_level}
    if previous:
        body["previous_interaction_id"] = previous
    if not store:
        body["store"] = False
    return body


def headers(api_key: str) -> dict[str, str]:
    return {"Content-Type": "application/json", "x-goog-api-key": api_key, "Api-Revision": API_REVISION}


def redacted(body: dict[str, Any], hdrs: dict[str, str]) -> dict[str, Any]:
    def scrub(x: Any) -> Any:
        if isinstance(x, dict):
            if x.get("type") == "image" and isinstance(x.get("data"), str):
                raw = base64.b64decode(x["data"])
                return {**x, "data": f"<{len(raw)} bytes sha256:{hashlib.sha256(raw).hexdigest()[:12]}>"}
            return {k: scrub(v) for k, v in x.items()}
        if isinstance(x, list):
            return [scrub(v) for v in x]
        return x
    safe_headers = {k: ("[REDACTED]" if k.lower() == "x-goog-api-key" else v) for k, v in hdrs.items()}
    return {"method": "POST", "url": API_URL, "headers": safe_headers, "body": scrub(body)}


def post(body: dict[str, Any], api_key: str, timeout: float) -> dict[str, Any]:
    req = urllib.request.Request(API_URL, data=json.dumps(body).encode(), headers=headers(api_key), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            resp: dict[str, Any] = json.load(r)
            return resp
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            err = json.loads(raw).get("error", {})
        except (ValueError, AttributeError):
            err = {}
        raise ApiError(e.code, str(err.get("status", "")), str(err.get("message", raw[:300]))) from None


def call_with_retries(body: dict[str, Any], api_key: str, timeout: float, retries: int,
                      send: Callable[[dict[str, Any], str, float], dict[str, Any]] | None = None,
                      sleep: Callable[[float], None] | None = None) -> dict[str, Any]:
    send, sleep = send or post, sleep or time.sleep
    # Only retry answers the server gave (429 rate limit, 500, 503). A client timeout is not
    # retried: the server may still finish and bill it, so a blind retry can pay twice.
    for attempt in range(retries + 1):
        try:
            return send(body, api_key, timeout)
        except ApiError as e:
            if not e.retryable or attempt == retries:
                raise
            wait = min(60.0, 2.0 ** (attempt + 1)) + random.uniform(0, 1)
            print(f"{e}; retry {attempt + 1}/{retries} in {wait:.0f}s", file=sys.stderr)
            sleep(wait)
    raise AssertionError("unreachable")


def extract(resp: dict[str, Any]) -> tuple[dict[str, Any] | None, list[str]]:
    """Return the last generated image block and any text the model wrote."""
    image, texts = None, []
    for step in resp.get("steps", []):
        if step.get("type") != "model_output":
            continue
        for c in step.get("content", []):
            if c.get("type") == "image" and c.get("data"):
                image = c
            elif c.get("type") == "text" and c.get("text"):
                texts.append(c["text"])
    return image, texts


def output_path(out: str, mime: str) -> str:
    want = EXT_BY_MIME.get(mime)
    root, ext = os.path.splitext(out)
    if want and ext.lower() not in ({want, ".jpeg"} if want == ".jpg" else {want}):
        return root + want
    return out


def cost_line(model: str, image_size: str | None, usage: dict[str, Any] | None) -> str:
    size = image_size or "1K"
    price = PRICE_PER_IMAGE.get(model, {}).get(size)
    est = f"~${price:.3f} per image at {size}" if price is not None else "price unknown for this model"
    tok = ""
    if usage:
        tok = f" (tokens in {usage.get('total_input_tokens')}, out {usage.get('total_output_tokens')}" \
              f", thinking {usage.get('total_thought_tokens', 0)})"
    return f"est. cost {est}{tok}"


def parse_args(argv: list[str]) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("model")
    ap.add_argument("out")
    ap.add_argument("prompt")
    ap.add_argument("inputs", nargs="*")
    ap.add_argument("--aspect-ratio", default="9:16", choices=ASPECT_RATIOS)
    ap.add_argument("--image-size", choices=IMAGE_SIZES)
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--thinking-level", choices=THINKING_LEVELS)
    ap.add_argument("--previous")
    ap.add_argument("--no-store", action="store_true")
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--timeout", type=float, default=300.0)
    ap.add_argument("--dry-run", action="store_true")
    return ap.parse_args(argv)


def main(argv: list[str]) -> int:
    a = parse_args(argv)
    try:
        body = build_request(a.model, a.prompt, load_inputs(a.inputs), aspect_ratio=a.aspect_ratio,
                             image_size=a.image_size, png=a.png, thinking_level=a.thinking_level,
                             previous=a.previous, store=not a.no_store)
    except (UsageError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    api_key = os.environ.get("GEMINI_API_KEY", "")
    if a.dry_run:
        print(json.dumps(redacted(body, headers(api_key or "unset")), indent=2))
        print(cost_line(a.model, a.image_size, None), file=sys.stderr)
        return 0
    if not api_key:
        print("error: GEMINI_API_KEY is not set (load the env file first)", file=sys.stderr)
        return 2
    try:
        resp = call_with_retries(body, api_key, a.timeout, a.retries)
    except ApiError as e:
        print(f"error: {e}", file=sys.stderr)
        if e.billing_block:
            print("Spend cap or billing block: do not retry. Use Gemini in the browser (SKILL.md section 1).",
                  file=sys.stderr)
            return 3
        return 1
    except (urllib.error.URLError, TimeoutError) as e:
        print(f"error: network/timeout: {e}. Not retried (it may still have been billed).", file=sys.stderr)
        return 1
    image, texts = extract(resp)
    status = resp.get("status")
    for t in texts:
        print(f"model: {t}", file=sys.stderr)
    if image is None or status not in (None, "completed"):
        print(f"error: no image (status {status}). errors: {json.dumps(resp.get('errors'))}", file=sys.stderr)
        print("A refusal or safety block usually shows as model text above. Rephrase; do not loop.",
              file=sys.stderr)
        return 2
    path = output_path(a.out, image.get("mime_type", ""))
    with open(path, "wb") as f:
        f.write(base64.b64decode(image["data"]))
    print(f"saved {path} ({image.get('mime_type')}) interaction {resp.get('id')}")
    print(cost_line(a.model, a.image_size, resp.get("usage")))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
