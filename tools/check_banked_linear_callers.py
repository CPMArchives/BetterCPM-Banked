"""Check specific legacy caller builds on a disposable copy of TORONTO."""
import argparse
import os
import shutil
from pathlib import Path
from check_banked_linear import build, session, digest, check

def test(kit,sim,configured,collection,w):
    os.environ.pop('CPMSIM_WRITABLE', None)
    w.mkdir()
    programs=[configured/'caller-tools/SDZ.COM',configured/'ppip18/PPIP.COM']
    for f in programs:
        print(f.name,digest(f))
    build(kit,w/'disks/drivea.dsk',[(f.name.lower(),f.read_bytes()) for f in programs])
    disk=w/'disks/images/TORONTO.DSK'
    disk.parent.mkdir()
    shutil.copyfile(collection/'TORONTO.dsk',disk)
    before=digest(disk)
    start=[('config /set h hosthd z80hdb','Drive changed'),
           ('mount h: toronto.dsk /ro','mounted read-only')]
    # Log the legacy programs' actual output, including a silent return.
    for cmd in ('sdz h:001-004.zip','ppip a:=h:001-004.zip','pip a:=h:001-004.zip[ov]'):
        session(sim,w,start+[(cmd,'\\r\\n'),('dir a:001-004.zip','FREE')])
        last=(w/'console.log').read_bytes().rsplit(b'mounted read-only',1)[1]
        print(cmd,last.split(cmd.encode()+b' ',1)[-1].split(b'A0 [ROOT]>',1)[0].strip(),last[-115:])
    check(before==digest(disk),'archive changed')
    session(sim,w,start+[('dir a:001-004.zip','412K'),('stat h:','455712K')])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('kit','sim','configured','collection','output'):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    test(*(x.resolve() for x in vars(args).values()))
