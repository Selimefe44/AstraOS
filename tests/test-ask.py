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
app.copy.clicked()
assert clipboard.wait_for_text().endswith("\n\nAstraOS release notes")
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
    assert clipboard.wait_for_text().endswith("AstraOS release notes")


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
    assert clipboard.wait_for_text().endswith("AstraOS release notes")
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
    assert clipboard.wait_for_text().endswith("AstraOS release notes")
    print("PASS VTE terminal selection and Explain menu")
with patch.object(Gtk, "show_uri_on_window") as show:
    app.open_login()
    show.assert_called_once_with(window, "https://chatgpt.com/auth/login", Gdk.CURRENT_TIME)
launch("--stdin", "--action", "explain", data="ls -lh ~/Documents")
drain()
if target := os.getenv("ASTRA_ASK_SCREENSHOT"):
    w = window.get_window()
    shot = Gdk.pixbuf_get_from_window(w, 0, 0, w.get_width(), w.get_height())
    shot.savev(target, "png", [], [])
print("PASS D-Bus handoff, single window, prompt review, explicit copy, file and folder metadata, editor and notes menu selection, fixed sign-in URL")
