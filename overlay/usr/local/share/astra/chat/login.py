# SPDX-License-Identifier: MIT
"""Sign in with ChatGPT for a local open-source client. Run off the GTK thread."""
import base64
import hashlib
import http.client
import http.server
import json
import math
from pathlib import Path
import re
import secrets
import subprocess
import tempfile
import time
from urllib.parse import parse_qs, urlencode, urlsplit

ISSUER = "https://auth.openai.com"
DISCOVERY = ISSUER + "/.well-known/openid-configuration"
AUTHORIZE = ISSUER + "/api/accounts/authorize"
TOKEN = ISSUER + "/api/accounts/oauth/token"
RESOURCE = "https://api.openai.com/v1"
DYNAMIC = "dynamic_agent_client"
SCOPES = "openid profile email offline_access resource.invoke chatgpt.tokens.use.direct"
CALLBACK = "/auth/callback"


class _InvalidGrant(Exception):
    """The code cannot be reused. Keep only the pending issued client ID."""


def _require(ok, error="identity"):
    if not ok:
        raise RuntimeError(error)


def _fetch(url, form=None):
    # Pin the origin. Neither discovery nor a redirect can send the code elsewhere.
    parsed = urlsplit(url)
    _require(parsed.scheme == "https" and parsed.netloc == "auth.openai.com"
             and not parsed.query and not parsed.fragment)
    conn = http.client.HTTPSConnection("auth.openai.com", timeout=15)
    try:
        headers = {"Accept": "application/json"}
        if form is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        conn.request("POST" if form else "GET", parsed.path,
                     urlencode(form).encode() if form else None, headers)
        response = conn.getresponse()
        body = response.read(1024 * 1024 + 1)
        _require(len(body) <= 1024 * 1024, "network")
        if url == TOKEN and response.status == 400:
            try:
                if json.loads(body).get("error") == "invalid_grant":
                    raise _InvalidGrant()
            except (ValueError, AttributeError):
                pass
        _require(response.status == 200, "denied" if response.status in (400, 401, 403) else "network")
        return json.loads(body)
    finally:
        conn.close()


def _b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _unpack(token):
    _require(re.fullmatch(r"[A-Za-z0-9_-]+", token))
    return base64.urlsafe_b64decode(token + "=" * (-len(token) % 4))


