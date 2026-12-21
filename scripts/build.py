#!/usr/bin/env python3
"""Build the AstraOS amd64 live/install ISO as an unprivileged user."""
import argparse
import gzip
import hashlib
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

PROJECT = Path(__file__).resolve().parents[1]
BASE_HASH = "99e40aa5a1602454f28042a1199852e90c283182f29ba3736cb4f3f0fe174dae"
VTE_HASH = "0bb93c1e3b864e72a7f8216d66d1127ef44d3e4287502ddc467ebf91ed395bc8"
EPOCH = 1795219200
# An earlier verified AstraOS build can supply the same Debian filesystem
# when the upstream image is not cached. Its separate shell layer is replaced.
PREVIOUS_HASH = "b70b54d88c8435aaa798093f5ffe1cf0190644bed40d75ce950f097c7373305e"
V01_HASH = "a80a198ef7fbd4e3cbe55276b9c2b239cc0c8abe21760fc3f1a1a1e8937f321e"
OFFSETS = {V01_HASH: 7992 * 2048, BASE_HASH: 65884 * 2048, PREVIOUS_HASH: 7992 * 2048}


def digest(path, name="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, name).hexdigest()


def cpio(files):
    archive = bytearray()
    entries = {}
    for name, data in files.items():
        for parent in reversed(Path(name).parents):
            if str(parent) != ".":
                entries[str(parent)] = (0o40755, b"")
        entries[name] = (0o100644, data)
    entries["TRAILER!!!"] = (0, b"")
    for inode, (name, (mode, data)) in enumerate(entries.items(), 1):
        encoded = name.encode() + b"\0"
        fields = (inode, mode, 0, 0, 1, EPOCH, len(data), 0, 0, 0, 0, len(encoded), 0)
        archive.extend(b"070701" + "".join(f"{n:08x}" for n in fields).encode() + encoded)
        archive.extend(bytes(-len(archive) % 4))
        archive.extend(data)
        archive.extend(bytes(-len(archive) % 4))
    return gzip.compress(bytes(archive), mtime=0)


def boot_entries():
    entries = [
        ("AstraOS Live - English", "locales=en_US.UTF-8 keyboard-layouts=us"),
        ("AstraOS Live - Turkce", "locales=tr_TR.UTF-8 keyboard-layouts=tr"),
        ("AstraOS Live - English (safe graphics)", "locales=en_US.UTF-8 keyboard-layouts=us nomodeset astra.software=1"),
        ("AstraOS Live - Turkce (uyumlu grafik)", "locales=tr_TR.UTF-8 keyboard-layouts=tr nomodeset astra.software=1"),
    ]
    grub = "set default=0\nset timeout=7\n"
    bios = "UI vesamenu.c32\nPROMPT 0\nTIMEOUT 70\nMENU TITLE AstraOS\nDEFAULT live2\n"
    for index, (label, options) in enumerate(entries):
        args = "boot=live components noprompt noeject hostname=astra quiet splash " + options
        grub += (f"menuentry '{label}' {{\n linux /live/vmlinuz {args} findiso=${{iso_path}}\n"
                 " initrd /live/initrd.img /live/astra-splash.gz\n}\n")
        bios += (f"LABEL live{index}\n MENU LABEL {label}\n LINUX /live/vmlinuz\n"
                 f" INITRD /live/initrd.img,/live/astra-splash.gz\n APPEND {args}\n")
    return {"boot/grub/grub.cfg": grub, "boot/grub/loopback.cfg": grub, "isolinux/isolinux.cfg": bios}


def build(base, output, stage):
    base_hash = digest(base)
    if base_hash not in OFFSETS:
        raise ValueError("The input is not the verified Debian 13.8.0 amd64 XFCE image")
    overlay = stage / "overlay"
    shutil.copytree(PROJECT / "overlay", overlay, symlinks=True,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    assert digest(next(overlay.glob("usr/local/share/astra/packages/gir1.2-vte*.deb"))) == VTE_HASH
    if digest(overlay / "usr/local/bin/VBoxClient") != "a966b08947f7a0ae7198facfa82ae81a90d24fae8754a37ef7eb7e3e8adcef7e":
        raise ValueError("Incorrect Debian VirtualBox display client")
    pw = overlay / "usr/local/share/astra/pipewire"
    if digest(pw / "SHA256SUMS") != "7d48b1419a7d770abdc0914a0716b76dee4a548071521dc0493dad53470db74f":
        raise ValueError("Unexpected PipeWire package manifest")
    packages = {name: checksum for checksum, name in
                (line.split() for line in (pw / "SHA256SUMS").read_text().splitlines())}
    if packages != {file.name: digest(file) for file in pw.glob("*.deb")}:
        raise ValueError("PipeWire packages do not match the manifest")
    if not (overlay / "etc/calamares/modules/unpackfs.conf").is_file():
        raise ValueError("Missing installer layer configuration")
    for path in [overlay, *sorted(overlay.rglob("*"))]:
        if not path.is_symlink():
            path.chmod(0o755 if path.is_dir() or path.stat().st_mode & 0o111 else 0o644)
    maps = {}
    def mapped(name, content):
        path = stage / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        maps[name] = path
    for name, content in boot_entries().items():
        mapped(name, content.encode())
    mapped(".disk/info", b"AstraOS 0.4.1 amd64 Live and Installer\n")
    theme = "usr/share/plymouth/themes/astra"
    files = {str(p.relative_to(overlay)): p.read_bytes() for p in (overlay / theme).iterdir() if p.is_file()}
    files["etc/plymouth/plymouthd.conf"] = (overlay / "etc/plymouth/plymouthd.conf").read_bytes()
    plugin = "usr/lib/x86_64-linux-gnu/plymouth/script.so"
    files[plugin] = subprocess.check_output(["unsquashfs", "-offset", str(OFFSETS[base_hash]), "-cat", base, plugin])
    mapped("live/astra-splash.gz", cpio(files))
    layer = stage / "live/zz-astra.squashfs"
    subprocess.run(["mksquashfs", overlay, layer, "-noappend", "-all-root", "-no-xattrs",
                    "-all-time", str(EPOCH), "-mkfs-time", str(EPOCH), "-processors", "1",
                    "-comp", "xz", "-no-progress"], check=True)
    maps["live/zz-astra.squashfs"] = layer
    # The graphical installer uses the offline APT pool. Only the separate
    # Debian text installer and its micro-packages are omitted.
    removed = ("./install/", "./pool-udeb/")
    for algorithm in ("md5", "sha256"):
        name = algorithm + "sum.txt"
        original = stage / ("upstream-" + name)
        subprocess.run(["xorriso", "-osirrox", "on", "-indev", "stdio:" + str(base), "-extract", "/" + name, original], check=True)
        records = {}
        for line in original.read_text().splitlines():
            value, path = line.split(None, 1)
            if not path.startswith(removed):
                records[path] = value
        for target, local in maps.items():
            if target not in ("md5sum.txt", "sha256sum.txt"):
                records["./" + target] = digest(local, algorithm)
        mapped(name, "".join(f"{records[p]}  {p}\n" for p in sorted(records)).encode())
    args = ["xorriso", "-indev", "stdio:" + str(base), "-outdev", "stdio:" + str(output), "-boot_image", "any", "replay",
            "-volid", "AstraOS_0_4_1", "-publisher", "AstraOS", "-application_id", "AstraOS Live",
            "-volume_date", "uuid", "2026112100000000"]
    if base_hash == BASE_HASH:
        args += ["-rm_r", "/install", "/pool-udeb", "--"]
    for target, local in maps.items():
        os.utime(local, (EPOCH, EPOCH))
        args += ["-map", local, "/" + target, "-chmod", "0444", "/" + target, "--",
                 "-chown", "0", "/" + target, "--", "-chgrp", "0", "/" + target, "--"]
    subprocess.run(args + ["-commit", "-end"], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    base = args.base.resolve(strict=True)
    output = args.output.absolute()
    if output.exists() or output.is_symlink() or not base.is_file():
        parser.error("Supply a regular base ISO and a new output filename")
    if shutil.disk_usage(output.parent).free < base.stat().st_size + 192 * 1024**2:
        parser.error("Need at least the input size plus 192 MiB free for staging")
    with tempfile.TemporaryDirectory(prefix=".astra-build-", dir=output.parent) as temp:
        stage = Path(temp)
        result = stage / "image.iso"
        build(base, result, stage)
        checksum = digest(result)
        os.link(result, output)
        output.with_suffix(output.suffix + ".sha256").write_text(f"{checksum}  {output.name}\n")
        print(checksum, output)

if __name__ == "__main__":
    main()
