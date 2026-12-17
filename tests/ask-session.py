"""Exercise real GTK → OAuth loopback → session → catalog → SSE with offline HTTP fixtures."""
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import time
from unittest.mock import patch

from chat_login import SignIn
from chat_inference import catalog, reply, event, END

exe = Path(__file__).resolve().parents[1] / "overlay/usr/local/bin/astra-ask"
panel = runpy.run_path(str(exe), run_name="session_check")
Gtk, Gdk, GLib = (panel[key] for key in ("Gtk", "Gdk", "GLib"))


def pump(waiting, timeout=8):
    end = time.monotonic() + timeout
    while waiting():
        while GLib.MainContext.default().iteration(False):
            pass
        assert time.monotonic() < end
        time.sleep(.01)


def stream(text):
    return reply(b"".join(event("response.output_text.delta", delta=x) for x in text.splitlines(True)) + END)


with tempfile.TemporaryDirectory() as temp:
    store = panel["accounts"].Store
    with patch.object(panel["accounts"], "Store", lambda: store(temp)):
        app = panel["Ask"]()
    app.register(None)
    assert not app.get_is_remote()
    app.activate()
    fixture = SignIn()
    fixture.setUpClass()
    fixture.setUp()
    fixture.overrides["email"] = "test@example.invalid"
    try:
        with (patch.object(Gtk, "show_uri_on_window", side_effect=lambda win, url, stamp: fixture.open_url(url)),
              patch.object(panel["login"], "_fetch", side_effect=fixture.fetch),
              patch.object(app, "welcome") as welcome,
              patch.object(panel["inference"].http.client, "HTTPSConnection") as transport):
            app.preview.get_buffer().set_text("Live Mode nedir?")
            app.signin.clicked()
            pump(lambda: app.busy)
            fixture.thread.join(3)
            welcome.assert_called_once()
            assert app.signed_in() and app.send.get_sensitive() and fixture.statuses == [400, 400, 200]
            assert not transport.called
            # Read the persisted record again, without another sign-in.
            app.store = store(temp)
            http = transport.return_value
            http.getresponse.side_effect = [
                catalog(), stream("AstraOS’u kurmadan denediğin geçici oturumdur."),
                catalog(), stream("Kapanışta Live oturumundaki değişiklikler silinir.\nÖnemli dosyalarını önceden yedekle."),
            ]
            app.send.clicked()
            pump(lambda: app.busy)
            app.preview.get_buffer().set_text("Dosyalarım kalır mı?")
            app.send.clicked()
            pump(lambda: app.busy)
            body = json.loads(http.request.call_args.kwargs["body"])
            assert body["input"] == app.history[:-1] and len(body["input"]) == 3
            assert body["store"] is False and body["stream"] is True
            assert "yedekle" in app.history[-1]["content"]
            if target := os.getenv("ASTRA_SESSION_SCREENSHOT"):
                app.status.set_text("Yerel test · Örnek yanıtlar" if app.tr else "Offline test · Sample answers")
                deadline = time.monotonic() + .5
                pump(lambda: time.monotonic() < deadline)
                w = app.window.get_window()
                shot = Gdk.pixbuf_get_from_window(w, 0, 0, w.get_width(), w.get_height())
                shot.savev(target, "png", [], [])
            # A second session changing the account must never leak the old context.
            store(temp).select(None)
            app.preview.get_buffer().set_text("Do not send")
            app.send.clicked()
            pump(lambda: app.busy)
            assert http.request.call_count == 4 and not app.history and not app.signed_in()
            assert not app.preview.get_buffer().get_char_count()
            assert not app.send.get_sensitive()
            print("PASS GTK session, loopback, persisted login, two offline SSE replies, external account switch")
    finally:
        fixture.doClassCleanups()
        app.window.destroy()
