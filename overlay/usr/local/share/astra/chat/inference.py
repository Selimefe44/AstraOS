"""Stream a consented local conversation using Sign in with ChatGPT plan usage.

https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference
"""
import http.client
import json
import socket
import threading
import time
from contextlib import contextmanager

_API = "api.openai.com"
_INPUT_BYTES = 512 * 1024
_EVENT_BYTES = 2 * 1024 * 1024
_STREAM_BYTES = 16 * 1024 * 1024
_OUTPUT_BYTES = 512 * 1024


class _Failure(Exception):
    """Only local error categories cross the UI boundary."""


def _error(status, detail):
    code = detail.get("code") if isinstance(detail, dict) else None
    if code == "subscription_sharing_usage_limit_exceeded" or status == 429:
        return "limit"
    if code in ("subscription_sharing_invalid_user", "invalid_token", "token_expired") or status == 401:
        return "auth"
    if code in ("subscription_sharing_user_not_eligible", "chatpass_v2_scope_not_authorized",
                "chatpass_v2_invalid_authorization_context") or status == 403:
        return "scope"
    if code in ("subscription_sharing_usage_unavailable", "subscription_sharing_user_unavailable",
                "server_error") or status >= 500:
        return "network"
    if code == "model_not_found" or (isinstance(detail, dict) and detail.get("param") == "model"):
        return "model"
    return "response"


def _check(cancel, deadline):
    if cancel.is_set():
        raise _Failure("cancelled")
    if time.monotonic() >= deadline:
        raise _Failure("network")


def _interrupt(sock, done, cancel, deadline):
    # Wake a blocked TLS read even if the service hasn't sent its first event.
    while not done.wait(0.2):
        if cancel.is_set() or time.monotonic() >= deadline:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            return


@contextmanager
def _request(token, cancel, deadline, body=None):
    _check(cancel, deadline)
    headers = {"Authorization": "Bearer " + token}
    if body is None:
        method, path = "GET", "/v1/models"
    else:
        method, path = "POST", "/v1/responses"
        headers.update({"Content-Type": "application/json", "Accept": "text/event-stream"})

    # HTTPSConnection verifies TLS by default and never follows Location.
    conn = http.client.HTTPSConnection(_API, timeout=15)
    done = threading.Event()
    try:
        conn.connect()
        conn.sock.settimeout(90)
        threading.Thread(target=_interrupt, args=(conn.sock, done, cancel, deadline),
                         daemon=True).start()
        _check(cancel, deadline)
        conn.request(method, path, body=body, headers=headers)
        with conn.getresponse() as response:
            if response.status != 200:
                detail = None
                if 400 <= response.status < 600:
                    try:
                        obj = json.loads(response.read(65536))
                        if isinstance(obj, dict):
                            detail = obj.get("error")
                    except ValueError:
                        pass
                raise _Failure(_error(response.status, detail))
            yield response
    finally:
        done.set()
        conn.close()


def _model(token, cancel, deadline):
    with _request(token, cancel, deadline) as response:
        raw = response.read(_EVENT_BYTES + 1)
    if len(raw) > _EVENT_BYTES:
        raise _Failure("model")
    catalog = json.loads(raw)
    # No cached catalog or fixed model shared between accounts.
    for entry in catalog.get("models", []):
        if entry.get("visibility") == "list":
            slug = entry.get("slug")
            if isinstance(slug, str) and 0 < len(slug) <= 256:
                return slug
    raise _Failure("model")


def _events(response, cancel, deadline):
    data = bytearray()
    remaining = _STREAM_BYTES
    while True:
        _check(cancel, deadline)
        line = response.readline(_EVENT_BYTES + 1)
        remaining -= len(line)
        if not line or remaining < 0 or len(line) > _EVENT_BYTES:
            raise _Failure("response")
        line = line.rstrip(b"\r\n")
        if line.startswith(b"data:"):
            data.extend(line[5:].lstrip(b" "))
            data.extend(b"\n")
            if len(data) > _EVENT_BYTES:
                raise _Failure("response")
        elif not line and data:
            event = json.loads(data.decode("utf-8"))
            data.clear()
            _check(cancel, deadline)
            yield event


def _consume(response, emit, cancel, deadline):
    parts = []
    size = 0
    for event in _events(response, cancel, deadline):
        kind = event["type"]
        if kind in ("response.output_text.delta", "response.refusal.delta"):
            delta = event["delta"]
            size += len(delta.encode("utf-8"))
            if size > _OUTPUT_BYTES or "\x00" in delta:
                raise _Failure("response")
            if delta:
                parts.append(delta)
                emit(delta)
        elif kind == "response.completed":
            if not parts:
                raise _Failure("response")
            return "".join(parts)
        elif kind in ("response.failed", "response.incomplete", "error"):
            detail = event.get("response", {}).get("error") or event.get("error") or event
            raise _Failure(_error(0, detail))


def _history(messages):
    if not messages or len(messages) > 256 or messages[-1]["role"] != "user":
        raise _Failure("response")
    history = []
    total = 0
    for msg in messages:
        role, text = msg["role"], msg["content"]
        if role not in ("user", "assistant") or not isinstance(text, str) or not text.strip():
            raise _Failure("response")
        total += len(text.encode("utf-8"))
        if total > _INPUT_BYTES:
            raise _Failure("response")
        history.append({"role": role, "content": text})
    return history


def stream(token, host_id, messages, emit, cancel):
    """Run in a worker. The caller checks the grant and confirms history first.

    host_id is used for OAuth only. Never add device info to the Responses body.
    No automatic retries, session scraping, tools, files or API-key fallback.
    """
    deadline = time.monotonic() + 240
    try:
        if not token or not token.isascii() or not token.isprintable() or " " in token:
            raise _Failure("auth")
        history = _history(messages)
        model = _model(token, cancel, deadline)
        body = json.dumps({"model": model, "input": history, "store": False, "stream": True},
                          ensure_ascii=False).encode("utf-8")
        with _request(token, cancel, deadline, body) as response:
            answer = _consume(response, emit, cancel, deadline)
            _check(cancel, deadline)
            return answer
    except _Failure as exc:
        code = exc.args[0]
    except (OSError, http.client.HTTPException):
        code = "network"
    except Exception:
        # Do not propagate payloads, server messages or exceptions containing secrets.
        code = "response"
    if cancel.is_set():
        code = "cancelled"
    elif time.monotonic() >= deadline:
        code = "network"
    raise RuntimeError(code)
