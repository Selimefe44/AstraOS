#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Offline Sign in with ChatGPT tests. No real browser, account, or OpenAI requests."""
import hashlib
import http.client
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit, urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "overlay/usr/local/share/astra/chat"))
import login


class SignIn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.key = Path(tmp.name) / "private.pem"
        subprocess.run(["openssl", "genrsa", "-out", cls.key, "2048"], check=True)
        output = subprocess.check_output(["openssl", "rsa", "-in", cls.key, "-noout", "-modulus"])
        n = bytes.fromhex(output.decode().split("=")[1])
        cls.jwk = dict(kty="RSA", kid="test", n=login._b64(n), e="AQAB")

    def setUp(self):
        self.cancel = threading.Event()
        self.answer = dict(code="example", client_id="oaiapp_test")
        self.params = {}
        self.scope = login.SCOPES
        self.overrides = {}
        self.statuses = []
        self.exchanges = []

    def token(self, nonce):
        claims = dict(aud="oaiapp_test", iss=login.ISSUER, exp=time.time() + 600,
                      iat=time.time(), sub="account", nonce=nonce)
        claims.update(self.overrides)
        unsigned = ".".join(login._b64(json.dumps(obj).encode()) for obj in
                            (dict(alg="RS256", kid="test"), claims)).encode()
        sig = subprocess.check_output(["openssl", "dgst", "-sha256", "-sign", self.key], input=unsigned)
        return unsigned.decode() + "." + login._b64(sig)

    def fetch(self, url, form=None):
        jwks = login.ISSUER + "/.well-known/jwks.json"
        if url == login.DISCOVERY:
            return dict(issuer=login.ISSUER, jwks_uri=jwks)
        if url == jwks:
            return dict(keys=[self.jwk])
        if url == login.TOKEN:
            self.exchanges.append(form)
            return dict(access_token="example", refresh_token="example", token_type="Bearer",
                        id_token=self.token(self.params["nonce"]), scope=self.scope, expires_in=3600)
        raise AssertionError("Unexpected URL")

    def open_url(self, url):
        self.url = url
        self.params = {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}
        dest = urlsplit(self.params["redirect_uri"])
        query = urlencode(dict(state=self.params["state"], **self.answer))

        def redirect():
            for q in ["state=wrong", query + "&state=duplicate", query]:
                conn = http.client.HTTPConnection(dest.hostname, dest.port, timeout=3)
                try:
                    conn.request("GET", dest.path + "?" + q)
                    response = conn.getresponse()
                    response.read()
                    self.statuses.append(response.status)
                finally:
                    conn.close()

        self.thread = threading.Thread(target=redirect)
        self.thread.start()

    def attempt(self, previous=None):
        with patch.object(login, "_fetch", self.fetch):
            try:
                return login.login("urn:uuid:test", previous, self.open_url, self.cancel)
            finally:
                if hasattr(self, "thread"):
                    self.thread.join(4)

    def test_pkce_and_reregistration(self):
        record = self.attempt()
        self.assertEqual(self.statuses, [400, 400, 200])
        self.assertTrue(self.url.startswith("https://auth.openai.com/api/accounts/authorize?"))
        self.assertEqual(self.params["agent_name_hint"], "AstraOS")
        self.assertEqual(self.params["client_id"], "dynamic_agent_client")
        self.assertEqual(record["subject"], "account")
        self.assertGreater(record["expires_at"], time.time())
        form, = self.exchanges
        self.assertEqual(form["client_id"], "oaiapp_test")
        self.assertEqual(form["resource"], "https://api.openai.com/v1")
        self.assertEqual(form["redirect_uri"], self.params["redirect_uri"])
        self.assertEqual(self.params["code_challenge"],
                         login._b64(hashlib.sha256(form["code_verifier"].encode()).digest()))
        self.assertNotIn("client_secret", form)
        old = self.params
        del self.answer["client_id"]
        self.assertEqual(self.attempt(record)["client_id"], "oaiapp_test")
        self.assertNotIn("agent_name_hint", self.params)
        for field in ("state", "nonce", "code_challenge"):
            self.assertNotEqual(self.params[field], old[field])

    def test_reject_callback_before_exchange(self):
        self.answer = dict(error="access_denied")
        with self.assertRaisesRegex(RuntimeError, "^denied$"):
            self.attempt()
        self.answer = dict(code="example")
        with self.assertRaisesRegex(RuntimeError, "^identity$"):
            self.attempt()
        self.answer["client_id"] = "other"
        with self.assertRaisesRegex(RuntimeError, "^identity$"):
            self.attempt(dict(client_id="oaiapp_test", subject="account"))
        self.assertEqual(self.exchanges, [])

    def test_callback_issuer(self):
        self.answer["iss"] = "https://untrusted.invalid"
        with self.assertRaisesRegex(RuntimeError, "^identity$"):
            self.attempt()
        self.assertFalse(self.exchanges)

    def test_invalid_grant_gets_one_fresh_code(self):
        fetch = self.fetch

        def expire_first_code(url, form=None):
            if url == login.TOKEN and not self.exchanges:
                self.exchanges.append(form)
                self.answer = dict(code="fresh")
                raise login._InvalidGrant()
            return fetch(url, form)

        self.fetch = expire_first_code
        self.assertEqual(self.attempt()["client_id"], "oaiapp_test")
        self.assertEqual(self.params["client_id"], "oaiapp_test")
        first, second = self.exchanges
        self.assertNotEqual(first["code_verifier"], second["code_verifier"])
        self.assertEqual(second["code"], "fresh")

    def test_invalid_signed_claims(self):
        for self.overrides in (dict(iss="other"), dict(aud="other"), dict(exp=0),
                               dict(nonce="other"), dict(sub="different"), dict(at_hash="wrong")):
            with self.subTest(self.overrides), self.assertRaisesRegex(RuntimeError, "^identity$"):
                self.attempt(dict(client_id="oaiapp_test", subject="account"))

    def test_invalid_signature(self):
        header, payload, sig = self.token("test").split(".")
        forged = header + "." + login._b64(b"{}") + "." + sig
        with patch.object(login, "_fetch", self.fetch), self.assertRaisesRegex(RuntimeError, "^identity$"):
            login._verify(forged)

    def test_no_plan_access(self):
        self.answer["scope"] = login.SCOPES
        self.scope = "openid email"
        with self.assertRaisesRegex(RuntimeError, "^scope$"):
            self.attempt()

    def test_cancel(self):
        self.cancel.set()
        with self.assertRaisesRegex(RuntimeError, "^cancelled$"):
            self.attempt()
        self.assertFalse(self.params)

    def test_untrusted_discovery_host(self):
        with self.assertRaisesRegex(RuntimeError, "^identity$"):
            login._fetch("https://auth.openai.com.invalid/keys")


if __name__ == "__main__":
    unittest.main()
