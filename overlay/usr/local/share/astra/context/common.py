# SPDX-License-Identifier: MIT
import json
import locale
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gio, GLib, Gtk


def language():
    config = Path(GLib.get_user_config_dir()) / "astra" / "desktop.json"
    try:
        choice = json.loads(config.read_text(encoding="utf-8")).get("language")
        if choice in ("tr", "en"):
            return choice
    except (OSError, UnicodeError, ValueError, AttributeError):
        pass
    return (locale.getlocale()[0] or "en").split("_")[0]


LANG = language()


def tr(english, turkish):
    return turkish if LANG == "tr" else english


def error(parent, message):
    dialog = Gtk.MessageDialog(
        transient_for=parent, modal=True, message_type=Gtk.MessageType.ERROR,
        buttons=Gtk.ButtonsType.CLOSE, text=message,
    )
    dialog.run()
    dialog.destroy()


def ask(parent, action, text):
    if not text:
        return
    data = text.encode("utf-8")
    if len(data) > 65536:
        error(parent, tr("Select up to 64 KiB of text.", "En fazla 64 KiB metin seçin."))
        return
    try:
        proc = Gio.Subprocess.new(["astra-ask", "--stdin", "--action", action],
                                  Gio.SubprocessFlags.STDIN_PIPE)
    except GLib.Error as exc:
        error(parent, str(exc))
        return

    def finished(process, result):
        try:
            process.communicate_finish(result)
            if not process.get_successful():
                error(parent, tr("Could not open Ask ChatGPT.", "Ask ChatGPT açılamadı."))
        except GLib.Error as exc:
            error(parent, str(exc))
    proc.communicate_async(GLib.Bytes.new(data), None, finished)


ACTIONS = {
    "explain": tr("Explain", "Açıkla"),
    "summarize": tr("Summarize", "Özetle"),
    "translate": tr("Translate", "Çevir"),
    "edit": tr("Edit", "Düzenle"),
    "review": tr("Review code", "Kodu incele"),
    "fix": tr("Fix code", "Kodu düzelt"),
}


def insert_ask(menu, parent, selection, actions):
    item = Gtk.ImageMenuItem.new_with_label("Ask ChatGPT")
    item.set_always_show_image(True)
    item.set_image(Gtk.Image.new_from_icon_name("astra-ask", Gtk.IconSize.MENU))
    choices = Gtk.Menu()
    for action in actions:
        choice = Gtk.MenuItem.new_with_label(ACTIONS[action])
        choice.connect("activate", lambda _, a=action: ask(parent, a, selection))
        choices.append(choice)
    item.set_submenu(choices)
    item.set_sensitive(bool(selection))
    menu.prepend(Gtk.SeparatorMenuItem())
    menu.prepend(item)
    menu.show_all()
