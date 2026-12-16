"""Run under xvfb-run -a /usr/bin/python3 -B tests/files-smoke.py."""
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory

source = Path(__file__).resolve().parents[1] / 'overlay/usr/local/bin/astra-files'
app = runpy.run_path(str(source), run_name='astra_files')
with TemporaryDirectory() as tmp:
    base = Path(tmp)
    directory = base / 'Belgeler'
    directory.mkdir()
    csv = directory / 'satış; $(id).csv'
    csv.touch()
    (directory / '.secret').touch()
    exe = directory / 'link.desktop'
    exe.write_text('[Desktop Entry]\nExec=never-run')
    win = app['Files'](base)
    win.show_all()
    gtk = app['Gtk']
    while gtk.events_pending():
        gtk.main_iteration()
    assert win.get_size()[0] <= 680
    assert len(win.model) == 1
    win.open(directory)
    assert len(win.model) == 2
    win.query.set_text('SAT')
    win.filter()
    assert len(win.model) == 1 and win.model[0][4] == csv
    calls = []
    win.launch = lambda *args: calls.append(args)
    win.query.emit('activate')
    win.anchor = app['Gdk'].Rectangle()
    win.anchor.x = win.anchor.y = 60
    win.anchor.width = win.anchor.height = 1
    prompts = []
    win.compose.__globals__['ask'] = lambda parent, action, text: prompts.append(text)
    for item in (csv, directory):
        menu = win.menu(item)
        menu.get_children()[1].activate()
        entry = win.question.get_child().get_children()[1]
        entry.set_text('Review')
        entry.emit('activate')
        assert prompts[-1] == win.prompt(item, 'Review')
        assert str(base) not in prompts[-1] and item.name in prompts[-1]
    win.open(exe)
    assert calls == [('astra-data', csv), ('thunar', '--select', exe)], calls
    win.up.clicked()
    assert win.folder == base
    win.destroy()
    print('Native Files smoke test passed')
