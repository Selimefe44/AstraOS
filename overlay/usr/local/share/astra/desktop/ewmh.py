"""Minimal EWMH client for the AstraOS X11 panel, using the system Xlib."""
import ctypes as c
import ctypes.util


class ClientData(c.Union):
    _fields_ = [('b', c.c_char * 20), ('s', c.c_short * 10), ('l', c.c_long * 5)]


class ClientMessage(c.Structure):
    _fields_ = [('type', c.c_int), ('serial', c.c_ulong), ('send_event', c.c_int),
                ('display', c.c_void_p), ('window', c.c_ulong), ('message_type', c.c_ulong),
                ('format', c.c_int), ('data', ClientData)]


class Event(c.Union):
    _fields_ = [('client', ClientMessage), ('pad', c.c_long * 24)]


class DesktopWindows:
    def __init__(self):
        self.x = c.CDLL(ctypes.util.find_library('X11'))
        ulong, ptr, integer = c.c_ulong, c.c_void_p, c.c_int
        signatures = {
            'XOpenDisplay': (ptr, [c.c_char_p]), 'XCloseDisplay': (integer, [ptr]),
            'XDefaultRootWindow': (ulong, [ptr]), 'XConnectionNumber': (integer, [ptr]),
            'XSelectInput': (integer, [ptr, ulong, c.c_long]), 'XFlush': (integer, [ptr]),
            'XPending': (integer, [ptr]), 'XNextEvent': (integer, [ptr, c.POINTER(Event)]),
            'XInternAtom': (ulong, [ptr, c.c_char_p, integer]), 'XFree': (integer, [ptr]),
            'XSendEvent': (integer, [ptr, ulong, integer, c.c_long, c.POINTER(Event)]),
            'XChangeProperty': (integer, [ptr, ulong, ulong, ulong, integer, integer, ptr, integer]),
            'XGetWindowProperty': (integer, [ptr, ulong, ulong, c.c_long, c.c_long, integer,
                                   ulong, c.POINTER(ulong), c.POINTER(integer), c.POINTER(ulong),
                                   c.POINTER(ulong), c.POINTER(ptr)]),
        }
        for name, (kind, args) in signatures.items():
            func = getattr(self.x, name)
            func.restype, func.argtypes = kind, args
        self.d = self.x.XOpenDisplay(None)
        if not self.d:
            raise RuntimeError('Cannot connect to X11')
        # A window may close between reading the EWMH list and querying its title.
        # Preserve GDK's error handler for all other X connections in this process.
        callback = c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_void_p)
        self.x.XSetErrorHandler.restype = c.c_void_p
        self.x.XSetErrorHandler.argtypes = [callback]
        def xerror(display, event):
            if display == self.d:
                return 0
            return self.previous_handler(display, event) if self.previous_handler else 0
        self.error_handler = callback(xerror)
        previous = self.x.XSetErrorHandler(self.error_handler)
        self.previous_handler = callback(previous) if previous else None
        self.root = self.x.XDefaultRootWindow(self.d)
        self.fd = self.x.XConnectionNumber(self.d)
        self.atoms = {}
        self.watched = set()
        self.x.XSelectInput(self.d, self.root, 1 << 22)
        self.x.XFlush(self.d)

    def atom(self, name):
        if name not in self.atoms:
            self.atoms[name] = self.x.XInternAtom(self.d, name.encode('ascii'), 0)
        return self.atoms[name]

    def property(self, win, name):
        kind, fmt, count, extra, data = c.c_ulong(), c.c_int(), c.c_ulong(), c.c_ulong(), c.c_void_p()
        status = self.x.XGetWindowProperty(self.d, win, self.atom(name), 0, 4096, 0, 0,
                                           c.byref(kind), c.byref(fmt), c.byref(count),
                                           c.byref(extra), c.byref(data))
        try:
            if status or not data.value:
                return []
            if fmt.value == 8:
                return c.string_at(data, count.value).decode('utf-8', errors='replace').rstrip('\0')
            if fmt.value == 32:
                return c.cast(data, c.POINTER(c.c_ulong))[:count.value]
            return []
        finally:
            if data.value:
                self.x.XFree(data)

    def number(self, win, name, fallback=0):
        items = self.property(win, name)
        return items[0] if items else fallback

    def pending(self):
        return bool(self.x.XPending(self.d))

    def changed_windows(self):
        event = Event()
        while self.x.XPending(self.d):
            self.x.XNextEvent(self.d, c.byref(event))

    def snapshot(self):
        current = self.number(self.root, '_NET_CURRENT_DESKTOP')
        count = self.number(self.root, '_NET_NUMBER_OF_DESKTOPS', 1)
        active = self.number(self.root, '_NET_ACTIVE_WINDOW')
        clients = self.property(self.root, '_NET_CLIENT_LIST')
        skipped = self.atom('_NET_WM_STATE_SKIP_TASKBAR')
        hidden_types = {self.atom('_NET_WM_WINDOW_TYPE_' + t) for t in ('DOCK', 'DESKTOP', 'NOTIFICATION')}
        windows = []
        for win in clients:
            if win not in self.watched:
                self.x.XSelectInput(self.d, win, 1 << 22)
            if skipped in self.property(win, '_NET_WM_STATE'):
                continue
            if hidden_types.intersection(self.property(win, '_NET_WM_WINDOW_TYPE')):
                continue
            if self.number(win, '_NET_WM_DESKTOP', current) not in (current, 0xffffffff):
                continue
            title = self.property(win, '_NET_WM_NAME') or self.property(win, 'WM_NAME')
            windows.append((win, str(title or '…')))
        self.watched = set(clients)
        return current, count, active, tuple(windows)

    def message(self, win, name, *args):
        ev = Event()
        msg = ev.client
        msg.type = 33
        msg.display = self.d
        msg.window = win
        msg.message_type = self.atom(name)
        msg.format = 32
        for i, val in enumerate(args):
            msg.data.l[i] = val
        self.x.XSendEvent(self.d, self.root, 0, (1 << 20) | (1 << 19), c.byref(ev))
        self.x.XFlush(self.d)

    def reserve_bottom(self, win, height, left, right):
        for name, values in [('_NET_WM_STRUT', [0, 0, 0, height]),
                             ('_NET_WM_STRUT_PARTIAL', [0, 0, 0, height, 0, 0, 0, 0,
                                                        0, 0, left, right])]:
            data = (c.c_ulong * len(values))(*values)
            self.x.XChangeProperty(self.d, win, self.atom(name), self.atom('CARDINAL'),
                                   32, 0, c.cast(data, c.c_void_p), len(values))
        self.x.XFlush(self.d)
