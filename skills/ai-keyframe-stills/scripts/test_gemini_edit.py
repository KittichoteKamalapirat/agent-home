"""Offline tests for gemini-edit.py. No network, no generation, no key needed.

Run: python3 -I -m unittest discover -s skills/ai-keyframe-stills/scripts -p 'test_*.py' -v
"""

from __future__ import annotations

import base64
import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

_spec = importlib.util.spec_from_file_location("gemini_edit", Path(__file__).with_name("gemini-edit.py"))
assert _spec and _spec.loader
ge: Any = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ge)

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
JPEG = b"\xff\xd8\xff\xe0" + b"\x00" * 32
FAKE_KEY = "AIzaFAKE-test-key-0000000000000000000"


def image_response(mime: str = "image/png", status: str = "completed") -> dict[str, Any]:
    return {"id": "v1_test", "status": status,
            "steps": [{"type": "user_input", "content": []},
                      {"type": "thought", "signature": "sig"},
                      {"type": "model_output", "content": [
                          {"type": "text", "text": "Here you go."},
                          {"type": "image", "mime_type": mime, "data": base64.b64encode(PNG).decode()}]}],
            "usage": {"total_input_tokens": 1800, "total_output_tokens": 1120, "total_thought_tokens": 0}}


class Files(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)
        (self.d / "photo.jpg").write_bytes(JPEG)
        (self.d / "sheet.png").write_bytes(PNG)


class BuildRequest(Files):
    def test_shape_matches_interactions_api(self) -> None:
        imgs = ge.load_inputs([str(self.d / "photo.jpg"), str(self.d / "sheet.png")])
        body = ge.build_request("gemini-3.1-flash-image", "Edit image 1", imgs)
        self.assertEqual(body["model"], "gemini-3.1-flash-image")
        self.assertEqual(body["input"][0], {"type": "text", "text": "Edit image 1"})
        self.assertEqual([c["mime_type"] for c in body["input"][1:]], ["image/jpeg", "image/png"])
        self.assertEqual(body["response_format"], {"type": "image", "aspect_ratio": "9:16"})
        self.assertNotIn("generation_config", body)  # never max_output_tokens
        self.assertNotIn("store", body)

    def test_options(self) -> None:
        body = ge.build_request("gemini-nano-banana-3", "p", [], image_size="2K", png=True,
                                thinking_level="high", previous="v1_abc")
        self.assertEqual(body["response_format"],
                         {"type": "image", "aspect_ratio": "9:16", "image_size": "2K", "mime_type": "image/png"})
        self.assertEqual(body["generation_config"], {"thinking_level": "high"})
        self.assertEqual(body["previous_interaction_id"], "v1_abc")

    def test_rejects_bad_combinations(self) -> None:
        with self.assertRaises(ge.UsageError):
            ge.build_request("gemini-3-pro-image", "p", [], image_size="8K")
        with self.assertRaises(ge.UsageError):
            ge.build_request("gemini-3.1-flash-image", "p", [], thinking_level="high")
        with self.assertRaises(ge.UsageError):
            ge.build_request("gemini-3.1-flash-image", "p", [], previous="v1_x", store=False)

    def test_rejects_unknown_input_type_and_too_many(self) -> None:
        (self.d / "x.gif").write_bytes(b"GIF89a")
        with self.assertRaises(ge.UsageError):
            ge.load_inputs([str(self.d / "x.gif")])
        with self.assertRaises(ge.UsageError):
            ge.load_inputs([str(self.d / "sheet.png")] * 15)


class DryRun(Files):
    def test_dry_run_redacts_key_and_bytes_and_sends_nothing(self) -> None:
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": FAKE_KEY}), \
                mock.patch.object(ge.urllib.request, "urlopen", side_effect=AssertionError("network")), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            rc = ge.main(["gemini-3.1-flash-image", str(self.d / "o.png"), "Edit image 1",
                          str(self.d / "photo.jpg"), str(self.d / "sheet.png"), "--dry-run"])
        self.assertEqual(rc, 0)
        text = out.getvalue()
        self.assertNotIn(FAKE_KEY, text)
        self.assertNotIn(base64.b64encode(PNG).decode(), text)
        req = json.loads(text)
        self.assertEqual(req["headers"]["x-goog-api-key"], "[REDACTED]")
        self.assertEqual(req["headers"]["Api-Revision"], ge.API_REVISION)
        self.assertTrue(req["url"].endswith("/v1beta/interactions"))


