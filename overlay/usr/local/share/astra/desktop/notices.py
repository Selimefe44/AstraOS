"""In-memory freedesktop.org notification server with a bounded session history."""
from collections import OrderedDict
from datetime import datetime

from gi.repository import Gio, GLib

NAME = 'org.freedesktop.Notifications'
PATH = '/org/freedesktop/Notifications'
XML = '''<node><interface name="org.freedesktop.Notifications">
<method name="GetCapabilities"><arg direction="out" type="as"/></method>
<method name="Notify">
 <arg direction="in" type="s"/><arg direction="in" type="u"/><arg direction="in" type="s"/>
 <arg direction="in" type="s"/><arg direction="in" type="s"/><arg direction="in" type="as"/>
 <arg direction="in" type="a{sv}"/><arg direction="in" type="i"/>
 <arg direction="out" type="u"/>
</method>
<method name="CloseNotification"><arg direction="in" type="u"/></method>
<method name="GetServerInformation"><arg direction="out" type="s"/><arg direction="out" type="s"/>
 <arg direction="out" type="s"/><arg direction="out" type="s"/></method>
<signal name="NotificationClosed"><arg type="u"/><arg type="u"/></signal>
</interface></node>'''


class Notices:
    def __init__(self, update):
        self.history = OrderedDict()
        self.active = {}
        self.unread = 0
        self.next_id = 1
        self.update = update
        self.bus = None
        self.registration = 0
        self.available = False
        self.info = Gio.DBusNodeInfo.new_for_xml(XML)
        self.owner = Gio.bus_own_name(Gio.BusType.SESSION, NAME, Gio.BusNameOwnerFlags.NONE,
                                      self.register, self.acquired, self.lost)

    def register(self, bus, _name):
        self.bus = bus
        self.registration = bus.register_object(PATH, self.info.interfaces[0], self.call, None, None)

    def acquired(self, *_):
        self.available = True

    def lost(self, *_):
        self.available = False

    def close(self, n, reason):
        existed = n in self.active
        timer = self.active.pop(n, 0)
        if timer and reason != 1:
            GLib.source_remove(timer)
        if existed and self.bus:
            self.bus.emit_signal(None, PATH, NAME, 'NotificationClosed', GLib.Variant('(uu)', (n, reason)))
        return False

    def call(self, conn, sender, path, interface, method, args, reply):
        if method == 'GetCapabilities':
            reply.return_value(GLib.Variant('(as)', (['body'],)))
        elif method == 'GetServerInformation':
            reply.return_value(GLib.Variant('(ssss)', ('AstraOS', 'AstraOS', '1.0', '1.2')))
        elif method == 'CloseNotification':
            self.close(args.unpack()[0], 3)
            reply.return_value(None)
        elif method == 'Notify':
            app, replacement, icon, title, body, actions, hints, timeout = args.unpack()
            n = replacement if replacement in self.active else self.next_id
            if n == self.next_id:
                self.next_id += 1
            first = n not in self.active
            timer = self.active.pop(n, 0)
            if timer:
                GLib.source_remove(timer)
            self.history[n] = (datetime.now().strftime('%H:%M'), app[:100], title[:512], body[:2048])
            self.history.move_to_end(n)
            if len(self.history) > 60:
                old, _ = self.history.popitem(last=False)
                self.close(old, 2)
            delay = 5000 if timeout < 0 else timeout
            self.active[n] = GLib.timeout_add(delay, self.close, n, 1) if delay else 0
            if first:
                self.unread = min(60, self.unread + 1)
            reply.return_value(GLib.Variant('(u)', (n,)))
            self.update()
