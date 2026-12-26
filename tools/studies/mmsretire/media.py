"""Run from an empty disposable LAB alongside the 1.1 Standalone package."""
from check_banked_hbios_62k import ide_header,SIZE
from check_banked_large_usb import sample
from pathlib import Path
x=Path('BetterCPM-Banked-1.1-Standalone/Banked-Boot.img').read_bytes()[:SIZE]
with open('Banked-USB.ide','xb') as f:
 f.write(ide_header(x,16)+x)
sample(Path('.'),'Z80HDB')
import struct
d=bytearray(65536*512)
d[:3]=bytes.fromhex('eb3c90')
d[3:11]=b'MSDOS5.0'
struct.pack_into('<HBHBHHBHHHII',d,11,512,32,1,2,512,0,248,130,32,16,0,1048576+4096)
d[38]=41
d[43:62]=b'NO NAME    FAT16   '
d[510:512]=b'\x55\xaa'
x=536870912
n=x//16384
for off in [512,131*512]:
 for i in range(n+3):struct.pack_into('<H',d,off+2*i,65528 if not i else 65535 if i in [1,2,n+2] else i+1)
def entry(a,name,c,sz):
 d[a:a+11]=name.ljust(11).encode()
 d[a+11]=32 if sz else 16
 struct.pack_into('<HI',d,a+26,c,sz)
entry(261*512,'SIGM',2,0)
a=293*512
entry(a,'.',2,0)
entry(a+32,'..',0,0)
entry(a+64,'Z80HDB  DSK',3,x)
with open('Banked-USB.img','xb') as f:
 f.write(d[:a+16384])
 f.write(open('Z80HDB.DSK','rb').read(1048576))
 f.truncate((1048576+4096)*512)
