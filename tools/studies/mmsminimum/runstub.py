from pathlib import Path
from test_romwbw_system import Terminal
import sys,shutil,os
sim,results=map(lambda p:Path(p).resolve(),sys.argv[1:3])
w=results/'native-stub';(w/'disks/images').mkdir(parents=True,exist_ok=True)
shutil.copyfile(results/'stub.dsk',w/'disks/drivea.dsk')
t=Terminal(sim,w,command=[str(sim)])
p=r'ROOT\]>  \rA0 \[ROOT\]> '
try:
 t.expect('Enter: boot',30);os.write(t.master,b'\r');t.expect(p,40)
 for cmd,expect in [('ver /v','TPA available: 63K'),('mmsfree','Free bytes 00000000h'),('stat mem detail','MAXALLOC'),('config /show','Managed bytes 0'),('big','PASS 64512'),('blocks','QC PASS'),('zero','ZERO PASS'),('all180 X','SWEEP PASS'),('rsx list','NDR'),('cpx list','TPA available: 63K')]:
  t.type_command(cmd);t.expect(expect,80);t.expect(p);print(cmd,'PASS',flush=True)
 t.type_command('cold');t.expect('Try BIG',60);t.expect(p)
 t.type_command('mmsfree');t.expect('Free bytes 00000000h');t.expect(p)
 print('stub CASE PASS')
finally:t.close()
