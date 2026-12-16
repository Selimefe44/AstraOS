#!/usr/bin/python3
"""Run under Xvfb with GTK3 and python3-gi-cairo."""
import csv
from pathlib import Path
import runpy
import tempfile

mod = runpy.run_path(str(Path(__file__).resolve().parents[1] / "overlay/usr/local/bin/astra-data"), run_name="data_check")
Gtk, Viewer, SAMPLE = (mod[key] for key in ("Gtk", "Viewer", "SAMPLE"))
read_csv, totals, number = (mod[key] for key in ("read_csv", "totals", "number"))


def flush():
    while Gtk.events_pending():
        Gtk.main_iteration()


assert mod["compact"](49310) in ("49.310", "49,310")
assert number("12.345,50") == number("12,345.50") == 12345.5
assert mod["numeric_columns"]([["Inf", "nan", "0,50", "1e500"]]) == [2]
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "test.csv"
    for data in [b"", b"a,b\nx\n", b"x\x00", b"n\n" * 5002, b"x" * (mod["LIMIT"] + 1)]:
        path.write_bytes(data)
        try:
            read_csv(path)
        except (ValueError, csv.Error):
            pass
        else:
            raise AssertionError("Invalid file accepted")
    path.write_text('Kişi;Adet\n"Mert; Ali";1,25\nİpek;-3\n"Mert; Ali";2,25', encoding="utf-8-sig")
    assert totals(read_csv(path)[1], 0, 1) == [("Mert; Ali", 3.5), ("İpek", -3)]
    view = Viewer(SAMPLE)
    flush()
    assert view.stack.get_visible_child_name() == '1'
    assert view.points[0] == ('Yalova', 3980)
    view.category.set_active(1)
    view.metric.set_active(1)
    view.modes[1].set_active(True)
    flush()
    assert len(view.points) == 2
    view.load(path)
    assert view.stack.get_visible_child_name() == '0'
    view.tabs[1].set_active(True)
    flush()
    assert view.points[1] == ("İpek", -3)
    path.write_text("text,value\n=1+2,abc")
    view.load(path)
    assert not view.tabs[1].get_sensitive()
    assert view.table.get_model()[0][0] == '=1+2'
    view.destroy()
print("PASS csv loading, grouping, table, chart and text-only mode")
