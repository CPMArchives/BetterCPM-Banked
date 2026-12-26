"""Exercise the packaged launcher with disposable disks and a stand-in simulator."""
from pathlib import Path
import subprocess
import tempfile
import unittest


START = Path(__file__).resolve().parents[1] / 'packaging/banked-1.3/Start.command'


class Launcher(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'kit with spaces'
        sim = self.root / 'runtime/cpmsim/cpmsim'
        sim.parent.mkdir(parents=True)
        sim.write_text('#!/bin/sh\npwd\necho "write=$CPMSIM_WRITABLE"\n')
        sim.chmod(0o755)
        (self.root / 'Start.command').write_bytes(START.read_bytes())
        for profile in ('62', '63', 'mms'):
            disk = self.root / 'factory' / profile / 'drivea.dsk'
            disk.parent.mkdir(parents=True)
            disk.write_bytes(b'factory!')

    def launch(self, expected, *args):
        result = subprocess.run(['sh', str(self.root / 'Start.command'), *args],
                                capture_output=True, text=True)
        if expected is None:
            self.assertNotEqual(result.returncode, 0)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(self.root.resolve() / 'state' / expected) + '\n', result.stdout)
        return result.stdout

    def disk(self, profile):
        return self.root / 'state' / profile / 'disks/drivea.dsk'

    def seed(self, profile):
        disk = self.disk(profile)
        disk.parent.mkdir(parents=True)
        disk.write_bytes(b'personal')

    def test_new_install_and_session_overrides(self):
        self.launch('mms')
        self.disk('mms').write_bytes(b'personal')
        for profile in ('63', '62', 'mms'):
            self.launch(profile, profile)
            self.launch('mms')
        self.assertEqual(self.disk('mms').read_bytes(), b'personal')

    def test_explicit_first_launch_does_not_redefine_default(self):
        self.launch('63', '63')
        self.launch('mms')

    def test_existing_ordinary_disk(self):
        self.seed('63')
        self.launch('63')
        self.assertFalse(self.disk('mms').exists())
        self.assertEqual(self.disk('63').read_bytes(), b'personal')

    def test_existing_mms_and_fallback(self):
        self.seed('mms')
        self.seed('62')
        self.launch('mms')
        self.launch('62', '62')
        for profile in ('62', 'mms'):
            self.assertEqual(self.disk(profile).read_bytes(), b'personal')

    def test_both_existing_disks_and_image_routing(self):
        for profile in ('mms', '63'):
            self.seed(profile)
        self.launch('mms', 'mms', '--create', 'WORK')
        self.launch('63', '--create', 'WORK')
        for profile in ('63', 'mms'):
            image = self.disk(profile).parent / 'images/WORK.DSK'
            image.write_text(profile)
        self.assertIn('write=WORK.DSK', self.launch('63', '--write', 'WORK.DSK'))
        self.assertIn('already exists', self.launch(None, '--create', 'WORK'))
        for profile in ('63', 'mms'):
            self.assertEqual(self.disk(profile).read_bytes(), b'personal')
            self.assertEqual((self.disk(profile).parent / 'images/WORK.DSK').read_text(), profile)

    def test_bad_disk_cannot_trigger_a_silent_switch(self):
        self.seed('63')
        self.disk('63').write_bytes(b'short')
        self.assertIn('Check the working disk', self.launch(None))
        self.assertEqual(self.disk('63').read_bytes(), b'short')
        self.assertFalse(self.disk('mms').exists())


if __name__ == '__main__':
    unittest.main()
