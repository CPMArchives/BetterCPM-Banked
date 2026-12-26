from pathlib import Path
import sys
v=sys.argv[1]
folder=Path('integrate-0-'+v+'-single-fit')/v
s=(folder/'run.py').read_text()
s=s[:s.index('factory=')]+"""factory=lab/('romwbw-63-build' if rc else 'cpmsim-63-build')/'disk.img'
sys.path.insert(0,str(lab))
from shell.patch import install
import subprocess
"""+s[s.index('hx=lambda'):]
s=s.replace(' o=1024 if rc else 0',""" (w/'boot.img').write_bytes(a)
 place=Path.cwd()
 os.chdir(lab)
 install(w/'boot.img')
 os.chdir(place)
 a=bytearray((w/'boot.img').read_bytes())
 o=0""")
s=s[:s.index(' off=0x24400')]+"""
 (w/'boot.img').write_bytes(a)
 shutil.copyfile(factory.parent/'diskdefs',w/'diskdefs')
 def put(src,name):
  subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',str(src),'0:'+name],cwd=w,check=True)
 for name,data in [('MMSINIT',p),('Q5CHECK',q),('MMSPAGES',r),('MMSMIX',z),('MMSDRAIN',extra)]:
  (w/name).write_bytes(data)
  put(name,name+'.COM')
 for n in ['ONE.RSX','MENU.COM','FILES.COM','VIEW.COM','TOOLS.COM']:
  put(lab/'shell'/n,n)
 for n in ['on','ecp']:
  subprocess.run(['z80asm','-fb','-o'+n+'.com',str(lab/(n+'.mac'))],cwd=w,check=True)
  put(n+'.com',n+'.com')
 a=bytearray((w/'boot.img').read_bytes())
 if rc:
  from check_banked_hbios_62k import ide_header
  a[4096+30]=1
  (w/'test.ide').write_bytes(ide_header(a,1)+a)
  cmd=[str(sim),'-b','-a','-f','-r',str(rom),'-i','test.ide']
 else:
  (w/'disks/images').mkdir(parents=True)
  (w/'disks/drivea.dsk').write_bytes(a)
  cmd=[str(sim)]
@feed
 prompt=r'ROOT\\]> _ \\rA0 \\[ROOT\\]> '
 try:
  if rc:
   t.expect('Boot .*Help.*:',35);time.sleep(.6);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\\r')
  t.expect(prompt,160)
  def run(command,*markers):
   print(command,flush=True)
   t.type_command(command)
   for marker in markers:t.expect(marker,600 if rc else 90)
   t.expect(prompt,120 if rc else 15)
   assert not any(x in t.data for x in (b'MMS FAIL',b'PROBE FAILED',b'TEST FAIL'))
  for cycle in range(2):
   run('mmsinit','MMS PASS')
   run('on','CONTROL OK')
   run('rsx load one','RSX updated')
   run('submit ask','FROM BATCH','PRICE .5','Both lines returned')
   run('menu','TOOLS SAVED 4','RESOLVER>runmax','PASS 64512 through FCFFh','TOOLS VERIFIED','VIEW VERIFIED','FILES VERIFIED','MENU VERIFIED')
   run('mmsmix')
   run('mmsdrain')
   run('q5check','MMS PASS')
   run('runmax','RESOLVER>runmax','PASS 64512 through FCFFh')
   run('mmspages','MMS PASS')
   run('submit ask','FROM BATCH','PRICE .5','Both lines returned')
   run('rsx unload xone','RSX updated')
   run('ver /v','TPA available: 63K')
   if cycle==0:run('cold')
  assert t.data.count(b'RESOLVER>')==t.data.count(b'PASS 64512 through FCFFh')==4
  print('PASS',flush=True)
 finally:
  t.close()
  (lab/(mode+'.done')).write_bytes(t.data)
  Path(tag+'.log').write_bytes(t.data)
  for n,suffix in [('watch','.trace'),('events','.events')]:
   if (w/n).exists():shutil.copyfile(w/n,tag+suffix)
"""
original=(folder/'run.py').read_text()
feed=original[original.index(' import threading'):original.index(' prompt=r')]
s=s.replace('@feed',feed).replace("sim=Path('rcplus' if rc else 'cpplus').resolve()","sim=Path('../../watchbin/'+('rcplus' if rc else 'cpplus')).resolve()")
(folder/'verified.py').write_text(s)
