"""Run with /usr/bin/python3 on a disposable GTK3 X11 display and session bus."""
import os
import runpy
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk

root = Path(__file__).resolve().parents[1]
exe = root / "overlay/usr/local/bin/astra-ask"
module = runpy.run_path(str(exe), run_name="astra_ask_qa")
# Isolate even manual test invocations from local credentials.
scratch = tempfile.TemporaryDirectory()
real_store = module["accounts"].Store
with patch.object(module["accounts"], "Store", lambda: real_store(scratch.name)):
    app = module["Ask"]()
app.register(None)
assert not app.get_is_remote(), "use a disposable session bus"
app.activate()
window = app.window
clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
clipboard.set_text("original clipboard", -1)


def drain():
    while GLib.MainContext.default().iteration(False):
        pass


def launch(*args, data=None):
    child = subprocess.Popen([str(exe), *args], stdin=subprocess.PIPE)
    if data:
        child.stdin.write(data.encode())
    child.stdin.close()
    deadline = time.monotonic() + 10
    try:
        while child.poll() is None:
            drain()
            assert time.monotonic() < deadline, "secondary process did not hand off"
            time.sleep(0.01)
        drain()
        assert child.returncode == 0
    finally:
        if child.poll() is None:
            child.kill()
            child.wait()


def preview_text():
    b = app.preview.get_buffer()
    return b.get_text(*b.get_bounds(), False)


launch("--stdin", "--action", "summarize", data="AstraOS release notes")
assert app.window is window and len(app.get_windows()) == 1
assert app.action.get_active_id() == "summarize"
assert preview_text() == "AstraOS release notes"
assert clipboard.wait_for_text() == "original clipboard"
assert not app.send.get_sensitive()
launch()
assert preview_text() == "AstraOS release notes"
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "demo.md"
    path.write_text("never read payload")
    launch("--file", str(path))
    assert path.name in preview_text() and "never read" not in preview_text()
    launch("--file", directory)
    assert path.name in preview_text() and directory not in preview_text()
# Exercise the actual editor menu signal and its asynchronous subprocess/pipe.
sys.path.insert(0, str(root / "overlay/usr/local/share/astra/context"))
os.environ["PATH"] = str(exe.parent) + os.pathsep + os.environ["PATH"]
def expect_preview(fragment):
    deadline = time.monotonic() + 8
    while fragment not in preview_text():
        drain()
        assert time.monotonic() < deadline, "context did not reach Ask"
        time.sleep(.02)
    assert app.window is window and len(app.get_windows()) == 1
    assert clipboard.wait_for_text() == "original clipboard"


# Follow the Files → question → single panel route without reading CSV contents.
files = runpy.run_path(str(exe.parent / "astra-files"), run_name="files_check")
data = runpy.run_path(str(exe.parent / "astra-data"), run_name="data_check")
sample = data["SHARE"] / "examples/sales-q3.csv"
browser = files["Files"](sample.parent)
browser.show_all()
drain()
browser.anchor = Gdk.Rectangle()
browser.anchor.x, browser.anchor.y = 10, 20
browser.anchor.width = browser.anchor.height = 1
file_menu = browser.menu(sample)
file_menu.get_children()[1].activate()
question = browser.question.get_child().get_children()[1]
question.set_text("Şehirleri karşılaştır")
question.emit("activate")
expect_preview("Şehirleri karşılaştır")
assert app.action.get_active_id() == "ask"
assert sample.name in preview_text() and "Yalova" not in preview_text()
assert str(sample.parent) not in preview_text()
browser.destroy()

# A deliberate row action should subsequently include only that row.
viewer = data["Viewer"](sample)
drain()
event = Gdk.Event.new(Gdk.EventType.BUTTON_PRESS)
event.window = viewer.table.get_bin_window()
event.x, event.y, event.button = 9, 8, 3
event.set_device(Gdk.Display.get_default().get_default_seat().get_pointer())
assert viewer.context_menu(viewer.table, event.button)
popup = Gtk.Menu.get_for_attach_widget(viewer.table)[0]
popup.get_children()[0].get_submenu().get_children()[0].activate()
expect_preview("Yalova")
assert "49310" in preview_text() and "İstanbul" not in preview_text()
assert app.action.get_active_id() == "explain"
popup.destroy()
viewer.destroy()
print("PASS inline file question and explicit single CSV row handoff")

