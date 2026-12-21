"""Verify BIOS/EFI catalog, published digest, live layers and original Astra files."""
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

repo = Path(__file__).resolve().parents[1]
image = Path(sys.argv[1]).resolve(strict=True)
assert image.is_file()
with image.open('rb') as stream:
    actual = hashlib.file_digest(stream, 'sha256').hexdigest()
expected = image.with_suffix('.iso.sha256').read_text().split()[0]
assert actual == expected
print("ISO SHA-256", actual)
with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    args = ['xorriso', '-osirrox', 'on', '-indev', 'stdio:' + str(image), '-report_el_torito', 'plain']
    for name in ('live/zz-astra.squashfs', 'sha256sum.txt', 'boot/grub/grub.cfg',
                 'isolinux/isolinux.cfg', 'live/astra-splash.gz'):
        args.extend(['-extract', '/' + name, root / Path(name).name])
    result = subprocess.run(args, check=True, capture_output=True, text=True)
    assert 'BIOS  y' in result.stdout and 'UEFI  y' in result.stdout
    for line in (root / 'sha256sum.txt').read_text().splitlines():
        checksum, name = line.split(None, 1)
        path = root / Path(name).name
        if name in ('./live/zz-astra.squashfs', './live/astra-splash.gz',
                    './boot/grub/grub.cfg', './isolinux/isolinux.cfg'):
            assert hashlib.sha256(path.read_bytes()).hexdigest() == checksum, name
    for name in ('grub.cfg', 'isolinux.cfg'):
        data = (root / name).read_text()
        assert 'tr_TR.UTF-8' in data and 'en_US.UTF-8' in data and 'nomodeset' in data
        entries = [line.split() for line in data.splitlines() if "boot=live" in line]
        assert len(entries) == 4 and all({"noeject", "noprompt"} <= set(e) for e in entries)
        for locale in ("locales=tr_TR.UTF-8", "locales=en_US.UTF-8"):
            assert sorted("nomodeset" in e for e in entries if locale in e) == [False, True]
        if name == "isolinux.cfg":
            assert "DEFAULT live2" in data and "nomodeset" in entries[2]
        else:
            assert "set default=0" in data and "nomodeset" not in entries[0]
    extracted = root / 'tree'
    subprocess.run(['unsquashfs', '-no-progress', '-processors', '1', '-d', extracted,
                    root / "zz-astra.squashfs"], check=True, umask=0o022)
    branding = (extracted / "etc/calamares/branding/astra/branding.desc").read_text()
    # Calamares 3.3 requires this map even with sidebar disabled.
    assert "\nstyle:\n" in branding and "SidebarBackground:" in branding
    assert "sidebar: none" in branding and "windowExpanding: fullscreen" in branding
    count = 0
    for src in (repo / 'overlay').rglob('*'):
        if '__pycache__' in src.parts or src.suffix == '.pyc':
            continue
        dest = extracted / src.relative_to(repo / 'overlay')
        if src.is_symlink():
            assert src.readlink() == dest.readlink(), src
        elif src.is_file():
            assert src.read_bytes() == dest.read_bytes(), src
            assert dest.stat().st_mode & 0o004, src
            if src.stat().st_mode & 0o100:
                assert dest.stat().st_mode & 0o001, src
            count += 1
        else:
            assert dest.is_dir() and dest.stat().st_mode & 0o001, src
    print('PASS', count, 'original files, modes, links, boot menus and El Torito records')
