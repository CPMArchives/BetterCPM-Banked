"""From tools/studies give snapshot, control, two stress and two full prefixes."""
from pathlib import Path
from hashlib import sha256
import sys,re

assert __debug__
snap,ctrl,short,long,trial,bound=sys.argv[1:]
for v in ('cp','rc'):
 cp=v=='cp'
 def folder(prefix):return Path(f'integrate-{prefix}-{v}-single-fit')/v
 def file(prefix,suffix):return folder(prefix)/('boot-study-'+v+'63.'+suffix)
 def trace(prefix):
  return [tuple(map(int,l.split()[:4])) for l in file(prefix,'trace').read_text().splitlines()]
 def log(prefix):return file(prefix,'log').read_bytes()
 a=(folder(snap)/'state.bin').read_bytes()
 target=0xfe90 if cp else 0xfd9a
 gate=0xffef if cp else 0xfd8c
 assert a[773:776]==bytes.fromhex('c300fd')
 assert a[:3]==bytes([195])+target.to_bytes(2,'little')
 assert a[gate-0xfd00:gate-0xfd00+6]==bytes.fromhex('f33e03d315e9' if cp else 'f33e3cd378e9')
 print(v,'0005',a[773:776].hex(),'FD00',a[:3].hex(),'stub',hex(gate))
 control=[r for r in trace(ctrl) if 206<=r[0]<=209]
 assert [x[0] for x in control]==([206,207,209] if cp else [206,207,208,209])
 assert control[1][2:]==(0,0) and control[-1][3]>0
 print('control: marker, T-states, reads, writes',control)
 for name,full,stress,cost in [('alias',trial,short,37),('bound',bound,long,43)]:
  t=[r for r in trace(stress) if 206<=r[0]<=208]
  assert [r[0] for r in t]==[206,207]*256+[208]
  assert len(set(t[1:-1:2]))==1 and len(set(t[2:-1:2]))==1
  assert b'PASS 64512 through FCFFh' in log(stress)
  print(name,'256 repetitions, markers 206/207 after first setup',t[2],t[1])
  src=folder(full)/'resident.mac'
  assert src.read_bytes()==(folder(stress)/'resident.mac').read_bytes()
  print('resident source SHA256',sha256(src.read_bytes()).hexdigest())
  listing=file(full,'resident.lst').read_text()
  end=int(re.search(r'^([0-9a-f]{4}) .* TEMPLATE:',listing,re.M)[1],16)+(106 if cp else 98)
  assert end==(0x131e if cp else 0x133f)+cost
  print('resident end exclusive',hex(end),'bytes left',(0x13b8 if cp else 0x1400)-end)
  assert (folder(full)/'fdf.bin').read_bytes()[412:]==bytes([165])*100
  data=log(full)
  for msg,n in [(b'IDS PASS',20),(b'ROW PASS',6),(b'Both lines returned.',4),
                (b'FDF PASS',4),(b'PASS 64512 through FCFFh',4),(b'MMS PASS',6)]:
   assert data.count(msg)==n
  assert not any(m in data for m in (b'MMS FAIL',b'FDF FAIL',b'IDS FAIL',b'ROW FAIL'))
  print('recovery intervals',[r for r in trace(full) if r[0]==241])
  print('PASS',v,name)
