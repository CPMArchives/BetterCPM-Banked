"""Build a separate cpmsim engineering disk using the Banked volume kernel."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from fixtures.hbios103.bind import splice
from check_banked_hbios_62k import ROOT, link, build_disk
from check_banked_calls import check

SRC = ROOT/'src/banked/cpmsim'


def adapter(name, src):
    if name == 'io':
        # A host read is already cached by the host. Avoid retaining an
        # address across replacement or across unrelated image descriptors.
        src = splice(src,'        ; Reuse a clean','CSEEK:', '')
        src = splice(src,'        CP 1\n        JP Z,FATREAD','NOFATWRITE:', '')
        src = src.replace('AND 0FBH', 'AND 0FFH')
        src = splice(src,'        LD HL,(LIMIT)\n        LD BC,(BASE)','READY:  LD (ONLINE),A', '''        LD B,16
        XOR A
CPSELECT: LD (IX+0),A
        INC IX
        INC A
        DJNZ CPSELECT''')
    if name == 'volumes':
        src = splice(src,'EJECT:','; Input sector', (SRC/'linear-volume.inc').read_text())
        src = splice(src,'        LD HL,(PARAM)\n        DEC H','; File-relative sector', '''        LD HL,(PARAM)
        DEC H
        LD DE,0
        JR LINBASE''')
        src = splice(src,'LINBASE:', 'VTRACK:', '''LINBASE:LD A,(IY+0)
        LD (0FE8DH),A
        LD C,5
        RET''')
        # One guarded bootstrap device. Other devices can change type.
        src = splice(src,'        CP 3\n        JR Z,VIRT','DEFAULT:', '''        OR A
        JR Z,DEFAULT
        LD (IX+0),6
        LD (IX+2),0
        CP 5
        JR NC,DEFAULT
        LD (IX+0),5
        LD (IX+3),3
        LD (IX+4),80
        LD HL,CAT+128''')
        # Saved mappings must replay the bootstrap row, and only that row.
        src = splice(src,'UNIQUE: LD A,(INFO+1)','BADSL:', '''UNIQUE: LD A,(INFO+1)
        OR C
        RET Z''')
        src = src.replace('VDTYPE: CP 2','VDTYPE: CP 2\n        JP Z,FAIL')
    return src


def build(kit, dest, extra=None):
    with TemporaryDirectory() as tmp:
        w = Path(tmp)
        link(w,kit,usb=True,linear=True)
        raw = build_disk(w,kit,usb=True,linear=True,extra=extra)
        check(len(raw)==8519680, 'expected 16640 blocks')
        dest.parent.mkdir(exist_ok=True,parents=True)
        with dest.open('xb') as out:
            out.write(raw)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kit',type=Path)
    p.add_argument('dest',type=Path)
    args=p.parse_args()
    build(args.kit.resolve(),args.dest)
