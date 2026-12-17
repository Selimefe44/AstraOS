"""Run under a disposable Xvfb session with D-Bus and Xfwm4."""
from pathlib import Path
import runpy
import time
import tempfile
from unittest.mock import patch

src = Path(__file__).resolve().parents[1] / "overlay/usr/local/bin/astra-ask"
panel = runpy.run_path(str(src), run_name="astra_panel_qa")
Gtk, Gdk, GLib = (panel[key] for key in ("Gtk", "Gdk", "GLib"))
scratch = tempfile.TemporaryDirectory()
store = panel["accounts"].Store(scratch.name)
with patch.object(panel["accounts"], "Store", return_value=store):
    app = panel["Ask"]()
app.register(None)
assert not app.get_is_remote(), "use a disposable session bus"
app.activate()
window = app.window
display = window.get_display()
area = (display.get_primary_monitor() or display.get_monitor(0)).get_workarea()
deadline = time.monotonic() + 3
while True:
    while GLib.MainContext.default().iteration(False):
        pass
    frame = window.get_window().get_frame_extents()
    if frame.height <= area.height and frame.x + frame.width == area.x + area.width:
        break
    assert time.monotonic() < deadline, "panel outside desktop work area"
    time.sleep(.02)
assert not window.get_titlebar().get_title(), "GTK title would duplicate the custom masthead"
assert 300 <= frame.width <= 410
assert frame.y >= area.y and frame.y + frame.height <= area.y + area.height
assert not app.send.get_sensitive() and app.placeholder.get_visible()

clip = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
clip.set_text("before", -1)
buf = app.preview.get_buffer()
buf.set_text("ğök")
assert not app.send.get_sensitive() and not app.placeholder.get_visible()
assert app.counter.get_text().startswith("3 ")
assert clip.wait_for_text() == "before"
assert app.signin.get_visible() and not app.usage.get_visible()
app.reset()
assert not app.send.get_sensitive() and app.action.get_active_id() == "ask"
assert clip.wait_for_text() == "before"
assert app.placeholder.get_visible()

footer = window.get_child().get_children()[-1]
buttons = footer.get_children()[-1].get_children()
assert len(buttons) == 4
with patch("subprocess.Popen") as launch:
    for button, tool in zip(buttons, ("files", "notes", "editor", "data")):
        button.clicked()
        launch.assert_called_with(["/usr/local/bin/astra-" + tool])
window.destroy()
print("PASS dock bounds, free-form prompt, explicit approval, reset, four local launch targets")