class Responses(Files):
    def run_main(self, resp: Any = None, exc: Exception | None = None, out: str = "o.png") -> tuple[int, str, str]:
        so, se = io.StringIO(), io.StringIO()
        send = mock.Mock(side_effect=exc, return_value=resp)
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": FAKE_KEY}), \
                mock.patch.object(ge, "post", send), mock.patch.object(ge.time, "sleep"), \
                contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
            rc = ge.main(["gemini-3.1-flash-image", str(self.d / out), "p", str(self.d / "sheet.png")])
        self.assertNotIn(FAKE_KEY, so.getvalue() + se.getvalue())
        return rc, so.getvalue(), se.getvalue()

    def test_saves_image_and_reports_cost(self) -> None:
        rc, so, _ = self.run_main(image_response())
        self.assertEqual(rc, 0)
        self.assertEqual((self.d / "o.png").read_bytes(), PNG)
        self.assertIn("interaction v1_test", so)
        self.assertIn("~$0.067 per image at 1K", so)

    def test_jpeg_output_gets_jpg_extension(self) -> None:
        rc, _, _ = self.run_main(image_response("image/jpeg"))
        self.assertEqual(rc, 0)
        self.assertTrue((self.d / "o.jpg").exists())
        self.assertFalse((self.d / "o.png").exists())

    def test_text_only_refusal_is_exit_2_and_shows_text(self) -> None:
        resp = {"id": "v1_r", "status": "completed",
                "steps": [{"type": "model_output", "content": [{"type": "text", "text": "I can't make that."}]}]}
        rc, _, se = self.run_main(resp)
        self.assertEqual(rc, 2)
        self.assertIn("I can't make that.", se)

    def test_failed_status_is_exit_2(self) -> None:
        rc, _, se = self.run_main(image_response(status="failed") | {"errors": [{"message": "x"}]})
        self.assertEqual(rc, 2)
        self.assertIn("status failed", se)

    def test_spend_cap_is_exit_3_without_retry(self) -> None:
        cap = ge.ApiError(403, "PERMISSION_DENIED", "Spend cap breached for project: projects/1")
        so, se = io.StringIO(), io.StringIO()
        send = mock.Mock(side_effect=cap)
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": FAKE_KEY}), mock.patch.object(ge, "post", send), \
                contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
            rc = ge.main(["gemini-3.1-flash-image", str(self.d / "o.png"), "p"])
        self.assertEqual(rc, 3)
        self.assertEqual(send.call_count, 1)
        self.assertIn("browser", se.getvalue())


class HttpErrorParsing(unittest.TestCase):
    def test_spend_cap_403_body_seen_on_2026_12_21(self) -> None:
        # Shape of the real answer the capped project gives (even to models.get).
        raw = json.dumps({"error": {"code": 403, "status": "PERMISSION_DENIED", "message":
                                    "Spend cap breached for project: projects/1 for service: x"}}).encode()
        err = ge.urllib.error.HTTPError(ge.API_URL, 403, "Forbidden", {}, io.BytesIO(raw))  # type: ignore[arg-type]
        with mock.patch.object(ge.urllib.request, "urlopen", side_effect=err), \
                self.assertRaises(ge.ApiError) as cm:
            ge.post({}, "k", 1)
        self.assertEqual((cm.exception.code, cm.exception.status), (403, "PERMISSION_DENIED"))
        self.assertTrue(cm.exception.billing_block)
        self.assertFalse(cm.exception.retryable)


class Retries(unittest.TestCase):
    def test_retries_503_then_succeeds(self) -> None:
        send = mock.Mock(side_effect=[ge.ApiError(503, "UNAVAILABLE", "overloaded"), {"ok": 1}])
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(ge.call_with_retries({}, "k", 1, 2, send=send, sleep=lambda s: None), {"ok": 1})
        self.assertEqual(send.call_count, 2)

    def test_no_retry_on_400_or_429_spend_cap(self) -> None:
        for err in (ge.ApiError(400, "INVALID_ARGUMENT", "bad"),
                    ge.ApiError(429, "RESOURCE_EXHAUSTED", "Spend cap breached")):
            send = mock.Mock(side_effect=err)
            with self.assertRaises(ge.ApiError):
                ge.call_with_retries({}, "k", 1, 3, send=send, sleep=lambda s: None)
            self.assertEqual(send.call_count, 1)

    def test_gives_up_after_retries(self) -> None:
        send = mock.Mock(side_effect=ge.ApiError(429, "RESOURCE_EXHAUSTED", "rate limit"))
        with self.assertRaises(ge.ApiError), contextlib.redirect_stderr(io.StringIO()):
            ge.call_with_retries({}, "k", 1, 2, send=send, sleep=lambda s: None)
        self.assertEqual(send.call_count, 3)


if __name__ == "__main__":
    unittest.main()
