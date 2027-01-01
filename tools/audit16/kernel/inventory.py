"""Cross-check the 1.5 Phase A build and expand the architectural register."""
import csv,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
from romwbw_media import DISKDEFS
if not __debug__:raise SystemExit('Assertions required')
root,dest=map(lambda p:Path(p).resolve(),sys.argv[1:])
dest.mkdir(parents=True,exist_ok=True)
maps=json.loads(Path('docs/engineering/evidence/ccp16-audit/maps.json').read_text())
owners={}
for line in Path(__file__).with_name('owners.txt').read_text().splitlines():
 if line.startswith('#'):continue
 names,*review=line.split('|')
 assert len(review)==5
 for name in names.split():
  assert name not in owners,name
  owners[name]=review
assert set(owners)==set.union(*(set(x['component_manifest']) for x in maps.values()))
def table(name,fields,rows):
 with (dest/(name+'.csv')).open('w',newline='') as stream:
  writer=csv.writer(stream,lineterminator='\n')
  writer.writerow(fields.split())
  for row in rows:
   assert len(row)==len(fields.split())
   writer.writerow(row)
def hx(x):
 return '' if x is None else f'{x:04X}'
components=[];layout=[];media=[];summary=[]
for key,ref in sorted(maps.items()):
 mode,profile=key.split('/')
 build=root/'profiles'/(mode+'-out')/profile
 report=json.loads((build/'new.json').read_text())
 assert report['components']==ref['component_manifest'] and report['memory']==ref['ram']
 assert report['rsx']['slots']==7 and ref['mms_code_bytes']<=512
 assert report['common']-256==int(profile[-2:])*1024
 assert set(ref['images'])=={p.name for p in (root/'composed'/key).glob('*.img')}
 for name,h in ref['images'].items():
  img=root/'composed'/key/name
  assert hashlib.sha256(img.read_bytes()).hexdigest()==h
 disk_bytes=(root/'composed'/key/'drivers.img').read_bytes()
 def part(name):
  c=report['components'][name]
  start=32768+c['offset']
  return disk_bytes[start:start+c['size']]
 console=part('console')
 line=int.from_bytes(console[25:27],'little')-0x4c00
 assert console[24]==195 and 0<line<len(console)
 assert bytes.fromhex('32ff1c') in console[line:line+48]
 assert bytes.fromhex('11ff1c0e0a') in console[line:line+48]
 for unit,entry in [('launch','cd0049'),('console','cd0349'),('files','cd0649')]:
  assert bytes.fromhex(entry) in part(unit),(key,unit)
 assert part('assoc-overlay')[:9]==bytes.fromhex('c3091cc3b21cc3511d')
 assert bytes.fromhex('cd031c') in part('astub') and bytes.fromhex('c3061c') in part('astub')
 with tempfile.TemporaryDirectory() as td:
  Path(td,'diskdefs').write_text(DISKDEFS)
  disk=root/'composed'/key/'drivers.img'
  files=subprocess.check_output(['cpmls','-T','raw','-f','bettercpm-romwbw','-l',disk],cwd=td,text=True)
  user=None
  for line in files.splitlines():
   if line.endswith(':'):user=int(line[:-1])
   elif line.startswith('-'):
    _,length,*_,name=line.split()
    assert user is not None
    media.append([key,user,name,int(length)])
  assert any(x[0]==key and x[2]=='rcp.cpx' for x in media)
 for name,c in sorted(report['components'].items()):
  loc,caller,requires,life,proposed=owners[name]
  if name=='mms-fixed':loc+=' (%d code bytes)'%ref['mms_code_bytes']
  if name=="var-file":loc+=" at "+("A000h" if profile=="romwbw-63" else "C000h")
  if name=='cpx-overlay':loc+=' at '+('9000h' if profile=='cpmsim-63' else '8000h')
  components.append([key,name,c['offset'],hx(c.get('address')),hx(c.get('resident')),c['size'],c['capacity'],c.get('code_bytes',''),loc,caller,requires,life,proposed])
 for bank,lo,hi,name in ref['slot_writes']:
  layout.append([key,'CCP link write',bank,hx(lo),hx(hi),hi-lo,name])
 for kind,entries in [('Bank 2 reservation',ref['b2_reservations']),('CCP workspace envelope',ref['b2_envelopes'])]:
  for lo,hi,name in entries:layout.append([key,kind,2,hx(lo),hx(hi),hi-lo,name])
 for lo,n,name in ref['session']:layout.append([key,'session',0,hx(lo),hx(lo+n),n,name])
 for role,base,top in [('BDOS','UB_STACK','UB_STKTOP'),('CCP','CCP_STACK','CCP_STKTOP')]:
  syms=report['symbols'][role.lower()]
  lo,hi=syms[base],syms[top]
  layout.append([key,'stack',0,hx(lo),hx(hi),hi-lo,role])
 g=report['symbols']['gates']
 for name,start,end in [('os','OSBASE','OSEND'),('provider','PROVBASE','PROVEND')]:
  assert g[end]-g[start]==report['components'][name]['size']
 summary.append([key,len(ref['images']),len(report['components']),report['common']-256,hx(report['common']),report['split'],ref['mms_code_bytes'],report['rsx']['slots'],sum(z-a for bank,a,z,_ in ref['slot_writes'] if bank==2),*ref['unassigned_total_largest']])
assert len(summary)==8 and sum(q[1] for q in summary)==20
table('inventory','profile component offset_decimal manifest_hex resident_override_hex image_bytes slot_limit_bytes code_bytes_if_declared placement caller dependencies lifetime proposed_owner_and_action',components)
table('regions','profile category bank start_hex end_exclusive_hex bytes role',layout)
table('media','profile user filename directory_bytes',media)
table('profiles','profile images parts tpa_bytes gate_hex split_bytes mms_code_bytes rsx_slots b2_ccp_link_bytes b2_unassigned_sum b2_largest_gap',summary)
print(len(owners),'component names',len(components),'placements',len(layout),'region details',len(media),'files')
