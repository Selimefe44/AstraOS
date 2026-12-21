"""No virtual devices required. Never change a real display."""
from pathlib import Path
import os
import runpy
import unittest
from unittest.mock import patch, call, Mock

path = Path(__file__).resolve().parents[1] / "overlay/usr/local/lib/astra/guest-display"
helper = runpy.run_path(str(path))
pick = helper["compact_mode"]
main = helper["main"]
sample = """Screen 0: minimum 320 x 200, current 800 x 600, maximum 8192 x 8192
Virtual-1 connected primary 800x600+0+0 (normal left inverted right x axis y axis)
   800x600  60.00*
   1280x800  60.00
   1024x768  60.00
Virtual-2 disconnected
   1280x720  60.00
"""


class DisplayTest(unittest.TestCase):
    def test_advertised_modes(self):
        self.assertEqual(pick(sample), ("Virtual-1", "1280x800"))
        self.assertEqual(pick(sample.replace("1280x800", "1280x720")), ("Virtual-1", "1024x768"))
        for q in ("", sample.replace(" disconnected", " connected"),
                  sample.replace("800x600+", "1024x768+"), sample.replace("Virtual-1", "-x"),
                  sample.replace("1280x800", "640x480").replace("1024x768", "640x480")):
            self.assertIsNone(pick(q))

    def scenario(self, *, guest=True, client=False, managed=False, display=":0", live=True, profile=False):
        def reply(*args):
            return "--clipboard --draganddrop --vmsvga-x11" if "--help" in args else sample
        command = Mock(side_effect=reply)
        with patch.dict(os.environ, XDG_SESSION_DESKTOP="astra", DISPLAY=display), \
             patch.dict(main.__globals__, command=command, virtualbox=lambda: guest,
                        managed=lambda: managed), patch.object(Path, "is_file", return_value=client), \
             patch.object(Path, "exists", return_value=profile), \
             patch.object(Path, "read_text", return_value="boot=live" if live else "ro"):
            main()
        return command.call_args_list

    def test_exclusions(self):
        for options in (dict(guest=False), dict(display="localhost:10.0"), dict(live=False),
                        dict(profile=True), dict(client=True, managed=True)):
            self.assertEqual(self.scenario(**options), [])

    def test_live_fallback(self):
        self.assertEqual(self.scenario(), [
            call("/usr/bin/xrandr", "--query"),
            call("/usr/bin/xrandr", "--output", "Virtual-1", "--mode", "1280x800")])

    def test_client_display_only(self):
        self.assertEqual(self.scenario(client=True, live=False), [
            call("/usr/bin/VBoxClient", "--help"), call("/usr/bin/VBoxClient", "--vmsvga-x11")])


if __name__ == "__main__":
    unittest.main()
