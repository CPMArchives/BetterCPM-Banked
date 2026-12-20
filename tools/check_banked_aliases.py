"""Run against a disposable integrated 800 KiB set using the kit's cpmsim."""
from pathlib import Path
import subprocess
import sys

from build_banked import disk_definition, LETTERS
from build_banked_floppies import FORMATS
from check_banked_floppies import check, BOOT, ROOT
from fdf_format import select_fdf
from install_banked import FDF_RECORD


def exercise(send, volume, work):
    disks = work/'disks'
    medium = disks/'driveb.dsk'

    def bind(letter, unit, ident):
        send(f'config /logical={letter} /physical={unit} /format="{ident}"', 'Drive changed')

    def mount(ident):
        fmt = select_fdf(ROOT/'metadata/DISK.FDF', ident)
        raw = bytearray(b'\xe5'*fmt.image_bytes)
        start = fmt.off*fmt.raw_track_bytes
        raw[start:start+32] = b'\0'+ident.encode()+b'  TXT'+bytes(20)
        medium.write_bytes(raw)
        return fmt

    def expect(letter, ident):
        send('dir '+letter+':', ident)

    ids = send('config /formats')
    assert all(i.encode() in ids for i in FORMATS)
    send('config', 'Your choice:', b'')
    send(b'C', 'Dev  Drives  Device description', b'')
    send(b'\r', 'Your choice:', b'')
    send(b'D', '[X] FDB', b'')
    send(b'E', 'Apply changes', b'')
    send(b'C', 'pending', b'')
    send(b'\x03', '[E]  04', b'')
    send(b'E', 'Apply changes', b'')
    send(b'C', 'pending', b'')
    send(b'S', 'Drive changed', b'')
    send(b'\r', '[E]  --  Unassigned', b'')
    send(b'B', 'Apply changes', b'')
    send(b'A', 'Device number', b'')
    send('01','Apply changes',b'')
    send(b'B','Compatible disk formats',b'')
    send(b'I','Apply changes',b'')
    send(b'S','Drive changed',b'')
    send(b'\r', '[X] FDB', b'')
    send(b'\x03','Your choice:',b'')
    send(b'\x03')
    bind('C', 1, 'MMI008')
    before = send('config /show', 'B:  MMF045  unit 1')
    for tail in ['q /physical=1 /format=mmf045', 'b /physical=16 /format=mmi008',
                 'b /physical=0 /format=bogus1', 'b /physical=1 /format=mmf045 extra',
                 'b /physical=1 /format="mmi008']:
        send('config /logical='+tail)
    assert send('config /show') == before
    # No CONFIG or reset between disk changes, including a return to B.
    for letter, ident in [('B','MMF045'), ('C','MMI008'), ('B','MMF045')]:
        mount(ident)
        expect(letter, ident)
    bind('D', 15, 'MMF017')
    bind('P', 15, 'MMF017')
    send('dup /copy d: p:', 'Refused')
    send('config', 'Your choice:', b'')
    send(b'S', 'Enter * for current map', b'')
    send('*', 'Save for cold boot?', b'')
    send(b'Y', 'Saved.', b'')
    send(b'\r', 'Your choice:', b'')
    send(b'\x03')
    send('cold', end=BOOT)
    send(b'\r', 'Named-directory set loaded')
    assert b'C:  MMI008  unit 1' in send('config /show', 'B:  MMF045  unit 1')
    send('config /save e=-', 'Saved.')
    send('cold', end=BOOT)
    send(b'\r', 'Named-directory set loaded')
    send('config /show', 'E:  unassigned')
    bind('E', 0, 'MMF045')
    send('config /show', 'E:  MMF045  unit 0')
    # Exercise both directory and file I/O on every admitted floppy format.
    for ident in FORMATS:
        mount(ident)
        bind('B', 1, ident)
        expect('B', ident)
        send('pip b:proof.txt=a:banked.txt')
        send('type b:proof.txt', 'BetterCP/M Banked')
    # Give the last medium its own transients before moving A away from
    # the bootstrap. The next CONFIG and the maximum COM must load via A.
    selected = ['MMI008'] + [i for i in FORMATS if i != 'MMI008'][:15]
    assert len(set(selected)) == 16
    for letter, ident in zip(LETTERS[1:], selected[1:]):
        bind(letter, 1, ident)
    fmt = mount(selected[0])
    (work/'diskdefs').write_text((volume/'diskdefs').read_text()+disk_definition(fmt))
    startup = 'config.com startup.sub submit.com xsub.com ndr.com system.ndr path.com info.com cold.com'.split()
    for definition, args in [('a', [disks/'drivea.dsk', *('0:'+n for n in startup), '.']),
                             ('banked', [medium, *startup, 'big.com','0:'])]:
        subprocess.run(['cpmcp','-T','raw','-f',definition,*args], cwd=work, check=True)
    bind('A', 1, selected[0])
    send('config', 'Your choice:', b'')
    send(b'C', '01:  ABCDEFGHIJKLMNOP  Virtual floppy', b'')
    send(b'\x03', 'Your choice:', b'')
    send(b'D','[X] FDB',b'')
    send(b'\x03','Your choice:',b'')
    send(b'\x03')
    listing = send('config /show')
    for letter, ident in zip(LETTERS, selected):
        assert f'{letter}:  {ident}  unit 1  first track 0'.encode() in listing, listing
    send('big', '62 KiB COM passed')
    send('config /save', 'Saved.')
    send('cold', end=BOOT)
    send(b'\r', 'Named-directory set loaded')
    result = send('config /show')
    assert result == listing, (result.split(b'\r\n')[1:], listing.split(b'\r\n')[1:])
    send('big', '62 KiB COM passed')

    # A missing mapper must still suppress every dependent alias. Damage
    # only the disposable bootstrap copy, then repair it and reboot.
    boot = disks/'drivea.dsk'
    clean = boot.read_bytes()
    damaged = bytearray(clean)
    damaged[FDF_RECORD * 128] ^= 1
    boot.write_bytes(damaged)
    send('cold', end=BOOT)
    send(b'\r', 'Named-directory set loaded')
    degraded = send('config /show')
    for letter, ident in zip(LETTERS, selected):
        expected = 'unassigned' if ident in ('MMF046','MMF055') else ident
        assert f'{letter}:  {expected}'.encode() in degraded, degraded
    send('config /save', 'Save refused')
    boot.write_bytes(clean)
    send('cold', end=BOOT)
    send(b'\r', 'Named-directory set loaded')
    assert send('config /show') == listing


if __name__ == '__main__':
    kit, volume = [Path(p).resolve() for p in sys.argv[1:]]
    count = check(kit, volume, kit/'runtime/cpmsim/cpmsim', exercise)
    print(f'PASS: {count} exchanges, {len(FORMATS)} formats, A-P on unit 1, 62 KiB COM')
