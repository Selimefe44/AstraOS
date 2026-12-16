# SPDX-License-Identifier: MIT
import sys
from pathlib import Path

import gi
from common import GLib, Gio, Gtk, error, insert_ask, tr
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, Pango
try:
    gi.require_version("GtkSource", "3.0")
    from gi.repository import GtkSource
except (ImportError, ValueError):
    GtkSource = None


class Writer(Gtk.ApplicationWindow):
    def __init__(self, app, notes, path=None):
        super().__init__(application=app)
        self.notes = notes
        self.name = tr("Notes", "Notlar") if notes else tr("Editor", "Editör")
        self.path = path
        self.etag = None
        self.set_name("astra-writer")
        self.position_window()
        self.css = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(), self.css,
                                                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        settings = self.get_settings()
        changed = settings.connect("notify::gtk-theme-name", self.apply_theme)

        def cleanup(*_):
            settings.disconnect(changed)
            Gtk.StyleContext.remove_provider_for_screen(self.get_screen(), self.css)

        self.connect("destroy", cleanup)
        if GtkSource and not notes:
            self.buffer = GtkSource.Buffer()
            self.view = GtkSource.View.new_with_buffer(self.buffer)
            self.view.set_show_line_numbers(True)
            self.view.set_auto_indent(True)
            self.view.set_highlight_current_line(True)
            self.view.set_tab_width(4)
            self.view.set_insert_spaces_instead_of_tabs(True)
        else:
            self.view = Gtk.TextView()
            self.buffer = self.view.get_buffer()
        self.view.set_monospace(not notes)
        self.view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR if notes else Gtk.WrapMode.NONE)
        self.view.set_left_margin(20 if notes else 8)
        self.view.set_right_margin(16)
        self.view.set_top_margin(18 if notes else 9)
        self.view.set_bottom_margin(14)
        self.view.set_pixels_below_lines(5 if notes else 2)

        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(page)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.view)
        page.pack_start(scroll, True, True, 0)
        self.footer = Gtk.Box(spacing=3)
        self.footer.set_name("writer-footer")
        page.pack_start(self.footer, False, False, 0)
        self.position = Gtk.Label(xalign=0)
        self.position.set_ellipsize(Pango.EllipsizeMode.END)
        self.footer.pack_start(self.position, True, True, 5)
        if not notes:
            self.button("document-new-symbolic", tr("New", "Yeni"), self.new, "Ctrl+N")
            self.button("document-open-symbolic", tr("Open", "Aç"), self.open, "Ctrl+O")
        self.button("document-save-symbolic", tr("Save", "Kaydet"), self.save, "Ctrl+S")
        self.buffer.connect("notify::cursor-position", self.update_status)
        self.apply_theme()
        self.view.grab_focus()
        self.view.connect_after("populate-popup", self.popup)
        self.buffer.connect("modified-changed", lambda *_: self.title())
        self.connect("delete-event", lambda *_: not self.can_replace())
        self.connect("key-press-event", self.key)
        self.title()

    def position_window(self):
        display = self.get_display()
        monitor = display.get_primary_monitor() or display.get_monitor(0)
        area = monitor.get_workarea()
        width = min(840, max(400, int(area.width * (.39 if self.notes else .56))))
        height = min(750, max(300, int(area.height * .69)))
        # Leave the Ask sidebar visible when both windows fit.
        room = area.width - max(310, area.width // 4) - 18
        if room >= 400:
            width = min(width, room)
        width = min(width, area.width - 20)
        height = min(height, area.height - 52)
        x = min(area.width // 5, room - width) if room >= 400 else (area.width - width) // 2
        y = min(int(.18 * area.height), area.height - height - 48)
        self.set_default_size(width, height)
        self.move(area.x + max(8, x), area.y + max(4, y))

    def apply_theme(self, *_):
        dark = "dark" in self.get_settings().get_property("gtk-theme-name").lower()
        paper, ink, muted, edge, hover, accent = (
            ("#182a36", "#edf5f9", "#bad1db", "#38505d", "#314b5b", "#ffb47f") if dark else
            ("#f5f8f9", "#193649", "#476478", "#b9cdd5", "#e0edf2", "#c27039"))
        if GtkSource and not self.notes:
            schemes = GtkSource.StyleSchemeManager.get_default()
            self.buffer.set_style_scheme(schemes.get_scheme("oblivion" if dark else "classic"))
        self.css.load_from_data(f"""
            #astra-writer textview, #astra-writer textview text {{
                background-color: {paper}; color: {ink}; caret-color: {accent};
                font-size: {15 if self.notes else 13}px;
            }}
            #astra-writer textview border {{ color: {muted}; background-color: {paper}; }}
            #writer-footer {{ background-color: {paper}; border-top: 1px solid {edge};
                              padding: 3px 6px; color: {muted}; font-size: 12px; }}
            #writer-footer button {{ background: transparent; border: none; box-shadow: none;
                                     border-radius: 4px; min-height: 22px; min-width: 22px;
                                     padding: 1px 5px; color: {ink}; }}
            #writer-footer button:hover {{ background-color: {hover}; }}
        """.encode())

    def update_status(self, *_):
        it = self.buffer.get_iter_at_mark(self.buffer.get_insert())
        row, col = it.get_line() + 1, it.get_line_offset() + 1
        if self.notes:
            detail = tr("Local note", "Yerel not")
        else:
            lang = self.buffer.get_language() if GtkSource else None
            detail = lang.get_name() if lang else tr("Plain text", "Düz metin")
        self.position.set_text(tr(f"Line {row}, Col {col}", f"Satır {row}, Sütun {col}")
                               + "   ·   " + detail + "   ·   UTF-8")

    def button(self, icon, label, callback, shortcut):
        widget = Gtk.Button.new_from_icon_name(icon, Gtk.IconSize.MENU)
        widget.set_tooltip_text(f"{label}  {shortcut}")
        widget.get_accessible().set_name(label)
        widget.connect("clicked", lambda _: callback())
        self.footer.pack_start(widget, False, False, 0)

    def title(self):
        title = f"{self.path.name} – {self.name}" if self.path and not self.notes else self.name
        self.set_title(("• " if self.buffer.get_modified() else "") + title)
        self.update_status()

    def key(self, _, event):
        if event.state & Gdk.ModifierType.CONTROL_MASK:
            if event.keyval in (Gdk.KEY_s, Gdk.KEY_S):
                self.save()
                return True
            if not self.notes and event.keyval == Gdk.KEY_o:
                self.open()
                return True
            if not self.notes and event.keyval == Gdk.KEY_n:
                self.new()
                return True
        return False

    def popup(self, _, menu):
        bounds = self.buffer.get_selection_bounds()
        selection = self.buffer.get_text(*bounds, False) if bounds else ""
        actions = ["explain", "summarize", "translate", "edit"]
        if not self.notes:
            actions.extend(["review", "fix"])
        insert_ask(menu, self, selection, actions)

    def syntax(self):
        if GtkSource and not self.notes:
            manager = GtkSource.LanguageManager.get_default()
            lang = manager.guess_language(str(self.path), None) if self.path else None
            self.buffer.set_language(lang)

    def choose(self, save):
        action = Gtk.FileChooserAction.SAVE if save else Gtk.FileChooserAction.OPEN
        label = tr("Save", "Kaydet") if save else tr("Open", "Aç")
        dialog = Gtk.FileChooserDialog(title=label, transient_for=self, action=action)
        dialog.add_buttons(tr("Cancel", "Vazgeç"), Gtk.ResponseType.CANCEL,
                           label, Gtk.ResponseType.ACCEPT)
        if save:
            dialog.set_do_overwrite_confirmation(True)
        filename = dialog.get_filename() if dialog.run() == Gtk.ResponseType.ACCEPT else None
        dialog.destroy()
        return Path(filename) if filename else None

    def load(self, path):
        source = Gio.File.new_for_path(str(path))
        try:
            info = source.query_info("standard::size,standard::type",
                                     Gio.FileQueryInfoFlags.NONE, None)
            if info.get_file_type() != Gio.FileType.REGULAR or info.get_size() > 8 * 1024**2:
                raise ValueError(tr("Select a regular text file up to 8 MiB.",
                                    "En fazla 8 MiB büyüklüğünde bir metin dosyası seçin."))
            _, data, etag = source.load_contents(None)
            value = data.decode("utf-8")
            if "\x00" in value:
                raise ValueError(tr("Binary files cannot be edited.", "İkili dosyalar düzenlenemez."))
        except (GLib.Error, ValueError) as exc:
            error(self, str(exc))
            return False
        self.path, self.etag = path, etag
        self.buffer.set_text(value)
        self.buffer.place_cursor(self.buffer.get_start_iter())
        self.view.scroll_to_mark(self.buffer.get_insert(), 0, True, 0, 0)
        self.buffer.set_modified(False)
        self.syntax()
        self.title()
        return True

    def save(self):
        example = self.path and self.path.parent == Path("/usr/local/share/astra/examples")
        path = self.choose(True) if example or not self.path else self.path
        if not path:
            return False
        value = self.buffer.get_text(*self.buffer.get_bounds(), True)
        try:
            flag = Gio.FileCreateFlags.PRIVATE if self.notes else Gio.FileCreateFlags.NONE
            _, etag = Gio.File.new_for_path(str(path)).replace_contents(
                value.encode("utf-8"), self.etag if self.path == path else None, False, flag, None)
        except (GLib.Error, UnicodeError) as exc:
            error(self, str(exc))
            return False
        self.path, self.etag = path, etag
        self.buffer.set_modified(False)
        self.syntax()
        self.title()
        return True

    def can_replace(self):
        if not self.buffer.get_modified():
            return True
        dialog = Gtk.MessageDialog(transient_for=self, modal=True,
                                   message_type=Gtk.MessageType.QUESTION,
                                   text=tr("Save your changes?", "Değişiklikler kaydedilsin mi?"))
        dialog.add_buttons(tr("Discard", "Kaydetmeden geç"), Gtk.ResponseType.REJECT,
                           tr("Cancel", "Vazgeç"), Gtk.ResponseType.CANCEL,
                           tr("Save", "Kaydet"), Gtk.ResponseType.ACCEPT)
        dialog.set_default_response(Gtk.ResponseType.ACCEPT)
        response = dialog.run()
        dialog.destroy()
        return response == Gtk.ResponseType.REJECT or (
            response == Gtk.ResponseType.ACCEPT and self.save())

    def new(self):
        if self.can_replace():
            self.path = self.etag = None
            self.buffer.set_text("")
            self.buffer.set_modified(False)
            self.syntax()
            self.title()

    def open(self):
        path = self.choose(False)
        if path and self.can_replace():
            self.load(path)


def main(notes):
    path = Path(sys.argv[1]).absolute() if not notes and len(sys.argv) > 1 else None
    if notes:
        path = Path(GLib.get_user_data_dir()) / "astra" / "notes.txt"
    app = Gtk.Application(application_id="org.astraos.Notes" if notes else "org.astraos.Editor",
                          flags=Gio.ApplicationFlags.FLAGS_NONE if notes else Gio.ApplicationFlags.NON_UNIQUE)

    def activate(application):
        if application.get_windows():
            application.get_windows()[0].present()
            return
        window = Writer(application, notes)
        window.show_all()
        if notes:
            try:
                path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            except OSError as exc:
                error(window, str(exc))
                window.destroy()
                return
            if not path.exists():
                window.path = path
                return
        if path and not window.load(path) and notes:
            window.destroy()

    app.connect("activate", activate)
    return app.run([sys.argv[0]])
