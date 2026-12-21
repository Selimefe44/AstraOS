"""Check the installed GRUB settings with fixture sysfs trees only."""
from pathlib import Path
import subprocess
import tempfile
import unittest


class GrubProfile(unittest.TestCase):
    def config(self, vendor="QEMU", device="0x0405", program="grub-mkconfig"):
        source = Path(__file__).resolve().parents[1] / "overlay/etc/default/grub.d/55-astra.cfg"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dmi = root / "sys/class/dmi/id"
            dmi.mkdir(parents=True)
            (dmi / "sys_vendor").write_text(vendor + "\n")
            pci = root / "sys/bus/pci/devices/0000:00:02.0"
            pci.mkdir(parents=True)
            (pci / "vendor").write_text("0x15ad\n")
            (pci / "device").write_text(device + "\n")
            script = source.read_text().replace("/sys/", "./sys/")
            proc = subprocess.run(["/bin/sh", "-ec", script +
                                   '\nprintf "%s|%s" "$GRUB_DISTRIBUTOR" "$GRUB_CMDLINE_LINUX_DEFAULT"',
                                   "/usr/sbin/" + program], cwd=tmp, check=True, text=True,
                                  env={"GRUB_DISTRIBUTOR": "Debian", "GRUB_CMDLINE_LINUX_DEFAULT": "quiet splash"},
                                  capture_output=True)
            return proc.stdout

    def test_qemu_legacy_svga(self):
        self.assertEqual(self.config(), "AstraOS|quiet splash nomodeset astra.software=1")

    def test_other_adapters(self):
        self.assertEqual(self.config(device="0x1234"), "AstraOS|quiet splash")

    def test_other_vendors(self):
        for vendor in ("innotek GmbH", "Oracle Corporation", "VMware, Inc.", "LENOVO"):
            with self.subTest(vendor=vendor):
                self.assertEqual(self.config(vendor=vendor), "AstraOS|quiet splash")

    def test_efi_vendor_unchanged(self):
        self.assertEqual(self.config(vendor="Oracle Corporation", program="grub-install"),
                         "Debian|quiet splash")


if __name__ == "__main__":
    unittest.main()
