"""Offline checks for the optional astra-qa network diagnostics."""
import errno
import io
import json
from pathlib import Path
import runpy
import socket
import ssl
import sys
import unittest
from unittest.mock import patch, MagicMock
import urllib.error


qa = runpy.run_path(str(Path(__file__).resolve().parents[1] / "overlay/usr/local/bin/astra-qa"))


class NetworkProbe(unittest.TestCase):
    def setUp(self):
        self.open = self.enterContext(patch("urllib.request.urlopen"))
        self.proxies = self.enterContext(patch("urllib.request.getproxies", return_value={}))
        self.enterContext(patch("urllib.request.proxy_bypass", return_value=False))

    def run_cli(self, *options):
        with patch.object(sys, "argv", ["astra-qa", *options]), patch("shutil.which", return_value=None), \
             patch("time.sleep"), patch("sys.stdout", new_callable=io.StringIO) as out:
            rc = qa["main"]()
            return rc, json.loads(out.getvalue())

    def test_opt_in(self):
        rc, info = self.run_cli()
        self.assertEqual(rc, 0)
        self.assertNotIn("network_dns", info)
        self.open.assert_not_called()
        self.proxies.assert_not_called()

    def test_success(self):
        self.open.return_value.__enter__.return_value.status = 200
        rc, info = self.run_cli("--network")
        self.assertEqual((rc, info["network_https"]), (0, 200))
        self.assertTrue(all(info["network_" + k] for k in ("dns", "tcp", "tls")))
        self.open.assert_called_once()
        self.assertEqual(self.open.call_args.args[0].get_method(), "HEAD")

    def test_stages(self):
        for cause, stage, states in [
            (socket.gaierror(-2, "secret"), "dns", (False, None, None)),
            (OSError(errno.ENETUNREACH, "secret"), "tcp", (True, False, None)),
            (ConnectionRefusedError(errno.ECONNREFUSED, "secret"), "tcp", (True, False, None)),
            (ssl.SSLCertVerificationError("secret"), "tls", (True, True, False)),
            (TimeoutError("secret"), "unknown", (None, None, None)),
            (OSError("secret"), "unknown", (None, None, None)),
        ]:
            with self.subTest(stage=stage):
                self.open.side_effect = urllib.error.URLError(cause)
                rc, info = self.run_cli("--network")
                self.assertEqual(rc, 1)
                self.assertEqual(info["network_failure_stage"], stage)
                self.assertEqual(tuple(info["network_" + k] for k in ("dns", "tcp", "tls")), states)
                self.assertNotIn("secret", str(info))

    def test_proxy_error_safe(self):
        self.proxies.return_value = {"https": "http://user:secret@proxy.invalid"}
        self.open.side_effect = urllib.error.HTTPError("https://secret", 503, "secret", {}, MagicMock())
        rc, info = self.run_cli("--network")
        self.assertEqual((rc, info["network_route"], info["network_https"]), (1, "proxy", 503))
        self.assertEqual(info["network_failure_stage"], "http")
        self.assertNotIn("secret", str(info))


if __name__ == "__main__":
    unittest.main()
