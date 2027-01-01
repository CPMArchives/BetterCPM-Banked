"""Ordinary candidate-package qualification. Argument: qualification workspace."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys,shutil,json,os,time
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
import target
from check_banked_usb import Terminal,SIZE,ide_header
out=root/('standalone-tests'+target.suffix);out.mkdir(exist_ok=True)
lab=root/'package-lab'
prompt=r'\rA\d+[^\r\n]*>  \rA\d+[^\r\n]*> '
for suffix in ('','-MMS'):
 image=target.kit(root,'Standalone'+suffix)/'Banked-Boot.img'
 for low in (False,True):
  key=('mms' if suffix else 'ordinary')+('-62' if low else '-63')
  print('START',key,flush=True)
  with TemporaryDirectory(dir=out) as td:
   w=Path(td);disk=w/'session.ide';raw=image.read_bytes();disk.write_bytes(ide_header(raw[:SIZE],16)+raw)
   t=Terminal(lab/'rc2014-usb',w,command=[str(lab/'rc2014-usb'),'-b','-a','-f','-r',str(lab/'RCZ80_std.rom'),'-i',str(disk)])
   try:
    t.expect(r'Boot \[H=Help\]:',240);time.sleep(.4);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
    t.expect('Enter = auto',180);os.write(t.master,b'6' if low else b'\r');t.expect('62K / manual' if low else '63K / qualified RCZ80',60);t.expect(prompt,480)
    for line,marker in [('ver','BetterCP/M Banked '+target.version_pattern),('max62' if low else 'big','62 KiB COM passed' if low else 'PASS 64512'),('config /show','HD512')]:
     t.type_command(line);t.expect(marker,90);t.expect(prompt,90)
   finally:t.close();(out/(key+'.terminal')).write_bytes(t.data)
   # Boot writes may affect slice zero, never unrelated retained slices.
   assert disk.read_bytes()[1024+SIZE:]==raw[SIZE:]
  with (out/'results.jsonl').open('a') as f:f.write(json.dumps(dict(case=key,status='PASS',non_system_slices='unchanged'))+'\n')
print('ALL STANDALONE CASES PASSED',flush=True)
