"""Recount raw emulator captures from the two profile output directories."""
from pathlib import Path
import re
import sys

if not __debug__ or len(sys.argv) != 3:
    raise SystemExit('Use python3 -B tools/tcap/audit.py STANDALONE SHELLS')
standalone, shells = map(Path, sys.argv[1:])
for target, free in [('cp', 122240), ('r', 244992)]:
    for mode in ('fallback', 'full', 'shells'):
        directory = shells if mode == 'shells' else standalone
        capture = directory / f'{target}-{mode}.log'
        raw = capture.read_bytes()
        data = re.sub(rb'\x1b\[[0-9;?]*[A-Za-z]', b'', raw)

        def count(token, expected):
            found = data.count(token)
            assert found == expected, (capture.name, token, found, expected)

        count(b'FAILED', 0)
        count(b'FILE WILL NOT FIT', 1)
        if mode == 'fallback':
            count(b'Requires matching 63K TCAP profile', 2)
            count(b'Basic console', 1)
            count(b'62 KiB COM passed', 1)
            print(capture.name, '62K maximum, managed selection refused twice, BASIC passed')
            continue
        count(b'PAIRED ANSI', 3)
        count(b'PAIRED VT52', 1)
        count(b'Monitor request rejected', 2)
        count(b'FOREIGN PRESERVED', 1)
        count(b'Basic console', 2)
        count(f'Free      {free/1024} KiB'.encode(), 3)
        count(b'64512 through FCFFh', 2 if mode == 'shells' else 1)
        if mode == 'full':
            count(b'RSX rejected', 3)
            for token in (b'TEN SERVICES', b'01 counter', b'02 counter', b'GUARD PASS'):
                count(token, 1)
            detail = 'seven leaves, three admission refusals, guards passed'
        else:
            pattern = rb'Push 1.*?Push 2.*?Push 3.*?64512 through FCFFh.*?Pop 3.*?Pop 2.*?Pop 1'
            assert len(re.findall(pattern, data, re.S)) == 2
            count(b'Shell cancelled', 0)
            detail = 'two complete three-level returns'
        print(capture.name, '63K maximum, ANSI x3, VT52 x1, two selection refusals,',
              free, 'free at both endpoints,', detail)
