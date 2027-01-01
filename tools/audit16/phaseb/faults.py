"""Disposable emulator-only one-bit fault at CRC input, never written to disk."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys,json,os,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import probe
from check_banked_cpx import Terminal,ide_header
src,build,*rom=map(lambda x:Path(x).resolve(),sys.argv[1:])
name='romwbw' if rom else 'cpmsim'
reg='cpu_z80.R1.br.A' if rom else 'A'
de='cpu_z80.R1.wr.DE' if rom else '(256*D+E)'
probe.body+=f"""
 static int attempt,injected;
 if(b0 && pos==0x25e7) {{FILE *ready=fopen("armed","r");if(ready){{fclose(ready);attempt++; injected=0;}}}}
 if(b0 && pos==0x3c49 && !injected && ((attempt==1 && {de}==0x4b01) ||
    (attempt==2 && {de}==atoi(getenv("AUDIT_WINDOW"))+1))) {{
    {reg}^=1;injected=1;
    FILE *out=fopen("faults","a");fprintf(out,"%d\\n",attempt);fclose(out);
 }}
"""
def run(w,sim,k):
 key=name+'-'+str(k)
 meta=json.loads((build/'profiles/base-out'/key/'new.json').read_text())
 os.environ['AUDIT_WINDOW']=str(meta['symbols']['gates']['WINDOW'])
 disk=(build/'composed/base'/key/'drivers.img').read_bytes()
 if rom:
  (w/'session.ide').write_bytes(ide_header(disk)+disk)
  cmd=[str(sim),'-b','-8','-c','-R','-f','-r',str(rom[0]),'-i','session.ide']
 else:
  os.environ['CCP_CYCLES']=str(w/'cycles')
  (w/'disks/images').mkdir(parents=True)
  (w/'disks/drivea.dsk').write_bytes(disk)
  cmd=[str(sim)]
 t=Terminal(sim,w,command=cmd)
 prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
 try:
  if rom:
   t.expect(r'Boot \[H=Help\]:',180)
   time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
  t.expect(prompt,180)
  (w/"armed").touch()
  for command,expect in [('big','READ ERROR'),('big','READ ERROR'),('big','FD00h verified' if k==63 else '62 KiB COM passed'),('over','FILE WILL NOT FIT'),('dir /ver','Resident RCP'),('echo recovered','recovered')]:
   i=t.cursor;t.type_command(command);t.expect(prompt,180)
   reply=t.data[i:t.cursor].decode('latin1').split('\n',1)[-1].strip().split('A0 [ROOT]>')[0].strip()
   print(key,command,repr(reply),flush=True)
   assert expect in reply and 'BAD INT' not in t.data.decode('latin1').upper()
  assert (w/'faults').read_text().split()==['1','2']
 finally:t.close()
with TemporaryDirectory(dir='/tmp') as w:
 sim=probe.build(bool(rom),src,Path(w))
 for k in (63,62):
  with TemporaryDirectory(dir='/tmp') as t:run(Path(t),sim,k)
