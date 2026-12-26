"""Run a separate catalogue, including a deliberately gapped format."""
from pathlib import Path as P
from tempfile import TemporaryDirectory
from check_banked_calls import assemble,ROOT
from fdf_format import select_fdf

d=P(__file__).resolve().parent
v=P('vectors.mac').read_text().split('CASES:')[0]+'CASES: DW IBM3740\n        DW MMF045\n'
for name,source,shift in [('IBM3740','volume-bootstrap.fdf',0),('MMF045','DISK.FDF',100)]:
 f=select_fdf(ROOT/'metadata'/source,name)
 v+=name+':\n'
 for t in (0,f.raw_tracks-1):
  for r in range(f.spt):
   slot,q=divmod(r,1<<f.size_code)
   v+='        DB '+','.join(map(str,[t,r,t,t,0,f.sector_ids[slot]+shift,128+8*f.size_code+q]))+'\n'
 v+='        DB 255\n'
with TemporaryDirectory() as tmp:
 P('vectors.bin').write_bytes(assemble(P(tmp),'z80asm','extra',v+'        END\n',256)[0])
p=P('run.py')
s=p.read_text().replace(" print('pages',",(d/'extra.inc').read_text()+" print('pages',")
s=s[:s.index('  for n in range(2):')]+'''  device='usb0' if rc else 'host'
  for name,command,result in [('mmf055','rowcheck o','ROW PASS'),('ibm3740','vectors a','IDS PASS'),('mmf045','vectors b','IDS PASS')]:
   run('cfgids /set p '+device+' '+name,'Drive changed')
   run(command,result)
  run('config /save','Drive assignments saved')
  run('cold')
  run('admtst','MMS PASS')
  run('vectors b','IDS PASS')
  run('big','PASS 64512')
  assert t.data.count(b'IDS PASS')==3 and t.data.count(b'ROW PASS')==1
  print('PASS extra',tag,flush=True)
'''+s[s.rindex(' finally:'):]
p.write_text(s)
