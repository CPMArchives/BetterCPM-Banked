"""Reuse Phase B checks with kernel addresses and the same test oracle."""
from pathlib import Path
import sys,subprocess
d=Path(__file__).resolve().parent
mode=sys.argv.pop(1)
def adapt(name,changes):
 s=(d/name).read_text()
 for a,b in changes:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 return s
if mode=='equiv':
 src,obj,w=map(Path,sys.argv[1:])
 code=adapt('equiv.c',[('start+10','0x7ab6'),('n?n:256','n'),('start=shared?0x3c3f:0x2636','start=0x1199'),('32768+227*128+start-0x1e00','32640+start'),('fclose(f);','fseek(f,4096+694,SEEK_SET);assert(fread(ram+0x7ab6,1,34,f)==34);fclose(f);')])
 (w/'kernel.c').write_text(code)
 subprocess.run(['cc','-O3','-I'+str(src/'libz80'),w/'kernel.c',obj,'-o',w/'check'],check=True)
 for machine in ('cpmsim','romwbw'):
  print(machine,flush=True)
  subprocess.run([w/'check',w/'trial/composed/base'/(machine+'-63')/'drivers.img','unified'],check=True)
elif mode=='faults':
 sys.path.insert(0,str(d.parent))
 import probe
 exec(adapt('faults.py',[('0x3c49','0x7ab6')]))
elif mode=='results':
 exec(adapt('results.py',[("('control','fast','unified','quick-control','quick-unified')","('trial','quick-trial','once')"),("trial.startswith('quick')","trial!='trial'"),("['control','fast','unified'] if code=='cp' else ['control','no','fast','unified']","['control','trial']"),("if trial=='unified'","if trial=='trial'")]))
elif mode=='images':
 exec(adapt('images.py',[("('fast','unified')","('trial',)"),("['cpx-gate'","['reader','cpx-gate'"),('entry=0x2636 if variant==\'fast\' else 0x3c3f','assert data[4790:4824]==(folder/"fold.bin").read_bytes() and data[4824:4864]==bytes(40)'),('    assert bytes([205])','    entry=0x1199 if m.startswith("cpmsim") or n=="cpx-gate" else 0x11a4\n    assert bytes([205])'),("if variant=='unified':assert bytes.fromhex('cd493c')","assert bytes.fromhex('cdb67a')"),('len(images)==40','len(images)==20')]))
else:raise ValueError(mode)
