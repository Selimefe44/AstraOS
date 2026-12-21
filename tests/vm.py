#!/usr/bin/env python3
"""Start isolated, software-rendered AstraOS test guests and collect QMP evidence.

python3 tests/vm.py start runs/bios --iso AstraOS.iso --profile 2x4 --firmware bios
python3 tests/vm.py capture runs/bios desktop.png
python3 tests/vm.py key runs/bios meta_l-g
python3 tests/vm.py click runs/bios 680 420 --button right
python3 tests/vm.py powerdown runs/bios
python3 tests/vm.py start runs/bios --installed
"""
import argparse
import contextlib
import fcntl
import json
import os
from pathlib import Path
import shutil
import socket
import stat
import subprocess
import sys
import time

PROFILES = {"2x2-svga": (2, 2048), "2x4": (2, 4096), "4x8": (4, 8192)}
PREFIX = os.environ.get("ASTRA_QEMU_PREFIX")
ROOT = Path(PREFIX).resolve() if PREFIX else Path("/")


def binary(name):
    return str(ROOT / "usr/bin" / name) if PREFIX else name


def tool_env():
    env = os.environ.copy()
    if PREFIX:
        env["LD_LIBRARY_PATH"] = str(ROOT / "usr/lib/x86_64-linux-gnu")
        env["QEMU_MODULE_DIR"] = str(ROOT / "usr/lib/x86_64-linux-gnu/qemu")
    return env


def plain_file(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    return path


class Monitor:
    def __init__(self, run):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(10)
        self.sock.connect(str(run / "qmp.sock"))
        self.stream = self.sock.makefile("rwb")
        if "QMP" not in self.read():
            raise ValueError("Missing QMP greeting")
        self.execute("qmp_capabilities")

    def close(self):
        self.stream.close()
        self.sock.close()

    def read(self):
        line = self.stream.readline()
        if not line:
            raise OSError("QMP connection closed")
        return json.loads(line)

    def execute(self, command, **args):
        self.stream.write(json.dumps({"execute": command, "arguments": args}).encode() + b"\n")
        self.stream.flush()
        while True:
            response = self.read()
            if "error" in response:
                raise RuntimeError(response["error"])
            if "return" in response:
                return response["return"]


def regular_disk(run, fmt="qcow2"):
    disk = plain_file(run / ("test." + fmt))
    info = json.loads(subprocess.check_output(
        [binary("qemu-img"), "info", "-f", fmt, "--output=json", str(disk)], env=tool_env()))
    if info.get("backing-filename") or info.get("format-specific", {}).get("data", {}).get("data-file"):
        raise ValueError("Refusing a disk referencing another file")
    return disk


def start(args, run):
    init = not run.exists()
    if init:
        if args.installed or not args.iso:
            raise ValueError("A new run requires --iso")
        plain_file(args.iso)
        run.mkdir(mode=0o700, parents=True)
    elif run.stat().st_uid != os.getuid() or stat.S_IMODE(run.stat().st_mode) & 0o077:
        raise ValueError("The run directory must be private and owned by the caller")
    with (run / ".start.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if init:
            config = {"profile": args.profile or "2x4", "firmware": args.firmware or "bios"}
            fmt, capacity = ("vdi", "20G") if config["profile"] == "2x2-svga" else ("qcow2", "24G")
            subprocess.run([binary("qemu-img"), "create", "-f", fmt, str(run / ("test." + fmt)), capacity],
                           env=tool_env(), check=True)
            if config["firmware"] == "uefi":
                shutil.copyfile(plain_file(ROOT / "usr/share/OVMF/OVMF_VARS_4M.fd"), run / "nvram.fd")
            (run / "machine.json").write_text(json.dumps(config))
        else:
            config = json.loads(plain_file(run / "machine.json").read_text())
            if (args.profile and config["profile"] != args.profile) or (args.firmware and config["firmware"] != args.firmware):
                raise ValueError("Use a separate run directory for a different machine")
        if (run / "qmp.sock").exists():
            try:
                with contextlib.closing(Monitor(run)):
                    raise ValueError("Machine is already running")
            except ConnectionRefusedError:
                (run / "qmp.sock").unlink()
        svga = config["profile"] == "2x2-svga"
        disk = regular_disk(run, "vdi" if svga else "qcow2")
        cpus, memory = PROFILES[config["profile"]]
        # Relative paths below are resolved only against the private run directory.
        command = [binary("qemu-system-x86_64"), "-nodefaults", "-no-user-config",
                   "-machine", ("pc" if svga else "q35") + ",accel=tcg", "-cpu", "max",
                   "-smp", f"cores={cpus},sockets=1,threads=1", "-m", str(memory),
                   "-display", "none", "-serial", "file:serial.log", "-netdev", "user,id=net0",
                   "-qmp", "unix:qmp.sock,server=on,wait=off"]
        if svga:
            # QEMU SVGA II is a separate implementation from VirtualBox VMSVGA.
            command += ["-device", "vmware-svga,vgamem_mb=16", "-device", "pci-ohci,id=usb1",
                        "-device", "usb-ehci,id=usb2", "-device", "usb-tablet,bus=usb1.0",
                        "-device", "e1000,netdev=net0,romfile=", "-audiodev", "none,id=aud",
                        "-device", "AC97,audiodev=aud", "-device", "ahci,id=sata",
                        "-drive", f"file={disk.name},format=vdi,if=none,id=hd",
                        "-device", "ide-hd,drive=hd,bus=sata.0"]
        else:
            command += ["-vga", "std", "-device", "qemu-xhci", "-device", "usb-tablet",
                        "-device", "e1000e,netdev=net0,romfile=", "-audio", "driver=none,model=hda",
                        "-drive", f"file={disk.name},format=qcow2,if=virtio"]
        if PREFIX:
            command += ["-L", str(ROOT / "usr/share/qemu")]
        if config["firmware"] == "uefi":
            code = plain_file(ROOT / "usr/share/OVMF/OVMF_CODE_4M.fd")
            plain_file(run / "nvram.fd")
            command += ["-drive", f"if=pflash,format=raw,readonly=on,file={code}",
                        "-drive", "if=pflash,format=raw,file=nvram.fd"]
        if not args.installed:
            if not args.iso:
                raise ValueError("Pass --iso for a live boot or --installed for disk only")
            iso = plain_file(args.iso).resolve()
            command += ["-drive", "media=cdrom,if=ide,readonly=on,format=raw,file=" + str(iso).replace(",", ",,"),
                        "-boot", "order=d"]
        else:
            command += ["-boot", "order=c"]
        with (run / "vm.log").open("ab") as log:
            proc = subprocess.Popen(command, cwd=run, stdin=subprocess.DEVNULL, stdout=log,
                                    stderr=subprocess.STDOUT, start_new_session=True, env=tool_env())
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError(f"QEMU exited; inspect {run / 'vm.log'}")
            if (run / "qmp.sock").exists():
                with contextlib.closing(Monitor(run)) as qmp:
                    print(json.dumps({"pid": proc.pid, "cpus": len(qmp.execute("query-cpus-fast")),
                                      "memory": qmp.execute("query-memory-size-summary"),
                                      "state": qmp.execute("query-status")}))
                    return
            time.sleep(0.1)
        raise RuntimeError(f"QEMU monitor timeout; inspect {run / 'vm.log'}")


def capture(monitor, run, name):
    if Path(name).name != name or not name.endswith(".png"):
        raise ValueError("Use a simple .png filename inside the run directory")
    path = run / name
    if path.exists() or path.is_symlink():
        raise ValueError("Choose a new screenshot filename")
    monitor.execute("screendump", filename=str(path), format="png")
    data = path.read_bytes()[:24]
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError("Unexpected screenshot format")
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


def click(monitor, args, run):
    # Dimensions come directly from the guest framebuffer, independent of host display.
    name = f".geometry-{time.monotonic_ns()}.png"
    width, height = capture(monitor, run, name)
    (run / name).unlink()
    if not (0 <= args.x < width and 0 <= args.y < height):
        raise ValueError(f"Point outside {width} x {height} framebuffer")
    pos = [{"type": "abs", "data": {"axis": axis, "value": int(n * 32767 / max(size-1, 1))}}
           for axis, n, size in [("x", args.x, width), ("y", args.y, height)]]
    monitor.execute("input-send-event", events=pos)
    for down in (True, False):
        monitor.execute("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": args.button}}])