from writer import Writer
for notes, expected_action in [(False, "fix"), (True, "edit")]:
    editor = Writer(app, notes)
    editor.show_all()
    sample = "print(6 * 7)" if not notes else "Notları düzenle"
    editor.buffer.set_text(sample)
    editor.buffer.select_range(*editor.buffer.get_bounds())
    menu = Gtk.Menu()
    editor.view.emit("populate-popup", menu)
    ask_item = menu.get_children()[0]
    assert ask_item.get_label() == "Ask ChatGPT" and ask_item.get_sensitive()
    ask_item.get_submenu().get_children()[-1].activate()
    deadline = time.monotonic() + 5
    while preview_text() != sample:
        drain()
        assert time.monotonic() < deadline, "editor context did not reach Ask panel"
        time.sleep(0.01)
    assert app.action.get_active_id() == expected_action
    assert clipboard.wait_for_text() == "original clipboard"
    menu.destroy()
    editor.destroy()
if os.getenv("ASTRA_TEST_VTE"):
    gi.require_version("Vte", "2.91")
    from gi.repository import Vte
    program = runpy.run_path(str(exe.parent / "astra-terminal"), run_name="astra_terminal_qa")
    result = []

    def exercise_terminal():
        try:
            shell_window = next(w for w in Gtk.Window.list_toplevels() if isinstance(w.get_child(), Gtk.ScrolledWindow) and isinstance(w.get_child().get_child(), Vte.Terminal))
            terminal = shell_window.get_child().get_child()
            terminal.feed(b"astra-qa-selected-output\r\n")
            # VTE processes queued terminal output on its next display frame.
            deadline = time.monotonic() + 2
            while True:
                drain()
                terminal.select_all()
                if "astra-qa-selected-output" in (terminal.get_text_selected(Vte.Format.TEXT) or ""):
                    break
                assert time.monotonic() < deadline, "test output was not visible in VTE"
                time.sleep(0.01)
            terminal.emit("popup-menu")
            menu = Gtk.Menu.get_for_attach_widget(terminal)[0]
            ask_item = menu.get_children()[0]
            assert ask_item.get_label() == "Ask ChatGPT" and ask_item.get_sensitive()
            ask_item.get_submenu().get_children()[0].activate()
            result.append(shell_window)
        except Exception as error:
            result.append(error)
        Gtk.main_quit()
        return GLib.SOURCE_REMOVE

    GLib.timeout_add(500, exercise_terminal)
    program["main"]()
    if isinstance(result[0], Exception):
        raise result[0]
    deadline = time.monotonic() + 5
    while "astra-qa-selected-output" not in preview_text():
        drain()
        assert time.monotonic() < deadline, "terminal selection did not reach Ask panel"
        time.sleep(0.01)
    assert app.action.get_active_id() == "explain"
    assert clipboard.wait_for_text() == "original clipboard"
    print("PASS VTE terminal selection and Explain menu")
def wait_for(predicate):
    deadline = time.monotonic() + 6
    while not predicate():
        drain()
        assert time.monotonic() < deadline, "worker did not finish"
        time.sleep(.01)
    drain()


def text_log():
    b = app.transcript
    return b.get_text(*b.get_bounds(), False)


def sign_in(host, previous, browse, cancel):
    assert browse("https://auth.openai.com/api/accounts/authorize")
    return dict(client_id="example", subject="example", email="test@example.invalid",
                scopes=[module["accounts"].PLAN], access_token="fixture", refresh_token="dummy",
                expires_at=time.time() + 600)


def reply(token, host, messages, emit, cancel):
    assert token == "fixture"
    emit("Merhaba")
    emit(" dünya")
    return "Merhaba dünya"


