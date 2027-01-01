"""Prevent a good VER response from masking stale or absent cold-boot messages."""
import re
import unittest

import target

from banked_version import PRODUCT, VERSION, startup_banner
from identity import startup


class StartupTests(unittest.TestCase):
    def setUp(self):
        self.boot = (PRODUCT+' cpmsim     \r\nA0 [ROOT]> A0:INFO\r\nBanked '+VERSION+
                     '   A0: system   TYPE A0:BANKED.TXT for disk layout\r\nA0> VER\r\n'+PRODUCT+'\r\n').encode()

    def test_terminal_version_pattern(self):
        self.assertTrue(re.fullmatch(target.version_pattern,target.version))
        self.assertIsNone(re.fullmatch(target.version_pattern,target.version.replace('.', 'x')))

    def test_startup(self):
        startup(self.boot,'cpmsim')
        startup(self.boot.replace(b'cpmsim',b'RomWBW'),'RomWBW')
        self.assertEqual(len(startup_banner(True)),len('1.4 cpmsim linear'))
        self.assertEqual(len(startup_banner(False)),len('1.4 HBIOS study'))

    def test_reject_misleading_ver(self):
        lines = self.boot.splitlines()
        for index in (0,2):
            stale = lines.copy()
            stale[index] = stale[index].replace(VERSION.encode(),b'1.4')
            with self.assertRaises(AssertionError):
                startup(b'\n'.join(stale),'cpmsim')
        for invalid in (lines[1:],lines[:1]+lines[2:],lines[:2]+lines[3:],lines[::-1]):
            with self.assertRaises(AssertionError):
                startup(b'\n'.join(invalid),'cpmsim')
        with self.assertRaises(AssertionError):
            startup(self.boot,'RomWBW')


if __name__=='__main__':
    unittest.main()