def type_text(monitor, value):
    punctuation = {
        " ": "spc", "\n": "ret", ".": "dot", "/": "slash", "-": "minus",
        "=": "equal", ",": "comma", ";": "semicolon", "'": "apostrophe",
        "[": "bracket_left", "]": "bracket_right", "\\": "backslash", "`": "grave_accent",
        "_": "shift-minus", "+": "shift-equal", ":": "shift-semicolon", '"': "shift-apostrophe",
        ">": "shift-dot", "<": "shift-comma", "|": "shift-backslash", "?": "shift-slash",
        "{": "shift-bracket_left", "}": "shift-bracket_right", "~": "shift-grave_accent",
    }
    punctuation.update({char: "shift-" + digit for char, digit in zip("!@#$%^&*()", "1234567890")})
    chords = []
    for char in value:
        if char in punctuation:
            chord = punctuation[char]
        elif char.isascii() and char.isalnum():
            chord = ("shift-" if char.isupper() else "") + char.lower()
        else:
            raise ValueError(f"Unsupported character {char!r}")
        chords.append(chord)
    for chord in chords:
        keys = [{"type": "qcode", "data": key} for key in chord.split("-")]
        monitor.execute("send-key", keys=keys, **{"hold-time": 10})
        time.sleep(0.035)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subs = parser.add_subparsers(dest="action", required=True)
    cmds = {cmd: subs.add_parser(cmd) for cmd in ["start", "capture", "click", "key", "type", "status", "powerdown", "stop"]}
    for cmd in cmds.values():
        cmd.add_argument("run", type=Path)
    cmds["start"].add_argument("--profile", choices=PROFILES)
    cmds["start"].add_argument("--firmware", choices=["bios", "uefi"])
    boot = cmds["start"].add_mutually_exclusive_group(required=True)
    boot.add_argument("--iso", type=Path)
    boot.add_argument("--installed", action="store_true")
    cmds["capture"].add_argument("filename")
    cmds["click"].add_argument("x", type=int)
    cmds["click"].add_argument("y", type=int)
    cmds["click"].add_argument("--button", choices=["left", "right", "middle"], default="left")
    cmds["key"].add_argument("keys", help="QEMU qcode chord, e.g. meta_l-g or ctrl-alt-t")
    cmds["type"].add_argument("text", help="Literal text for the disposable guest keyboard (US layout)")
    args = parser.parse_args()
    run = args.run.resolve()
    if args.action == "start":
        return start(args, run)
    with contextlib.closing(Monitor(run)) as monitor:
        if args.action == "capture":
            print(capture(monitor, run, args.filename), run / args.filename)
        elif args.action == "click":
            click(monitor, args, run)
        elif args.action == "key":
            monitor.execute("send-key", keys=[{"type": "qcode", "data": k} for k in args.keys.split("-")])
        elif args.action == "type":
            type_text(monitor, args.text)
        elif args.action == "status":
            print(json.dumps(monitor.execute("query-status")))
        elif args.action == "powerdown":
            monitor.execute("system_powerdown")
        elif args.action == "stop":
            monitor.execute("quit")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
