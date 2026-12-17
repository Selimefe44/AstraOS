"""Offline, deterministic tests of the OpenAI HTTPS/SSE boundary."""
import io
import json
import sys
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "overlay/usr/local/share/astra/chat"))
import inference


def reply(body, status=200):
    buf = io.BytesIO(body if isinstance(body, bytes) else json.dumps(body).encode())
    buf.status = status
    return buf


def event(kind, **fields):
    payload = json.dumps({"type": kind, **fields}, ensure_ascii=False)
    return f"event: {kind}\r\ndata: {payload}\r\n\r\n".encode()


def catalog():
    return reply({"models": [{"slug": "hidden", "visibility": "hide"},
                             {"slug": "first", "visibility": "list"},
                             {"slug": "last", "visibility": "list"}]})


DELTA = event("response.output_text.delta", delta="İyi ")
END = event("response.completed")


class InferenceTest(unittest.TestCase):
    def setUp(self):
        self.cancel = threading.Event()
        self.parts = []
        self.history = [{"role": "user", "content": "Merhaba", "path": "/omit"},
                        {"role": "assistant", "content": "Selam!"},
                        {"role": "user", "content": "Nasılsın?"}]
        patcher = patch.object(inference.http.client, "HTTPSConnection")
        self.https = patcher.start()
        self.addCleanup(patcher.stop)
        self.conn = self.https.return_value

    def chat(self, *replies, token="sample", emit=None):
        self.conn.getresponse.side_effect = replies
        return inference.stream(token, "host-local", self.history, emit or self.parts.append,
                                self.cancel)

    def fail_as(self, code, *replies, **kwargs):
        with self.assertRaises(RuntimeError) as raised:
            self.chat(*replies, **kwargs)
        self.assertEqual(raised.exception.args, (code,))
        self.assertIsNone(raised.exception.__context__)

    def test_stream_and_minimal_disclosure(self):
        events = (b": heartbeat\n\n" + event("response.created") + DELTA
                  + event("response.reasoning_text.delta", delta="ignored")
                  + event("response.output_text.delta", delta="günler!") + END)
        self.assertEqual(self.chat(catalog(), reply(events)), "İyi günler!")
        self.assertEqual(self.parts, ["İyi ", "günler!"])
        self.assertEqual([c.args for c in self.https.call_args_list],
                         [("api.openai.com",), ("api.openai.com",)])
        get, post = self.conn.request.call_args_list
        self.assertEqual(get.args, ("GET", "/v1/models"))
        self.assertIsNone(get.kwargs["body"])
        self.assertEqual(post.args, ("POST", "/v1/responses"))
        for req in (get, post):
            self.assertEqual(req.kwargs["headers"]["Authorization"], "Bearer sample")
        del self.history[0]["path"]
        self.assertEqual(json.loads(post.kwargs["body"]),
                         {"input": self.history, "model": "first", "stream": True, "store": False})
        self.assertEqual(self.conn.close.call_count, 2)

    def test_no_catalog_fallback_or_redirects(self):
        self.fail_as("model", reply({"models": [{"visibility": "hide", "slug": "x"}]}))
        self.fail_as("response", reply({}, 307))
        self.assertEqual(self.conn.request.call_count, 2)

    def test_invalid_input_stays_local(self):
        self.fail_as("auth", token="sample\r\nInjected: data")
        self.history[0]["role"] = "system"
        self.fail_as("response")
        self.history = [{"role": "user", "content": "ğ" * inference._INPUT_BYTES}]
        self.fail_as("response")
        self.https.assert_not_called()

    def test_admission_and_server_errors(self):
        for status, code in ((401, "auth"), (403, "scope"), (429, "limit"), (503, "network")):
            with self.subTest(status=status):
                self.fail_as(code, reply({"detail": "untrusted text"}, status))
        self.fail_as("model", catalog(), reply({"error": {
            "code": "subscription_sharing_unsupported_capability", "param": "model"}}, 400))
        self.fail_as("network", TimeoutError("untrusted text"))

    def test_partial_output_is_not_success(self):
        for tail, code in ((b"", "response"), (b"data: [DONE]\n\n", "response"),
                           (event("response.incomplete"), "response"),
                           (event("error", code="subscription_sharing_usage_unavailable"), "network"),
                           (event("response.failed", response={"error": {
                               "code": "subscription_sharing_usage_limit_exceeded"}}), "limit")):
            with self.subTest(code=code):
                self.fail_as(code, catalog(), reply(DELTA + tail))

    def test_cancellation(self):
        self.fail_as("cancelled", catalog(), reply(DELTA + END), emit=lambda _: self.cancel.set())
        self.fail_as("cancelled")
        self.assertEqual(self.conn.request.call_count, 2)

    def test_blocked_read_cancelled(self):
        interrupted = threading.Event()
        self.conn.sock.shutdown.side_effect = lambda _: interrupted.set()
        response = reply(b"")

        def block(_):
            self.cancel.set()
            interrupted.wait(2)
            return b""

        response.readline = block
        self.fail_as("cancelled", catalog(), response)
        self.assertTrue(interrupted.is_set())

    def test_size_limits(self):
        with patch.object(inference, "_OUTPUT_BYTES", 2):
            self.fail_as("response", catalog(), reply(DELTA + END))
        self.assertFalse(self.parts)
        self.fail_as("response", catalog(), reply(b"data:" + b"x" * inference._EVENT_BYTES))

    def test_multiline_sse(self):
        self.assertEqual(self.chat(catalog(), reply(
            b'data: {"type":"response.refusal.delta",\ndata: "delta":"No."}\n\n' + END)), "No.")


if __name__ == "__main__":
    unittest.main()
