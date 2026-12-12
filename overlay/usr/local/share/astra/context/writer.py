# SPDX-License-Identifier: MIT
import sys
from pathlib import Path

import gi
from common import GLib, Gio, Gtk, error, insert_ask, tr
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
        self.set_default_size(620 if notes else 840, 510)
        self.path = path
        self.etag = None
        self.header = Gtk.HeaderBar(show_close_button=True)
        self.set_titlebar(self.header)
        if not notes:
            self.button("document-new-symbolic", tr("New", "Yeni"), self.new)
            self.button("document-open-symbolic", tr("Open", "Aç"), self.open)
        self.button("document-save-symbolic", tr("Save", "Kaydet"), self.save, end=True)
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
        self.view.set_left_margin(20)
        self.view.set_right_margin(20)
        self.view.set_top_margin(14)
        self.view.set_bottom_margin(14)
        scroll = Gtk.ScrolledWindow()
        scroll.add(self.view)
        self.add(scroll)
        self.view.connect_after("populate-popup", self.popup)
        self.buffer.connect("modified-changed", lambda *_: self.title())
        self.connect("delete-event", lambda *_: not self.can_replace())
        self.connect("key-press-event", self.key)
        self.title()

    def button(self, icon, label, callback, end=False):
        widget = Gtk.Button.new_from_icon_name(icon, Gtk.IconSize.BUTTON)
        widget.set_tooltip_text(label)
        widget.get_accessible().set_name(label)
        widget.connect("clicked", lambda _: callback())
        (self.header.pack_end if end else self.header.pack_start)(widget)

    def title(self):
        filename = self.path.name if self.path and not self.notes else self.name
        title = ("• " if self.buffer.get_modified() else "") + filename
        self.header.set_title(title)
        self.header.set_subtitle("AstraOS")
        self.set_title(title)

    def key(self, _, event):
        from gi.repository import Gdk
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
        self.buffer.set_modified(False)
        self.syntax()
        self.title()
        return True

    def save(self):
        path = self.path or self.choose(True)
        if not path:
            return False
        value = self.buffer.get_text(*self.buffer.get_bounds(), True)
        try:
            flag = Gio.FileCreateFlags.PRIVATE if self.notes else Gio.FileCreateFlags.NONE
            _, etag = Gio.File.new_for_path(str(path)).replace_contents(
                value.encode("utf-8"), self.etag, False, flag, None)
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
