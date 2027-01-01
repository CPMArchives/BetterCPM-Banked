"""Observe selected instruction boundaries on private copies of driver media."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import probe
from check_banked_cpx import Terminal, ide_header, DISKDEFS

if not __debug__:
    raise SystemExit('Assertions required')
src, root, *rom = [Path(arg).resolve() for arg in sys.argv[1:]]
machine = 'romwbw' if rom else 'cpmsim'
probe.body += r"""
static unsigned tracking, entered;
if ((!b0 && !b2 && pos==0x103 && count==0xa51c) || (b0 && pos==0x4c15)) {
 tracking=1; entered=0;
}
if (tracking && b0) {
 unsigned first = !entered && pos>=0x1e00 && pos<0x4000;
 if(first)entered=1;
 if(first || pos==0x1cb || pos==0x1cc || pos==0x1006 || pos==0x1903 ||
    pos==0x4c03 || pos==0x4c15 || pos==0x4c0f || pos==0xf84 || pos==0x1347 ||
    pos==0x1e06 || pos==0x20b9 || pos==0x4903 || pos==0x5ad7 || pos==0x4600 ||
    pos==0x1e03 || pos==0x1e32 || pos==0x1e77 || pos==0x2cc3 || pos==0x2d9f ||
    pos==0x2d84 || pos==0x1efc || pos==0x1e85) {
   FILE *fp=fopen("warm.log","a");
   fprintf(fp,"%04x/%04x%s ",pos,st,first?"*":"");
   if(pos==0x1e85){tracking=0;fprintf(fp,"\n");}
   fclose(fp);
 }
}
"""


def run(sim, w, mode, size):
    name = f'{mode}/{machine}-{size}'
    image = (root/name/'drivers.img').read_bytes()
    (w/'disk').write_bytes(image)
    (w/'diskdefs').write_text(DISKDEFS)
    bios = (size * 1024 + 0x106).to_bytes(2, 'little')
    cases = {'wret': b'\xc9', 'wjump': b'\xc3\0\0', 'wzero': b'\x0e\0\xc3\x05\0',
             'wbios': b'\xc3' + bios, 'wbig': bytes(65536)}
    for key, code in cases.items():
        (w/'test.bin').write_bytes((b'\x01\x1c\xa5' if key != 'wbig' else b'') + code)
        subprocess.run(['cpmcp', '-T', 'raw', '-f', 'bettercpm-romwbw', 'disk',
                        'test.bin', '0:'+key.upper()+'.COM'], cwd=w, check=True)
    data = (w/'disk').read_bytes()
    cmd = [str(sim)]
    if rom:
        (w/'session.ide').write_bytes(ide_header(data)+data)
        cmd += ['-b','-8','-c','-R','-f','-r',str(rom[0]),'-i','session.ide']
    else:
        os.environ['CCP_CYCLES'] = str(w/'counter.log')
        (w/'disks/images').mkdir(parents=True)
        (w/'disks/drivea.dsk').write_bytes(data)
    t = Terminal(sim, w, command=cmd)
    prompt = r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
    try:
        if rom:
            t.expect(r'Boot \[H=Help\]:', 180)
            time.sleep(.5)
            os.write(t.master, b'2')
            time.sleep(.3)
            os.write(t.master, b'\r')
        t.expect(prompt, 180)
        traces = {}
        for key in cases:
            t.type_command(key)
            if key == 'wbig':
                t.expect('FILE WILL NOT FIT', 60)
            t.expect(prompt, 90)
            lines = (w/'warm.log').read_text().splitlines()
            assert len(lines) == len(traces)+1, lines
            traces[key] = lines[-1].split()
        print(json.dumps(dict(profile=name, image=hashlib.sha256(image).hexdigest(),
                              traces=traces)), flush=True)
    finally:
        t.close()


with tempfile.TemporaryDirectory(dir='/tmp') as temp:
    sim = probe.build(bool(rom), src, Path(temp))
    for mode, size in [('base',63), ('base',62), ('plain',63), ('tc',63)]:
        with tempfile.TemporaryDirectory(dir='/tmp') as td:
            run(sim, Path(td), mode, size)
