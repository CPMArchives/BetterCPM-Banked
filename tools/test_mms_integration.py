"""Build and exercise private copies of the 1.3 63K factory media."""
from pathlib import Path
import os, time, hashlib, sys
from tempfile import TemporaryDirectory
from test_romwbw_system import Terminal
rc=sys.argv[1]=='rc'
assert __debug__ and sys.argv[1] in ('cp','rc')
sim,factory=map(lambda x:Path(x).resolve(),sys.argv[2:4])
if rc:rom=Path(sys.argv[4]).resolve()
with TemporaryDirectory() as tmp:
 w=Path(tmp)
 from build_mms_profile import build
 mode=sys.argv[5 if rc else 4] if len(sys.argv)>(5 if rc else 4) else ''
 boot_test=mode in ('coldboot','nostart','mmscoldboot','mmsnostart','clean','mmsclean')
 no_start=mode in ('nostart','mmsnostart')
 clean=mode in ('clean','mmsclean')
 free,active,blocks,directory,expected_image=build(w,factory,rom if rc else None,mode=mode)
 cmd=[str(sim),'-b','-a','-f','-r',str(rom),'-i','test.ide'] if rc else [str(sim)]
 def verify_fdf():
  assert b'FDF PASS' in t.data and b'FDF FAIL' not in t.data
  with (w/('test.ide' if rc else 'disks/drivea.dsk')).open('rb') as disk:
   actual=bytearray()
   for number in blocks:
    disk.seek(directory+4096*number)
    actual.extend(disk.read(4096))
  assert actual==expected_image
  print('FDF verified',len(actual),hashlib.sha256(actual).hexdigest(),flush=True)
 t=Terminal(sim,w,command=cmd)
 prompt=r'ROOT\]>  \rA0 \[ROOT\]> '
 try:
  if rc:
   t.expect('Boot .*Help.*:',20);time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
   t.expect('Enter = auto');os.write(t.master,b'6' if mode=='fallback' else b'\r')
  if no_start:prompt=r'A0>  \rA0> '
  # RC2014 emulation may spend more than 20 seconds on cold startup.
  t.expect(prompt,180 if rc else 15)
  if mode in ('extensions','mmsextensions'):
   assert rc==(mode=='mmsextensions')
   def check(line,result):
    start=len(t.data)
    t.type_command(line)
    t.expect(result,30)
    t.expect(prompt,20)
    return t.data[start:]
   if rc:
    check('assign m:=md0:','M:=MD0:0')
    check('assign m:=',r'M:=')
    check('mmsinit','MMS active')
   available=f'Free bytes {free:08X}h'
   check('mmsfree',available)
   check('probe','BIOS SELDSK and DPB passed')
   for cycle in range(2):
    check('rsx load counter','RSX updated')
    check('ticktest','01 counter')
    check(f'ndr /save a:trial{cycle}.ndr','Named-directory set saved')
    check('mmsfree',available)
    check(f'ndr /load a:trial{cycle}.ndr','Named-directory set loaded')
    check('rsx list','TICK 1[.]0')
    check('blocks','QC PASS')
    check('mmsfree',available)
    check('big','PASS 64512 through FCFFh')
    check('over','FILE WILL NOT FIT')
    check('rsx list','TICK 1[.]0')
    check('ticktest','02 counter')
    check('rsx unload tick','RSX updated')
    check('ticktest','Service unavailable')
    assert b'TICK' not in check('rsx list','NDR  2[.]0')
    check('blocks','QC PASS')
    check('mmsfree',available)
   check('cpx list','TPA available: 63K')
   check('config /show','HD512')
   check('span','SPAN PASS')
   assert b' FAIL' not in t.data
   print('PASS',mode)
   sys.exit()
  if mode=='fallback':
   assert rc
   for line, expected in [('stat mem','63488 bytes'),('mmsinit','MMS declined'),
                          ('mrecover','Recovery refused'),
                          ('max62','62 KiB COM passed'),('big','FILE WILL NOT FIT'),
                          ('assign m:=md0:', 'M:=MD0:0'),('dir m:','NO FILE')]:
    t.type_command(line)
    t.expect(expected,120 if line in ('max62','big') else 25)
    t.expect(prompt)
   print('PASS fallback')
   sys.exit()
  if mode=='limited':
   assert not rc and b'MMS declined' in t.data and b'MMS active' not in t.data
   t.type_command('stat mem')
   t.expect(r'12 x 36 KiB = 432 KiB banked [+] 28 KiB shared = 460 KiB total')
   t.expect('MMS unavailable')
   t.expect(prompt)
   t.type_command('mmsfree')
   t.expect('MMS unavailable')
   t.expect(prompt)
   t.type_command('big')
   t.expect('PASS 64512 through FCFFh')
   print('PASS limited')
   sys.exit()
  if boot_test:
   def command(line,result):
    t.type_command(line)
    t.expect(result,120 if rc and line == 'big' else 35)
    t.expect(prompt,20)
   def check_free():
    if clean:
     command('stat mem detail',r'Free +239[.]25 KiB' if rc else r'Free +119[.]375 KiB')
    else:
     command('mmsfree',f'Free bytes {free:08X}h')
   if rc:
    command('assign m:=md0:','M:=MD0:0')
    command('assign m:=',r'M:=')
    command('mmsinit','MMS active')
   check_free()
   if clean:command('big','PASS 64512 through FCFFh')
   else:command('span','SPAN PASS')
   t.type_command('cold')
   if rc:t.expect('MD0 recovered',30)
   else:t.expect('MMS active',30)
   t.expect(prompt,180 if rc else 20)
   if rc:
    command('stat mem' if clean else 'mmsfree','MMS unavailable')
    command('assign m:=md0:','M:=MD0:0')
    command('assign m:=',r'M:=')
    command('mmsinit','MMS active')
   check_free()
   if not clean:command('blocks','QC PASS')
   if clean:command('big','PASS 64512 through FCFFh')
   else:command('span','SPAN PASS')
   assert b' FAIL' not in t.data
   print('PASS',sys.argv[-1])
   sys.exit()
  if rc and len(sys.argv)>5:
   mode=sys.argv[5]
   assert mode in ('mms','mmsguard','mmsretired','mmsopen','mmstrace','mmsfast','mmsw','mmsc','mmsreplay','mmsfiles','mmsearly','mmsmarked','mmsloaded') or mode in ('trial','warm','cold','release','xentry','hold')
   def send(command,expected=None):
    t.type_command(command)
    if command.startswith('era '):
     t.expect('Erase.*Y/N');os.write(t.master,b'y')
    if command=='sweep':
     while True:
      result=t.expect(r'Sweep (passed|failed)|[0-9A-F]{6} ',40)
      print(result,flush=True)
      if result.startswith('Sweep'):
       assert result=='Sweep passed'
       break
    elif expected:t.expect(expected,120 if command in ('submit ask','owners') else 30)
    if command=='submit ask':verify_fdf()
    t.expect(prompt,15)
   def reboot():
    t.expect('Boot .*Help.*:',25)
    time.sleep(.45)
    os.write(t.master,b'2')
    time.sleep(.2)
    os.write(t.master,b'\r')
    t.expect('Enter = auto')
    os.write(t.master,b'\r')
   send('assign m:=md0:', 'M:=MD0:0')
   if mode=='mmsguard':
    send('mmsinit','MD0 assigned. MMS declined')
    send('assign m:=')
    send('assign n:=md0:','N:=MD0:0')
    send('mmsinit','MD0 assigned. MMS declined')
    send('pip n:proof.txt=a:banked.txt')
    send('assign n:=')
    send('mmsinit','Directory occupied. MMS declined')
    send('mdprobe','MD0 readable')
    send('assign m:=md0:','M:=MD0:0')
    send('type m:proof.txt','BetterCP/M Banked 1.3 - RomWBW HBIOS')
    send('span','SPAN PASS')
    print('PASS',mode,flush=True)
    sys.exit()
   if mode=='trial':
    send('pip m:proof.txt=a:banked.txt')
    send('assign m:=')
    send('mdtrial t','DIRECTORY IN USE')
    send('assign m:=md0:')
    send('type m:proof.txt','BetterCP/M Banked 1.3 - RomWBW HBIOS')
    send('era m:proof.txt','1 FILE ERASED')
   send('assign m:=')
   send('assign m:',r'M:=\r')
   if mode in ('mmsearly','mmsmarked','mmsloaded'):
    t.type_command('mmsinit')
    reboot()
    if mode=='mmsearly':
     t.expect('Recovery refused',20)
     t.expect(prompt,15)
     send('mdprobe','MD0 unverified')
     t.type_command('restart c')
     reboot()
    else:
     t.expect('MD0 recovered',20)
    t.expect(prompt,20)
    send('mmsfree','MMS unavailable')
    send('mdprobe','MD0 readable')
    send('assign m:=md0:','M:=MD0:0')
    send('pip m:again.txt=a:banked.txt')
    send('type m:again.txt','BetterCP/M Banked 1.3 - RomWBW HBIOS')
    send('span','SPAN PASS')
    print('PASS',mode,flush=True)
    sys.exit()
   if active:
    send('mmsinit','MMS active')
    send('mmsfree',f'Free bytes {free:08X}h')
    send('mrecover','Recovery refused')
    send('assign m:=md0:','Assignment unchanged')
    send('assign m:',r'M:=\r')
    if mode in ('mmsretired','mmsopen'):
     t.type_command('restart w')
     reboot()
     # The recovery guest itself reboots firmware at the selected boundary.
     reboot()
     if mode=='mmsretired':
      t.expect('Recovery refused',20)
      t.expect(prompt,20)
      send('mdprobe','MD0 unverified')
      t.type_command('restart c')
      reboot()
     t.expect(prompt,20)
     send('mmsfree','MMS unavailable')
     send('mdprobe','MD0 readable')
     send('assign m:=md0:','M:=MD0:0')
     send('pip m:again.txt=a:banked.txt')
     send('type m:again.txt','BetterCP/M Banked 1.3 - RomWBW HBIOS')
     send('span','SPAN PASS')
    elif mode in ('mmsfast','mmstrace'):
     send('sweep','Sweep passed')
    elif mode=='mms':
     for command,expected in [('span','SPAN PASS'),('lifetime','Lifetime armed'),('lifetime','Lifetime passed'),('blocks','QC PASS'),('limits','QC PASS'),('high','PHASE PASS'),('mapping','QC PASS'),('owners','QC PASS'),
                              ('mmsfree',f'Free bytes {free:08X}h'),('leak',None),('blocks','QC PASS'),
                              ('abandon',None),('blocks','QC PASS'),('sweep','Sweep passed'),('mmsfree',f'Free bytes {free:08X}h')]:
      print(command,flush=True)
      send(command,expected)
     for command,expected in [('submit ask','Both lines returned'),('ver','BetterCP.M Banked 1.3'),('rsx list','TPA available: 63K'),
                              ('stat mem','TPA 64512 bytes'),('path','PATH: A0:'),
                              ('pip temp.txt=banked.txt',None),('dir temp.txt','TEMP +TXT'),
                              ('type temp.txt','BetterCP/M Banked 1.3 - RomWBW HBIOS'),
                              ('era temp.txt','1 FILE ERASED'),('dir temp.txt','NO FILE'),
                              ('mmsinit','MMS declined'),('mmsfree',f'Free bytes {free:08X}h'),
                              ('span','SPAN PASS')]:
      print(command,flush=True)
      send(command,expected)
     send('serial','QC PASS')
     t.type_command('restart w')
     reboot()
     t.expect('MD0 recovered',20)
     t.expect(prompt,20)
     send('mdprobe','MD0 readable')
     send('assign m:=md0:','M:=MD0:0')
     send('dir m:','NO FILE')
     assert t.data.count(b'SPAN PASS')==2 and t.data.count(b'QC PASS')==7
     assert t.data.count(f'Free bytes {free:08X}h'.encode())==4
     assert b'NDR  2.0' in t.data and b' FAIL' not in t.data
     assert b'Read back [FROM BATCH]' in t.data and b'Read back [PRICE $5]' in t.data
    else:
     t.type_command('restart '+('w' if mode=='mmsw' else 'c'))
     reboot()
     if mode=='mmsw':t.expect('MD0 recovered',20)
     t.expect(prompt,20)
     send('mmsfree','MMS unavailable')
     send('mdprobe','MD0 readable')
     send('assign m:=md0:','M:=MD0:0')
     if mode=='mmsfiles':
      send('pip m:proof.txt=a:banked.txt')
     send('assign m:=')
     if mode=='mmsfiles':
      send('mmsinit','Directory occupied. MMS declined')
      send('mdprobe','MD0 readable')
      send('assign m:=md0:','M:=MD0:0')
      send('type m:proof.txt','BetterCP/M Banked 1.3 - RomWBW HBIOS')
      send('assign m:=')
     elif mode=='mmsreplay':
      t.type_command('mmsinit')
      reboot()
      t.expect('MD0 recovered',20)
      t.expect(prompt,20)
      send('mmsfree','MMS unavailable')
      send('mdprobe','MD0 readable')
     else:
      send('mmsinit','MMS active')
      send('mmsfree',f'Free bytes {free:08X}h')
      send('blocks','QC PASS')
      send('limits','QC PASS')
      t.type_command('restart w')
      reboot()
      t.expect('MD0 recovered',20)
      t.expect(prompt,20)
      send('mdprobe','MD0 readable')
     send('assign m:=md0:','M:=MD0:0')
     send('pip m:again.txt=a:banked.txt')
     send('type m:again.txt','BetterCP/M Banked 1.3 - RomWBW HBIOS')
     send('span','SPAN PASS')
    print('PASS',mode,flush=True)
    sys.exit()
   if mode=='trial':
    send('mdtrial t','BLOCKED 512 R[+]W, VERIFIED 496, RESTORED')
   elif mode=='hold':
    send('mdtrial h','496 PATTERNS OK')
    send('span','SPAN PASS')
    send('stat mem','TPA 64512 bytes')
    send('type banked.txt','BetterCP/M Banked 1.3 - RomWBW HBIOS')
   else:
    t.type_command('mdtrial '+mode[0])
    t.expect('496 PATTERNS OK',30)
    t.expect('Boot .*Help.*:',25);time.sleep(.45);os.write(t.master,b'2');time.sleep(.2);os.write(t.master,b'\r')
    t.expect('Enter = auto');os.write(t.master,b'\r')
    t.expect(prompt,15)
   closed=mode in ('warm','hold')
   send('mdtrial v','BOUND ZERO, READ ERR_IO' if closed else 'BOUND EIGHT')
   if mode=='xentry':
    assert b'DIRECTORY IN USE' in t.data
    send('assign m:=md0:', 'M:=MD0:0')
    send('dir m:',r'POOLTEST +TMP')
    send('span','SPAN PASS')
    print('Cold restart exposed simulated payload as POOLTEST.TMP')
    sys.exit()
   assert b'256 EMPTY ENTRIES' in t.data and b'ALL PATTERNS SURVIVED' in t.data
   send('mdprobe','MD0 unverified' if closed else 'MD0 readable')
   if not closed:
    send('assign m:=md0:', 'M:=MD0:0')
    send('pip m:again.txt=a:banked.txt')
    send('type m:again.txt','BetterCP/M Banked 1.3 - RomWBW HBIOS')
   send('span','SPAN PASS')
   print(mode,'all 496 patterns intact', 'MD0 blocked' if closed else 'MD0 readable')
   sys.exit()
  if not rc:
   t.type_command('submit ask')
   t.expect('Both lines returned',120)
   verify_fdf()
   t.expect(prompt,15)
   t.type_command('sweep')
   t.expect('Sweep passed',60)
   t.expect(prompt,15)
  for command in (['span','ver','rsx list','stat mem','path','type banked.txt','pip temp.txt=banked.txt','dir temp.txt','era temp.txt','dir temp.txt']+(['assign m:=md0:','pip m:proof.txt=a:banked.txt','dir m:','mdprobe','assign m:=','assign m:','mdprobe','assign m:=md0:','dir m:','type m:proof.txt','span','mmsfree','info'] if rc else ['mmsfree','mmsinit','mmsfree','lifetime','lifetime','blocks','limits','high','mapping','owners','mmsfree','leak','blocks','abandon','blocks','span','info','mmsfree','serial'])):
   t.type_command(command)
   if command.startswith('era '):
    t.expect('Erase.*Y/N');os.write(t.master,b'y')
   t.expect(prompt,90 if command=='owners' else 10)
 finally:
  t.close()
  Path('integration-'+(mode or sys.argv[1])+'.log').write_bytes(t.data)
 log=bytes(t.data).replace(b'\r',b'')
 assert log.count(b'SPAN PASS')==2 and b'TPA available: 63K' in log
 assert b'TEMP     TXT' in log and b'1 FILE ERASED' in log and b'A0: NO FILE' in log
 assert b' FAIL' not in log
 if rc:
  assert b'HBIOS application banks: 3' in log
  before,after=log.split(b'\nM:=\n',1)
  for stage in (before,after):
   assert stage.count(b'MD0 readable via HBIOS. MMS refused.')==1
   assert stage.count(b'M:=MD0:0')==1 and b'PROOF    TXT' in stage
  assert b'BetterCP/M Banked 1.3 - RomWBW HBIOS' in after
  assert b'MMS unavailable' in after
  print('PASS: unassigned MD0 remains accessible. No MMS claim or active RC service test.')
 else:
  assert b'Read back [FROM BATCH]' in log and b'Read back [PRICE $5]' in log
  assert b'MMS gateway and BCPB' in log and b'17 bytes free in common RAM' not in log
  assert b'Lifetime armed' in log and b'Lifetime passed' in log
  assert log.count(b'MMS active')==1 and log.count(b'MMS declined')==1
  assert log.count(b'QC PASS')==7 and log.count(b'PHASE PASS')==1
  assert log.count(f'Free bytes {free:08X}h'.encode())==4
  print('PASS: active cpmsim, free bytes',free)
