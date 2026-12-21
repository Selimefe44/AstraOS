#!/usr/bin/python3
"""Run only on a disposable X11 display and session bus with temporary XDG directories.

Start Xvfb and xfwm4 before running this file. It creates two test windows, switches
workspaces, posts a notification and changes desktop preferences for the test user.
"""
import os
from pathlib import Path
import runpy
import subprocess
import time

from gi.repository import GLib

if os.environ.get('ASTRA_DISPOSABLE_DESKTOP') != '1':
    raise SystemExit('Set ASTRA_DISPOSABLE_DESKTOP=1 for an isolated test session')
source = Path(__file__).resolve().parents[1] / 'overlay/usr/local/bin/astra-desktop'
panel = runpy.run_path(str(source))
shell = panel['Shelf']()
Gtk = panel['Gtk']


def wait(predicate, explanation, timeout=4):
    context = GLib.MainContext.default()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        while context.iteration(False):
            pass
        if predicate():
            print(explanation, flush=True)
            return
        time.sleep(0.01)
    raise AssertionError((explanation, shell.state, shell.x.snapshot()))


wait(lambda: shell.x.property(shell.x.root, '_NET_SUPPORTING_WM_CHECK'), 'EWMH window manager active')
wait(lambda: shell.x.property(shell.win.get_window().get_xid(), '_NET_WM_STRUT_PARTIAL')[3] == shell.height >= 38,
     'Panel reserves bottom work area')
wait(lambda: shell.win.get_size()[0] == shell.width, 'Shelf fits monitor after window allocation')
assert shell.files in shell.pins and len(shell.pins) == 5
shell.start.clicked()
wait(lambda: shell.popup.get_visible() and shell.popup_kind == 'launcher', 'Application launcher opened')
def menu_above_dock():
    popup = shell.popup
    if not popup or not popup.get_mapped():
        return False
    width, height = popup.get_size()
    left, top = popup.get_position()
    return height >= 120 and left >= 0 and top >= 0 and 0 <= shell.win.get_position()[1] - top - height <= 12

wait(menu_above_dock, 'Launcher is visible above dock')
shell.dismiss()
test_window = Gtk.Window()
test_window.set_title('AstraOS test window')
test_window.show_all()
wait(lambda: any(t == 'AstraOS test window' for _, t in shell.state[3]), 'Task appears in active workspace')
test_window.set_title('AstraOS renamed window')
wait(lambda: any(t == 'AstraOS renamed window' for _, t in shell.state[3]), 'Task titles track X11 events')
if shell.state[1] < 2:
    raise AssertionError('Test requires at least two X11 workspaces')
current, count = shell.state[:2]
# Wait for Xfwm4 to finish mapping and focusing the new window before switching.
wait(lambda: shell.state[2] == test_window.get_window().get_xid(), 'Test window received initial focus')
target = (current + 1) % count
# A longer stress run can exercise the same transitions repeatedly.
for _ in range(int(os.environ.get("ASTRA_WORKSPACE_ROUNDS", "1"))):
    time.sleep(.25)
    shell.switch(target)
    wait(lambda: shell.state[0] == target and not shell.state[3], 'Workspace switch hides other workspace tasks')
    time.sleep(.25)
    shell.switch(current)
    wait(lambda: shell.state[0] == current and shell.state[3], 'Returning restores task list')

# Emulate events arriving while Xlib is already answering another request.
# The fd doesn't become readable a second time for those buffered events.
snapshot = shell.x.snapshot
def during_read():
    old = snapshot()
    shell.x.snapshot = snapshot
    test_window.set_title("Updated during snapshot")
    test_window.get_display().sync()
    deadline = time.monotonic() + 2
    while not shell.x.pending():
        assert time.monotonic() < deadline
        time.sleep(.01)
    return old

shell.x.changed_windows()
shell.x.snapshot = during_read
shell.refresh_windows()
wait(lambda: any(t == 'Updated during snapshot' for _, t in shell.state[3]),
     'Xlib queued updates reach the task list')
shell.focus(test_window.get_window().get_xid())
wait(lambda: shell.state[2] == test_window.get_window().get_xid(), 'Task button focuses application')
test_window.destroy()
wait(lambda: not shell.state[3], 'Closed windows leave shelf')
shell.controls.clicked()
wait(lambda: shell.popup_kind == 'controls', 'System controls opened')
wait(menu_above_dock, 'Control menu is visible above dock')
shell.preferences(shell.controls)
shell.save('theme', 'dark')
wait(lambda: subprocess.check_output(['xfconf-query', '-c', 'xfwm4', '-p', '/general/theme'],
                                    text=True).strip() == 'Astra-Dark', 'Dark window theme propagated')
shell.save('language', 'tr')
wait(lambda: shell.tr('English', 'Türkçe') == 'Türkçe', 'Language switched')
shell.save('performance', True)
wait(lambda: not Gtk.Settings.get_default().get_property('gtk-enable-animations'), 'Reduced motion applied')
shell.dismiss()
client = subprocess.Popen(['gdbus', 'call', '--session', '--dest', 'org.freedesktop.Notifications',
                           '--object-path', '/org/freedesktop/Notifications', '--method',
                           'org.freedesktop.Notifications.Notify', 'Astra test', '0', '', 'Test',
                           'Notification body', '[]', '{}', '30000'])
wait(lambda: client.poll() == 0 and len(shell.notices.history) == 1, 'Notification delivered via session bus')
shell.bell.clicked()
wait(lambda: shell.popup_kind == 'notifications' and shell.notices.unread == 0, 'Notification center opened')
shell.clear_history()
assert not shell.notices.history
print('Notification history cleared')
