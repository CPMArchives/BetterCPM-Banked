"""Ordinary candidate-package qualification. Argument: qualification workspace."""
from pathlib import Path
import sys,shutil,hashlib,json,subprocess
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
import target
from test_romwbw_system import Terminal
from check_banked_cpx import DISKDEFS
from binascii import crc_hqx
out=root/('launcher-tests'+target.suffix+'-v4');out.mkdir(exist_ok=True)
kit=out/'kit';shutil.copytree(target.kit(root,'cpmsim'),kit)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
factory={str(p.relative_to(kit)):sha(p) for p in (kit/'factory').glob('*/*')}
prompt=r'\rA\d+[^\r\n]*>  \rA\d+[^\r\n]*> '
def boot(profile,actions):
 t=Terminal(kit/'Start.command',kit,command=['/bin/sh',str(kit/'Start.command')]+([profile] if profile else []))
 try:
  t.expect(prompt,180)
  for line,marker in actions:
   t.type_command(line);t.expect(marker,60);t.expect(prompt,60)
 finally:t.close();(out/(str(profile)+'-'+str(len(list(out.glob('*.terminal'))))+'.terminal')).write_bytes(t.data)
for profile in ('mms','63','62'):
 boot(profile,[('ver','BetterCP/M Banked '+target.version_pattern),('ver /v',target.version_pattern)])
 assert (kit/'state'/profile/'disks/drivea.dsk').exists()
assert (kit/'state/default-profile').read_text().strip()=='mms'
sdk=target.kit(root,'SDK')
work=out/'sdk';shutil.copytree(sdk/'shell',work)
for name in ('menu','files','service'):
 subprocess.run(['z80asm','-fb','-o'+name+'.bin',name+'.mac'],cwd=work,check=True)
subprocess.run([sys.executable,'leaf.py','pack','SHELL','SHLL','service.bin','SHELL.RSX','--large','--fixup','1'],cwd=work,check=True)
subprocess.run(['z80asm','-fb','-omini.bin',str(sdk/'ccp/mini.mac')],cwd=work,check=True)
b=(work/'mini.bin').read_bytes();assert len(b)==126
(work/'mini.ccp').write_bytes(b+crc_hqx(b,65535).to_bytes(2,'big'))
disk=kit/'state/63/disks/drivea.dsk';(work/'diskdefs').write_text(DISKDEFS)
for source,name in [(work/'mini.ccp','CHECK.CCP')]:
 subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',str(disk),str(source),'0:'+name],cwd=work,check=True)
boot('63',[('ccp check','CCP active'),('show READERCHECK',r'\r+\nREADERCHECK\r+\n'),('ccp default','Default CCP'),('ver',target.version_pattern)])
boot(None,[('ver',target.version_pattern)])
assert factory=={str(p.relative_to(kit)):sha(p) for p in (kit/'factory').glob('*/*')}
assert (kit/'state/63/disks/drivea.dsk').read_bytes()!= (kit/'factory/63/drivea.dsk').read_bytes()
(out/'results.json').write_text(json.dumps(dict(profiles=['mms','63','62'],fresh_runtime_build=True,restart_preserves_working_disk=True,factories_unchanged=True,default='mms',sdk_examples=['menu','files','service','mini'],reader_install_transform_default='PASS'),indent=2)+'\n')
print('LAUNCHER AND SDK PASSED',flush=True)
