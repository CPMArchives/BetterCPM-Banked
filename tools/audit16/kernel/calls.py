"""Observe instruction addresses between markers on a disposable disk."""
from pathlib import Path
import json,sys,subprocess,os,time,tempfile,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import probe
from check_banked_cpx import Terminal,ide_header,DISKDEFS
from check_banked_calls import assemble
src,root,*rom=map(lambda x:Path(x).resolve(),sys.argv[1:])
machine='romwbw' if rom else 'cpmsim'
calls=['version','print','line','dma','open','read','close','bios-status','drive','user']
probe.body+="""
static unsigned phase;
static unsigned char seen[2][32768];
if (!b0 && !b2 && pos==0x103 && (count>>8)==0xa5) {
 if(phase){
  FILE *out=fopen("private.log","a");
  fprintf(out,"%u",phase);
  for (int bank=0;bank<2;bank++)for(int i=0;i<32768;i++)if(seen[bank][i]){
    fprintf(out," %u",i+bank*32768); seen[bank][i]=0;
  }
  fprintf(out,"\\n");fclose(out);
 }
 phase=count&255;
}
if(phase && pos<32768 && (b0 || b2)) seen[b2?1:0][pos]=1;
"""
def spans(points):
 result=[]
 for x in points:
  if result and result[-1][1]==x: result[-1][1]+=1
  else: result.append([x,x+1])
 return result
def run(sim,w,mode,k):
 name=mode+'/'+machine+'-'+str(k)
 disk=(root/name/'drivers.img').read_bytes()
 (w/'disk').write_bytes(disk)
 (w/'diskdefs').write_text(DISKDEFS)
 payload,syms=assemble(w,'z80asm','contract',Path(__file__).with_name('contract.mac').read_text(),0x100)
 assert syms['MARK']==0x103 and payload[0]==195
 subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk','contract.bin','0:CONTRACT.COM'],cwd=w,check=True)
 data=(w/'disk').read_bytes()
 cmd=[str(sim)]
 if rom:
  (w/'session.ide').write_bytes(ide_header(data)+data)
  cmd+=['-b','-8','-c','-R','-f','-r',str(rom[0]),'-i','session.ide']
 else:
  os.environ['CCP_CYCLES']=str(w/'counter.log')
  (w/'disks/images').mkdir(parents=True)
  (w/'disks/drivea.dsk').write_bytes(data)
 t=Terminal(sim,w,command=cmd)
 prompt=r'\rA0[^\r\n]*>  \rA0 [^\r\n]*> '
 try:
  if rom:
   t.expect(r'Boot \[H=Help\]:',180)
   time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
  t.expect(prompt,300)
  t.type_command('contract');t.expect('LINE>',180)
  for ch in 'ok':
   os.write(t.master,ch.encode());t.expect(ch,40)
  os.write(t.master,b'\r');t.expect('CONTRACT PASS',180);t.expect(prompt,180)
  rows=(w/'private.log').read_text().splitlines()
  assert len(rows)==len(calls)
  trace={}
  for i,line in enumerate(rows,1):
   num,*pcs=map(int,line.split())
   assert num==i and pcs and pcs[0]<32768
   trace[calls[i-1]]=[spans([x for x in pcs if x<32768]),spans([x-32768 for x in pcs if x>=32768])]
  print(json.dumps(dict(profile=name,image=hashlib.sha256(disk).hexdigest(),trace=trace),separators=(',',':')),flush=True)
 finally:t.close()
with tempfile.TemporaryDirectory(dir='/tmp') as temp:
 sim=probe.build(bool(rom),src,Path(temp))
 for mode,k in [('base',63),('base',62),('plain',63),('tc',63)]:
  with tempfile.TemporaryDirectory(dir='/tmp') as td:run(sim,Path(td),mode,k)
