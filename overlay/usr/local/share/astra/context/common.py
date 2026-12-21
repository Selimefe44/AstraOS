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
    menu.get_style_context().add_class("astra-menu")
    item.get_style_context().add_class("ask-action")
    item.set_always_show_image(True)
    item.set_image(Gtk.Image.new_from_icon_name("astra-ask", Gtk.IconSize.MENU))
    choices = Gtk.Menu()
    choices.get_style_context().add_class("astra-menu")
    for action in actions:
        choice = Gtk.MenuItem.new_with_label(ACTIONS[action])
        choice.connect("activate", lambda _, a=action: ask(parent, a, selection))
        choices.append(choice)
    item.set_submenu(choices)
    item.set_sensitive(bool(selection))
    menu.prepend(Gtk.SeparatorMenuItem())
    menu.prepend(item)
    menu.show_all()


# Palette tokens are scoped to Astra windows, including context menu popups.
LIGHT = dict(SURFACE='#f7f9fe', SIDEBAR='#e8efff', PAPER='#ffffff', INK='#172039',
             MUTED='#566079', ACCENT='#1263dc', EDGE='#dee4f0',
             HOVER='#e9effb', SELECTED='#d7e7ff', CONTROL='#eef2fa')
DARK = dict(SURFACE='#1c202b', SIDEBAR='#202b42', PAPER='#242a37', INK='#f7f9fe',
            MUTED='#b6c0d7', ACCENT='#80b6ff', EDGE='#394254',
            HOVER='#353f54', SELECTED='#2b4770', CONTROL='#303746')
BASE_STYLE = """
.astra-app { background: PAPER; color: INK; font: 13px Sans; }
.astra-app button, .astra-app entry {
    background: CONTROL; color: INK; box-shadow: none; text-shadow: none;
    padding: 4px 9px; border-radius: 9px; min-height: 24px; border: none;
}
.astra-app entry { padding: 4px 12px; border-radius: 16px; }
.astra-app entry:focus { box-shadow: inset 0 0 0 2px ACCENT; }
.astra-app button:hover { background: HOVER; }
.astra-app button:disabled { color: MUTED; opacity: .65; }
.astra-app button:active { background: SELECTED; }
.astra-app treeview { color: INK; background: PAPER; -GtkTreeView-vertical-separator: 9; }
.astra-app treeview header button {
    color: MUTED; font-size: 12px; font-weight: bold; border-radius: 0;
    background: SURFACE; box-shadow: none; border-bottom: 1px solid EDGE;
}
.astra-app treeview:selected { color: INK; background: SELECTED; }
.astra-app treeview:hover:not(:selected) { background: HOVER; }
.astra-menu { padding: 5px; border-radius: 10px; }
.astra-menu menuitem { border-radius: 6px; padding: 6px 10px; }
.astra-menu menuitem.ask-action:not(:disabled) { font-weight: bold; background: SELECTED; color: ACCENT; }
.astra-menu menuitem.ask-action:hover { background: #1263dc; color: white; }
"""


def style_window(window, name, extra_css='', on_theme=None):
    """Follow GTK theme changes without keeping closed windows alive."""
    icon = Path(__file__).resolve().parents[1] / 'ui' / (name + '.png')
    if icon.is_file():
        window.set_icon_from_file(str(icon))
    window.get_style_context().add_class('astra-app')
    window.get_style_context().add_class(name)
    provider = Gtk.CssProvider()
    screen = window.get_screen()
    settings = window.get_settings()

    def update(*_):
        dark = ('dark' in settings.get_property('gtk-theme-name').lower()
                or settings.get_property('gtk-application-prefer-dark-theme'))
        css = BASE_STYLE.replace('.astra-app', '.astra-app.' + name) + extra_css.replace('.' + name + ' ', '.astra-app.' + name + ' ')
        for key, value in (DARK if dark else LIGHT).items():
            css = css.replace(key, value)
        provider.load_from_data(css.encode())
        if on_theme:
            on_theme(dark)

    Gtk.StyleContext.add_provider_for_screen(screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
    hooks = [settings.connect('notify::' + prop, update) for prop in
             ('gtk-theme-name', 'gtk-application-prefer-dark-theme')]

    def cleanup(*_):
        for hook in hooks:
            settings.disconnect(hook)
        Gtk.StyleContext.remove_provider_for_screen(screen, provider)

    window.connect('destroy', cleanup)
    update()