def _der(tag, raw):
    """DER length-value encoding for the two public components of an RSA key."""
    size = len(raw)
    if tag == 2 and raw[0] >= 128:
        raw = b"\0" + raw
        size += 1
    length = size.to_bytes((size.bit_length() + 7) // 8, "big")
    if size >= 128:
        length = bytes([128 + len(length)]) + length
    return bytes([tag]) + length + raw


def _verify(jwt):
    header, payload, signature = jwt.split(".")
    meta = json.loads(_unpack(header))
    _require(meta["alg"] == "RS256" and not meta.get("crit")
             and isinstance(meta["kid"], str) and meta["kid"].strip())
    discovery = _fetch(DISCOVERY)
    _require(discovery["issuer"] == ISSUER)
    keys = _fetch(discovery["jwks_uri"])["keys"]
    key, = [k for k in keys if k.get("kid") == meta["kid"]]
    _require(key["kty"] == "RSA" and key.get("use", "sig") == "sig"
             and key.get("alg", "RS256") == "RS256" and "verify" in key.get("key_ops", ["verify"]))
    modulus, exponent = _unpack(key["n"]), _unpack(key["e"])
    _require(256 <= len(modulus) <= 1024 and 1 <= len(exponent) <= 8)
    der = _der(48, _der(2, modulus) + _der(2, exponent))
    pem = b"-----BEGIN RSA PUBLIC KEY-----\n" + base64.encodebytes(der) + b"-----END RSA PUBLIC KEY-----\n"
    # OpenSSL performs the signature check. Only public material and signature
    # bytes touch temporary files. No credentials go in command arguments.
    with tempfile.TemporaryDirectory() as folder:
        pub, sig = Path(folder) / "key.pem", Path(folder) / "sig"
        pub.write_bytes(pem)
        sig.write_bytes(_unpack(signature))
        result = subprocess.run(
            ["/usr/bin/openssl", "dgst", "-sha256", "-verify", pub, "-signature", sig],
            input=(header + "." + payload).encode("ascii"), timeout=5,
            stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
        _require(result.returncode == 0)
    return json.loads(_unpack(payload))


def _checked_record(response, client, nonce, previous):
    token = response["id_token"]
    claims = _verify(token)
    now = time.time()
    _require(claims["iss"] == ISSUER and secrets.compare_digest(claims["nonce"], nonce))
    aud = claims["aud"]
    audiences = aud if isinstance(aud, list) else [aud]
    _require(client in audiences and claims.get("azp", client) == client)
    _require(len(audiences) == 1 or claims.get("azp") == client)
    for field in ("exp", "iat", "nbf"):
        if field in claims:
            _require(type(claims[field]) in (int, float) and math.isfinite(claims[field]))
    _require(claims["exp"] > now and claims.get("iat", 0) <= now + 5 and claims.get("nbf", 0) <= now + 5)
    subject = claims["sub"]
    _require(isinstance(subject, str) and subject.strip())
    if previous:
        _require(subject == previous["subject"] and client == previous["client_id"])
    scopes = response.get("scope", "").split()
    _require("chatgpt.tokens.use.direct" in scopes, "scope")
    _require(response["token_type"].lower() == "bearer")
    for name in ("refresh_token", "access_token"):
        _require(isinstance(response.get(name), str) and re.fullmatch(r"[!-~]+", response[name]))
    if "at_hash" in claims:
        expected = _b64(hashlib.sha256(response["access_token"].encode("ascii")).digest()[:16])
        _require(secrets.compare_digest(expected, claims["at_hash"]))
    email = claims.get("email", "")
    _require(isinstance(email, str) and all(c.isprintable() for c in email))
    lifetime = int(response["expires_in"])
    _require(lifetime > 0)
    return dict(subject=subject, email=email, issuer=ISSUER, client_id=client, scopes=scopes,
                id_token=token, access_token=response["access_token"],
                refresh_token=response["refresh_token"], expires_at=int(now) + lifetime)


class _Callback(http.server.BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(2)
        super().setup()

    def log_message(self, *args):
        pass  # Never log the request line, including the authorization code.

    def do_GET(self):
        try:
            parts = urlsplit(self.path)
            query = parse_qs(parts.query, max_num_fields=32, keep_blank_values=True)
            valid = (self.headers.get_all("Host") == [self.server.expected_host]
                     and parts.path == CALLBACK and not parts.netloc and not parts.scheme
                     and all(len(v) == 1 for v in query.values())
                     and secrets.compare_digest(query["state"][0], self.server.state))
        except (ValueError, TypeError, KeyError):
            valid = False
        if valid:
            self.server.result = {k: v[0] for k, v in query.items()}
        self.send_response(200 if valid else 400)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'none'")
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(("AstraOS paneline dönün. / Return to the AstraOS panel."
                          if valid else "Invalid request.").encode())


class _Server(http.server.HTTPServer):
    allow_reuse_address = False

    def handle_error(self, *args):
        pass  # Discard aborted local connections without logging their context.


def _sign_in(host_id, previous, open_url, cancel, retry_client=None):
    _require(not cancel.is_set(), "cancelled")
    start = time.monotonic()
    state, nonce, verifier = (secrets.token_urlsafe(32) for _ in range(3))
    with _Server(("127.0.0.1", 0), _Callback) as server:
        server.expected_host = "127.0.0.1:" + str(server.server_port)
        server.state, server.result, server.timeout = state, None, .25
        redirect = "http://" + server.expected_host + CALLBACK
        pending = retry_client or (previous["client_id"] if previous else DYNAMIC)
        query = dict(client_id=pending, ext_agent_host_id=host_id,
                     response_type="code", redirect_uri=redirect, scope=SCOPES, resource=RESOURCE,
                     state=state, nonce=nonce, code_challenge_method="S256",
                     code_challenge=_b64(hashlib.sha256(verifier.encode()).digest()))
        if pending == DYNAMIC:
            query["agent_name_hint"] = "AstraOS"
        # Let OpenAI show its account selector. No ID token or email in the browser URL.
        _require(open_url(AUTHORIZE + "?" + urlencode(query)) is not False, "cancelled")
        while server.result is None:
            _require(not cancel.is_set(), "cancelled")
            _require(time.monotonic() - start < 600, "timeout")
            server.handle_request()
        result = server.result
    _require(result.get("iss", ISSUER) == ISSUER)
    _require(not cancel.is_set(), "cancelled")
    _require("error" not in result, "denied")
    client = result.get("client_id", query["client_id"])
    _require(client != DYNAMIC and re.fullmatch(r"[A-Za-z0-9._-]{1,512}", client))
    _require(pending == DYNAMIC or client == pending)
    _require(result.get("code"))
    try:
        response = _fetch(TOKEN, dict(client_id=client, grant_type="authorization_code", code=result["code"],
                                      code_verifier=verifier, redirect_uri=redirect, resource=RESOURCE))
    except _InvalidGrant:
        _require(retry_client is None, "denied")
        return _sign_in(host_id, previous, open_url, cancel, retry_client=client)
    record = _checked_record(response, client, nonce, previous)
    _require(not cancel.is_set(), "cancelled")
    return record


def login(host_id, previous, open_url, cancel):
    """Return one verified account, leaving a previous registration untouched."""
    try:
        return _sign_in(host_id, previous, open_url, cancel)
    except RuntimeError as exc:
        code = str(exc)
        if code not in ("identity", "scope", "cancelled", "network", "timeout", "denied"):
            code = "identity"
    except (TimeoutError, subprocess.TimeoutExpired):
        code = "timeout"
    except (OSError, http.client.HTTPException):
        code = "network"
    except Exception:
        code = "identity"
    raise RuntimeError(code)