def interrupt(token, host, messages, emit, cancel):
    emit("partial")
    assert cancel.wait(5)
    raise RuntimeError("cancelled")


launch("--stdin", "--action", "explain", data="ls -lh ~/Documents")
with (patch.object(Gtk, "show_uri_on_window", return_value=True) as show,
     patch.object(module["login"], "login", side_effect=sign_in),
     patch.object(module["inference"], "stream", side_effect=reply) as api,
     patch.object(app, "welcome") as welcome,
     patch.object(module["accounts"], "_revoke", return_value=True)):
    app.signin.clicked()
    wait_for(lambda: not app.busy)
    welcome.assert_called_once()
    show.assert_called_once_with(window, "https://auth.openai.com/api/accounts/authorize", Gdk.CURRENT_TIME)
    assert not api.called and app.send.get_sensitive() and app.usage.get_visible()
    assert real_store(scratch.name).token() == "fixture"
    app.send.clicked()
    wait_for(lambda: not app.busy)
    assert api.call_args.args[2][0]["content"].endswith("ls -lh ~/Documents")
    assert "Merhaba dünya" in text_log() and not preview_text()
    app.preview.get_buffer().set_text("devam")
    app.send.clicked()
    wait_for(lambda: not app.busy)
    assert [m["role"] for m in api.call_args.args[2]] == ["user", "assistant", "user"]
    assert api.call_count == 2
    app.preview.get_buffer().set_text("stop me")
    api.side_effect = interrupt
    app.send.clicked()
    wait_for(lambda: "partial" in text_log())
    app.stop.clicked()
    wait_for(lambda: not app.busy)
    assert len(app.history) == 4 and preview_text() == "stop me"
    api.side_effect = RuntimeError("limit")
    app.send.clicked()
    wait_for(lambda: not app.busy)
    assert api.call_count == 4 and preview_text() == "stop me" and len(app.history) == 4
    assert clipboard.wait_for_text() == "original clipboard"
    # Starting a second login must not switch accounts until validation succeeds.
    with patch.object(module["login"], "login", side_effect=RuntimeError("denied")):
        app.select(None)
        wait_for(lambda: not app.busy)
        assert app.store.active == "example" and len(app.history) == 4
    another = sign_in(None, None, lambda _: True, None)
    another.update(client_id="two", subject="second")
    with patch.object(module["login"], "login", return_value=another):
        app.select(None)
        wait_for(lambda: not app.busy)
        assert app.store.active == "two" and not app.history and not preview_text()
    app.select("example")
    app.new.clicked()
    api.side_effect = reply
    for i in range(10):
        app.preview.get_buffer().set_text(f"turn {i}")
        app.send.clicked()
        wait_for(lambda: not app.busy)
    assert len(app.history) == 16 and app.history[0]["content"] == "turn 2"
    assert api.call_args.args[2][0]["content"] == "turn 1"
    assert len(api.call_args.args[2]) == 17
    app.new.clicked()
    assert not app.history and not preview_text() and "Merhaba" not in text_log()
    app.account.get_popup().get_children()[-1].activate()
    wait_for(lambda: not app.busy)
    assert not app.signed_in()
    app.signin.clicked()
    wait_for(lambda: not app.busy)
    welcome.assert_called_once()
    assert app.signed_in()
    app.account.get_popup().get_children()[-1].activate()
    wait_for(lambda: not app.busy)
    assert not app.signed_in()
print("PASS native chat with offline fixtures, approval, persisted session, context, Stop, limit, reset and logout")
launch("--stdin", "--action", "explain", data="ls -lh ~/Documents")
drain()
if target := os.getenv("ASTRA_ASK_SCREENSHOT"):
    w = window.get_window()
    shot = Gdk.pixbuf_get_from_window(w, 0, 0, w.get_width(), w.get_height())
    shot.savev(target, "png", [], [])
print("PASS D-Bus handoff, single window, prompt review, unchanged clipboard, file and folder metadata, editor and notes menu selection, browser authorization")
