"""Offline BCP1 views on raw Banked 1.3 build images."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from check_banked_calls import assemble
from romwbw_media import SIZE

ROOT = Path(__file__).resolve().parents[1]
SLOT = 68 * 128
START = 64 * 512 + 227 * 128


# Mirror the sector translations in profiles/tpa63/select.mac.
def portable(i):
    if i < 55:
        return 184+i
    if 71 <= i < 78:
        return 239+i-71
    if 85 <= i < 94:
        return 246+i-85
    return 64+i


def views(length):
    if length not in (SIZE, 16*SIZE):
        raise ValueError('unknown raw boot layout')
    normal = tuple(range(START, START+SLOT))
    if length == SIZE:
        return [normal]
    return [normal, tuple(portable(p//512-64)*512+p%512 for p in normal)]


def mini(dual=False):
    import build_banked_commands as commands
    src = ROOT/'src/banked'
    with TemporaryDirectory() as tmp:
        source = (src/'mini-linear.mac').read_text().replace(
            '        INCLUDE shell-header.inc', (src/'shell-header.inc').read_text())
        early = 'MRECOVER' if dual else 'MMSINIT'
        guard = (src/'mms/guard.inc').read_text().replace('@FCB@', early.ljust(8)+'COM')
        guard = guard.replace('@CMD@', early).replace('@TAG@', 'MFR1' if dual else 'MFC1')
        source = source.replace('        INCLUDE guard.inc', guard)
        return commands.package(assemble(Path(tmp),'z80asm','mini',source,0x1e00)[0])


def extract(disk):
    return b''.join(bytes(disk[i] for i in view) for view in views(len(disk)))


def identity(disk):
    # Bind the complete boot tracks, excluding only physical CCP bytes.
    boot = bytearray(disk[:256*512])
    for view in views(len(disk)):
        for pos in view:
            boot[pos] = 0
    return sha256(boot).hexdigest()


def replace(disk, package, validate):
    mapping = views(len(disk))
    catalog = json.loads((ROOT/'tools/banked_ccp_media.json').read_text())
    allowed = catalog.get(identity(disk), [])
    if not allowed:
        raise ValueError('unknown or damaged system')
    if len(package) != SLOT*len(mapping):
        raise ValueError('expected one BCP1 package per boot view')
    result = bytearray(disk)
    for n, view in enumerate(mapping):
        part = package[n*SLOT:(n+1)*SLOT]
        validate(part)
        for pos, value in zip(view, part):
            result[pos] = value
    if extract(result) != package:
        raise ValueError('conflicting shared sectors')
    if sha256(package).hexdigest() not in allowed:
        raise ValueError('unmatched core and CCP')
    return bytes(result)
