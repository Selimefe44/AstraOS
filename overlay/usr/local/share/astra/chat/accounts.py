# SPDX-License-Identifier: MIT
"""Local SIWC registrations. All network calls must run off the GTK thread."""
import fcntl
import http.client
import json
import math
import os
from pathlib import Path
import secrets
import stat
import time
from urllib.parse import urlencode, urlsplit
import uuid


ISSUER = "https://auth.openai.com"
TOKEN = "/api/accounts/oauth/token"
RESOURCE = "https://api.openai.com/v1"
PLAN = "chatgpt.tokens.use.direct"
INVALID = {"invalid_grant", "invalid_refresh_token", "token_expired",
           "refresh_token_expired", "refresh_token_invalidated", "refresh_token_reused"}


def _request(path, form=None):
    # Never forward credentials through a redirect, environment proxy or arbitrary host.
    conn = http.client.HTTPSConnection("auth.openai.com", timeout=12)
    try:
        if form is None:
            conn.request("GET", path)
        else:
            conn.request("POST", path, urlencode(form),
                         {"Content-Type": "application/x-www-form-urlencoded"})
        with conn.getresponse() as response:
            raw = response.read(262145)
            if len(raw) > 262144:
                raise ValueError()
            try:
                data = json.loads(raw) if raw else {}
            except ValueError:
                data = {}
            return response.status, data if isinstance(data, dict) else {}
    except (OSError, http.client.HTTPException, ValueError, RecursionError):
        raise RuntimeError("network") from None
    finally:
        conn.close()


def _revoke(client, refresh):
    for attempt in range(2):
        try:
            status, data = _request("/.well-known/openid-configuration")
            if status == 200:
                url = urlsplit(data.get("revocation_endpoint") or "")
                if (data.get("issuer") != ISSUER or url.scheme != "https"
                        or url.netloc != "auth.openai.com" or not url.path.startswith("/")
                        or url.path.startswith("//") or url.query or url.fragment):
                    return False
                status, _ = _request(url.path, {"token": refresh, "client_id": client,
                                               "token_type_hint": "refresh_token"})
            if status < 500:
                return status == 200
        except (RuntimeError, TypeError, ValueError, AttributeError):
            pass
        if not attempt:
            time.sleep(0.5)
    return False


def _registration(record):
    return {key: record[key] for key in ("client_id", "subject", "email", "issuer") if key in record}


def _valid(value):
    return isinstance(value, str) and bool(value) and value.isascii() and all(32 < ord(c) < 127 for c in value)


def _expires(value):
    return type(value) in (float, int) and math.isfinite(value) and value > 0


def _check(record):
    if not isinstance(record, dict) or not _valid(record.get("client_id")):
        raise ValueError()
    if record["client_id"] == "dynamic_agent_client" or not record.get("subject"):
        raise ValueError()
    if not isinstance(record.get("email", ""), str) or not isinstance(record["subject"], str):
        raise ValueError()
    if "access_token" in record:
        if not _valid(record["access_token"]) or not _expires(record.get("expires_at")):
            raise ValueError()
        if not isinstance(record.get("scopes"), list) or not all(map(_valid, record["scopes"])):
            raise ValueError()


