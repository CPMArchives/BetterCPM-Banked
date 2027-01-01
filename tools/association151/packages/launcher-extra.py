"""Extended ordinary launcher operations after launcher.py. Workspace argument."""
from pathlib import Path
import sys,os,subprocess,json,hashlib
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
import target
from test_romwbw_system import Terminal
out=root/('launcher-tests'+target.suffix+'-v4');kit=out/'kit'
prompt=r'\rA\d+[^\r\n]*>  \rA\d+[^\r\n]*> '
(kit/'state/default-profile').unlink()
for args in ([],['63','--create','QUALTEST'],['63','--write','QUALTEST.DSK']):
 t=Terminal(kit/'Start.command',kit,command=['/bin/sh',str(kit/'Start.command')]+args)
 try:
  t.expect('cpmsim: ordinary 63K',30);t.expect(prompt,90)
  locked=subprocess.run(['/bin/sh',str(kit/'Start.command'),'63'],cwd=kit,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
  assert locked.returncode!=0 and b'Close the running Banked session first' in locked.stdout
  t.type_command('ver');t.expect(target.version_pattern,30);t.expect(prompt,30)
 finally:t.close();(out/('extra-'+str(len(args))+('-create' if '--create' in args else '')+'.terminal')).write_bytes(t.data)
assert (kit/'state/default-profile').read_text().strip()=='63'
assert (kit/'state/63/disks/images/QUALTEST.DSK').read_bytes()==b'\xe5'*(77*26*128)
r=json.loads((out/'results.json').read_text());r.update(existing_63_default_preserved=True,create_write_ordinary_image='PASS',session_lock='PASS');(out/'results.json').write_text(json.dumps(r,indent=2)+'\n')
print('LAUNCHER EXTENDED CHECKS PASSED')
