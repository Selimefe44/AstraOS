"""Run under a disposable Xvfb session with D-Bus and Xfwm4."""
from pathlib import Path
import os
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
    if (frame.height <= area.height and frame.x + frame.width == area.x + area.width
            and window.get_size().width == min(404, max(354, round(area.width * .307)))):
        break
    assert time.monotonic() < deadline, "panel outside desktop work area"
    time.sleep(.02)
assert not window.get_titlebar().get_title(), "GTK title would duplicate the custom masthead"
print("Ask GTK client and frame",tuple(window.get_size()),frame.width,frame.height,area.width,area.height)
# The 0.4 design caps the content width at 404 px. Xfwm adds resize
# handles outside that width (6 px per side on Xvfb with Adwaita).
assert window.get_size().width == min(404, max(354, round(area.width * .307)))
assert 0 <= frame.width - window.get_size().width <= 12
assert frame.width < area.width / 2
assert frame.y >= area.y and frame.y + frame.height <= area.y + area.height
assert not app.send.get_sensitive() and app.placeholder.get_visible()

if path := os.getenv("ASTRA_WELCOME_SCREENSHOT"):
    until = time.monotonic() + .4
    while time.monotonic() < until:
        while GLib.MainContext.default().iteration(False):
            pass
        time.sleep(.01)
    drawable = window.get_window()
    capture = Gdk.pixbuf_get_from_window(drawable, 0, 0, drawable.get_width(), drawable.get_height())
    capture.savev(path, "png", [], [])

clip = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
clip.set_text("before", -1)
buf = app.preview.get_buffer()
buf.set_text("ğök")
assert not app.send.get_sensitive() and not app.placeholder.get_visible()
assert app.counter.get_text().startswith("3 ")
assert clip.wait_for_text() == "before"
for control in (app.signin, app.preview, app.send, *app.choices.values()):
    x, y = control.translate_coordinates(window, 0, 0)
    assert 0 <= x and x + control.get_allocated_width() <= frame.width
    assert 0 <= y and y + control.get_allocated_height() <= frame.height
assert app.signin.get_visible() and not app.usage.get_visible()
for action, button in app.choices.items():
    button.clicked()
    assert app.action.get_active_id() == action
    assert button.get_style_context().has_class("chosen")
    assert buf.get_text(*buf.get_bounds(), True) == "ğök"
    assert not app.send.get_sensitive()
assert app.stack.get_visible_child_name() == "welcome"
app.clear.clicked()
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