class Store:
    def __init__(self, directory=None):
        self.directory = Path(directory) if directory else Path.home() / ".local/state/astra/chat"
        self.active = None
        self._locked(self._load)

    def _locked(self, operation, *args):
        # Lock the directory, which remains stable across atomic file replacement.
        try:
            self.directory.mkdir(parents=True, mode=0o700, exist_ok=True)
            fd = os.open(self.directory, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
            try:
                attrs = os.fstat(fd)
                if attrs.st_uid != os.getuid() or stat.S_IMODE(attrs.st_mode) != 0o700:
                    raise ValueError()
                fcntl.flock(fd, fcntl.LOCK_EX)
                return operation(fd, *args)
            finally:
                os.close(fd)
        except (OSError, ValueError, KeyError, TypeError, OverflowError, RecursionError, AttributeError):
            raise RuntimeError("storage") from None

    def _load(self, fd):
        try:
            state_fd = os.open("accounts.json", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        except FileNotFoundError:
            if hasattr(self, "host_id"):
                raise RuntimeError("storage")
            self.host_id = uuid.uuid4().urn
            self.accounts = {}
            self.welcomed = False
            self._write(fd)
            return
        with os.fdopen(state_fd, "rb") as file:
            attrs = os.fstat(file.fileno())
            if (not stat.S_ISREG(attrs.st_mode) or attrs.st_uid != os.getuid()
                    or stat.S_IMODE(attrs.st_mode) != 0o600 or attrs.st_size > 8 * 1024**2):
                raise ValueError()
            data = json.load(file)
        host = data["host_id"]
        if uuid.UUID(host).urn != host or host != getattr(self, "host_id", host):
            raise ValueError()
        for client, record in data["accounts"].items():
            _check(record)
            if client != record["client_id"]:
                raise ValueError()
        self.host_id = host
        self.accounts = data["accounts"]
        self.welcomed = data["welcomed"]
        self.active = data["active"]
        if self.active is not None and self.active not in self.accounts:
            raise ValueError()

    def _write(self, fd):
        state = dict(accounts=self.accounts, host_id=self.host_id, active=self.active, welcomed=self.welcomed)
        raw = json.dumps(state, allow_nan=False).encode()
        if len(raw) > 8 * 1024**2:
            raise ValueError()
        tmp = ".login-" + secrets.token_hex(16)
        out = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode=0o600, dir_fd=fd)
        try:
            with os.fdopen(out, "wb") as file:
                file.write(raw)
                file.flush()
                os.fsync(file.fileno())
            os.replace(tmp, "accounts.json", src_dir_fd=fd, dst_dir_fd=fd)
            os.fsync(fd)
        finally:
            try:
                os.unlink(tmp, dir_fd=fd)
            except FileNotFoundError:
                pass

    def save_login(self, record):
        return self._locked(self._save_login, record)

    def _save_login(self, fd, record):
        self._load(fd)
        _check(record)
        if PLAN not in record.get("scopes", []):
            raise RuntimeError("scope")
        client = record["client_id"]
        previous = self.accounts.get(client)
        if not record.get("access_token") or (previous and previous["subject"] != record["subject"]):
            raise RuntimeError("auth")
        first = not self.welcomed
        self.accounts[client] = dict(record)
        self.active = client
        self.welcomed = True
        self._write(fd)
        return first

    def select(self, client_id):
        self._locked(self._select, client_id)

    def _select(self, fd, client):
        self._load(fd)
        if client is not None and client not in self.accounts:
            raise RuntimeError("auth")
        self.active = client
        self._write(fd)

    def _current(self, fd):
        selected = self.active
        self._load(fd)
        if selected is None or selected != self.active:
            # Fail closed on another process switching accounts.
            self.active = None
            raise RuntimeError("auth")
        return self.accounts[selected]

    def token(self, force=False):
        return self._locked(self._token, force)

    def _token(self, fd, force):
        prior = self.accounts.get(self.active, {}).get("access_token")
        record = self._current(fd)
        token = record.get("access_token")
        if not token:
            raise RuntimeError("auth")
        if PLAN not in record["scopes"]:
            raise RuntimeError("scope")
        if (not force or prior != token) and time.time() + 90 < record["expires_at"]:
            return token
        if not record.get("refresh_token"):
            self._forget(fd, "auth")
        status, data = _request(TOKEN, dict(grant_type="refresh_token", client_id=self.active,
                                            refresh_token=record["refresh_token"], resource=RESOURCE))
        if status != 200:
            error = data.get("error")
            if isinstance(error, dict):
                error = error.get("code")
            if status in (400, 401) and isinstance(error, str) and error in INVALID:
                self._forget(fd, "auth")
            raise RuntimeError("network")
        token = data.get("access_token")
        refresh = data.get("refresh_token", record["refresh_token"])
        if not _valid(token) or not _valid(refresh) or not _expires(data.get("expires_in")):
            raise RuntimeError("network")
        if "scope" in data:
            if not isinstance(data["scope"], str) or PLAN not in data["scope"].split():
                self._forget(fd, "scope")
            record["scopes"] = data["scope"].split()
        # Retain only the previously verified identity, never trust new ID claims here.
        record.update(access_token=token, refresh_token=refresh,
                      expires_at=time.time() + data["expires_in"])
        self._write(fd)
        return token

    def _forget(self, fd, error=None):
        self.accounts[self.active] = _registration(self.accounts[self.active])
        self._write(fd)
        if error:
            raise RuntimeError(error)

    def logout(self):
        return self._locked(self._logout)

    def _logout(self, fd):
        record = self._current(fd)
        refresh = record.get("refresh_token")
        confirmed = bool(refresh) and _revoke(self.active, refresh)
        self._forget(fd)
        return confirmed
