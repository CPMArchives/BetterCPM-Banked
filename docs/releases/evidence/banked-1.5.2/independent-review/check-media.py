from pathlib import Path as P
from binascii import crc_hqx
from hashlib import sha256
import base64,gzip,json,re,itertools
q=P('../Banked152qa')
r=P('docs/releases/evidence/banked-1.5.2/runtime')
assert __debug__
for kit in sorted((q/'packages').glob('*Slices*')):
 html=(kit/'Install-Banked.html').read_bytes()
 copies=[gzip.decompress(base64.b64decode(x)) for x in re.findall(rb'H4sI[A-Za-z0-9+/=]{1000,}',html)]
 assert len(copies)==2
 for geometry in ('hd1k','hd512'):
  image=(kit/(geometry+'_banked.img')).read_bytes()
  assert image in copies
  modern=geometry=='hd1k'
  start,size=(16384,32768) if modern else (131072,16384)
  pak=(kit/geometry/'BANKED.PAK').read_bytes()
  com=(kit/geometry/'INSTALL.COM').read_bytes()
  assert len(pak)%4096==0
  checksums=b''.join(crc_hqx(pak[i:i+4096],65535).to_bytes(2,'little') for i in range(0,len(pak),4096))
  assert checksums in com
  cursor=0
  for pos in range(start+(128 if modern else 0),start+size,32):
   if image[pos]==229:continue
   for j in range(pos+16,pos+32,2):
    ix=int.from_bytes(image[j:j+2],'little')
    if not ix:continue
    block=start+4096*ix
    assert pak[cursor:cursor+4096]==image[block:block+4096]
    cursor+=4096
  assert pak[cursor:]==(image[131072:262144]+image[:16384] if modern else image[:131072])
  print(kit.name,geometry,len(pak)//4096,'blocks and CRCs match browser and disk')
rows=lambda name:[json.loads(s) for s in (r/(name+'.jsonl')).read_text().splitlines()]
cases=rows('native')
assert all(x['status']=='PASS' for x in cases)
assert sorted(x['case'] for x in cases)==sorted('-'.join([g+m,h,v]) for g,m,h,v in itertools.product(['hd1k','hd512'],['','-MMS'],['stock','62','63'],['fresh','upgrade']))
print(len(cases),'distinct native cases')
cat=json.loads(P('packaging/banked-1.5.2/qualified-images.json').read_text())
drivers={x['profile']:x['sha256'] for x in cat if x['image']=='drivers.img'}
shell=rows('shell')
assert len(shell)==24 and {(s['profile'],s['count']) for s in shell}==set(itertools.product(drivers,[0,8,255]))
for s in shell:
 assert s['image_sha256']==drivers[s['profile']] and s['application_canary']=='unchanged' and s['return_location']=='A4'
print(len(shell),'shell cases matched')
inputs=overlays=queues=0
for path in sorted((r/'corrected-input').glob('*.jsonl')):
 for x in rows('corrected-input/'+path.stem):
  if path.stem.startswith('queues'):
   assert x['queue_absent'] and x['return_location']=='A4'
   queues+=1
   continue
  inputs+=1
  prof,machine=x['profile'].split('/')
  mode,k={'factory-mms':('base',63),'factory-63':('plain',63),'63-tcap':('tc',63),'62-basic':('base',62),'factory-62':('base',62)}[prof]
  assert drivers[f'{mode}/{machine}-{k}']==x['sha256']
  assert all(x[key].strip().startswith('A4') for key in ('return','next'))
  snapshots=x.get('trace',[])
  for t in snapshots:
   _,_,overlay,guards=t.split()
   assert len(overlay)==1024 and len(guards)==12 and guards==snapshots[0].split()[3]
   diff={i for i,(a,b) in enumerate(zip(bytes.fromhex(overlay),bytes.fromhex(snapshots[0].split()[2]))) if a!=b}
   assert not diff or (diff=={0x122} and x['mode']=='s' and bytes.fromhex(overlay)[0x122]==0)
   overlays+=1
assert (inputs,overlays,queues)==(73,230,8)
print(inputs,'inputs',overlays,'overlay and adjacent guard pairs',queues,'queues')
for row in json.loads((q/'preview/browser.json').read_text()):
 start=row['startup']
 platform='RomWBW' if row['profile']=='rom' else 'cpmsim'
 assert start.index('BetterCP/M Banked 1.5.2 '+platform)<start.index('A0:INFO')<start.index('Banked 1.5.2   A0: system')
 for cmd,line in row['checks'].items():
  assert line.startswith('BetterCP/M Banked 1.5.2') and (cmd=='VER' or ('HBIOS' if cmd=='STAT MEM' and platform=='RomWBW' else platform) in line),(cmd,line)
print('PASS')
