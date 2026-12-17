# SPDX-License-Identifier: MIT
"""Offline account lifecycle tests. Only synthetic credentials are used."""
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "overlay/usr/local/share/astra/chat"))
import accounts


class Session(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name) / "chat"
        self.state = self.folder / "accounts.json"
        self.store = self.open()
        mock = patch.object(accounts, "_request")
        self.request = mock.start()
        self.addCleanup(mock.stop)
        self.login = dict(client_id="local", subject="subject1", email="a@example.org",
                          issuer=accounts.ISSUER, access_token="test_access",
                          refresh_token="test_refresh", id_token="test_id",
                          scopes=[accounts.PLAN], expires_at=time.time() + 3600)

    def open(self):
        return accounts.Store(self.folder)

    def test_private_persistent(self):
        self.assertTrue(self.store.save_login(self.login))
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.folder.stat().st_mode & 0o777, 0o700)
        self.assertEqual(self.store.host_id, self.open().host_id)
        self.assertEqual(self.open().token(), "test_access")
        self.request.assert_not_called()
        self.assertFalse(self.open().save_login(self.login))
        self.state.chmod(0o644)
        with self.assertRaisesRegex(RuntimeError, "^storage$"):
            self.open()

    def test_link_denied(self):
        target = self.state.rename(self.folder / "target")
        self.state.symlink_to(target)
        with self.assertRaisesRegex(RuntimeError, "^storage$"):
            self.open()

    def test_account_boundary(self):
        self.store.save_login(self.login)
        with self.assertRaisesRegex(RuntimeError, "^auth$"):
            self.store.save_login(dict(self.login, subject="other"))
        other = self.open()
        other.select(None)
        other.save_login(dict(self.login, client_id="second", subject="other", access_token="new"))
        with self.assertRaisesRegex(RuntimeError, "^auth$"):
            self.store.token()
        self.assertEqual(other.token(), "new")
        self.store.select("local")
        self.assertEqual(self.store.token(), "test_access")

    def test_refresh_rotation(self):
        self.store.save_login(dict(self.login, expires_at=1))
        other = self.open()
        self.request.return_value = 200, dict(access_token="fresh", refresh_token="rotated", expires_in=3600)
        self.assertEqual(self.store.token(), "fresh")
        self.assertEqual(other.token(force=True), "fresh")
        self.request.assert_called_once_with(accounts.TOKEN, dict(grant_type="refresh_token",
            refresh_token="test_refresh", client_id="local", resource=accounts.RESOURCE))
        self.assertEqual(self.open().accounts["local"]["refresh_token"], "rotated")

    def test_refresh_recovery(self):
        self.store.save_login(self.login)
        self.request.return_value = 502, {"error": "sensitive"}
        with self.assertRaisesRegex(RuntimeError, "^network$"):
            self.store.token(force=True)
        self.assertEqual(self.open().token(), "test_access")
        self.request.return_value = 400, {"error": "invalid_grant"}
        with self.assertRaisesRegex(RuntimeError, "^auth$"):
            self.store.token(force=True)
        self.assert_logged_out()

    def test_scope_reduction(self):
        self.store.save_login(self.login)
        self.request.return_value = 200, dict(access_token="fresh", scope="openid", expires_in=120)
        with self.assertRaisesRegex(RuntimeError, "^scope$"):
            self.store.token(force=True)
        self.assert_logged_out()

    def assert_logged_out(self):
        store = self.open()
        self.assertEqual(store.active, "local")
        self.assertEqual(set(store.accounts["local"]), {"client_id", "subject", "email", "issuer"})
        with self.assertRaisesRegex(RuntimeError, "^auth$"):
            store.token()
        store.select("local")
        self.assertFalse(store.save_login(self.login))

    def test_logout(self):
        self.store.save_login(self.login)
        self.request.side_effect = [(200, dict(issuer=accounts.ISSUER,
            revocation_endpoint=accounts.ISSUER + "/revoke")), (200, {})]
        self.assertTrue(self.store.logout())
        self.request.assert_called_with("/revoke", dict(token="test_refresh",
            client_id="local", token_type_hint="refresh_token"))
        self.assert_logged_out()

    def test_logout_reject_unknown_origin(self):
        self.store.save_login(self.login)
        self.request.return_value = 200, dict(issuer=accounts.ISSUER,
            revocation_endpoint="https://auth.openai.com.example.org/revoke")
        self.assertFalse(self.store.logout())
        self.request.assert_called_once()
        self.assert_logged_out()

    def test_logout_network_failure(self):
        self.store.save_login(self.login)
        self.request.side_effect = RuntimeError("network")
        with patch.object(accounts.time, "sleep"):
            self.assertFalse(self.store.logout())
        self.assertEqual(self.request.call_count, 2)
        self.assert_logged_out()


if __name__ == "__main__":
    unittest.main()
