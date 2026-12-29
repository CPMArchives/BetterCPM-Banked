"""Check each guard independently on a disposable cpmsim 63K boot image."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import sys

from banked_ccp_media import views
from build_banked_commands import package
from check_banked_cpx import Terminal

if not __debug__:
    raise ValueError('Assertions required')
root,lab = map(Path,sys.argv[1:])
sim = (lab/'Banked-linear/cpmsim').resolve()
original = (root/'plain/disks/drivea.dsk').read_bytes()
view = views(len(original))[0]
for end in (0x23a9,0x243f,0x248d,0x2566,0x3c81,0x2688,0x2ab3,0x3ad0):
    image = bytearray(original)
    body = bytearray(image[p] for p in view[:-2])
    body[end-1-0x1e00] ^= 1
    for i,n in zip(view,package(bytes(body))):
        image[i] = n
    with TemporaryDirectory() as td:
        w = Path(td)
        (w/'disks/images').mkdir(parents=True)
        (w/'disks/drivea.dsk').write_bytes(image)
        t = Terminal(sim,w,command=[str(sim)])
        try:
            t.expect('Enter: boot',40)
            os.write(t.master,b'\r')
            prompt = r'\rA0 [^\r\n]*>  \rA0 [^\r\n]*> '
            t.expect('A0:INFO',60)
            t.expect(prompt,30)
            start = len(t.data)
            t.type_command('b2stat')
            t.expect(prompt,30)
            assert b'\n!\r' in t.data[start:t.cursor], t.data[-100:]
            print(f'PASS {end-1:04X} detected')
        finally:
            t.close()
