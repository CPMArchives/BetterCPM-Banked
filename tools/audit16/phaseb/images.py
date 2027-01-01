"""Check all comparison images against the 1.5 control and record the changed components."""
from pathlib import Path
import hashlib,json,sys
from banked_ccp_media import START,SLOT
from binascii import crc_hqx
lab,out=map(Path,sys.argv[1:])
maps=json.loads(Path('docs/engineering/evidence/ccp16-audit/maps.json').read_text())
images={}
for variant in ('fast','unified'):
 for profile,reference in maps.items():
  mode,m=profile.split('/')
  folder=lab/variant/'profiles'/(mode+'-out')/m
  linked=json.loads((folder/'new.json').read_text())
  for field in ('memory','rsx','session'):
   assert reference[{'memory':'ram'}.get(field,field)]==linked[field]
  assert linked['common']==(0xf900 if m.endswith('62') else 0xfd00)
  original=reference['component_manifest']
  changed=[]
  for n,v in linked['components'].items():
   if original[n]!=v:changed.append(n)
  assert set(changed)<=set(['cpx-gate','system','console','cpx-overlay','map-id','saved-map-record','boot','recovery','installation','startup']),changed
  for name in reference['images']:
   data=(lab/variant/'composed'/profile/name).read_bytes()
   slot=data[START:START+SLOT]
   assert crc_hqx(slot,65535)==0
   overlay=data[0x11e00:0x12600]
   assert crc_hqx(overlay,65535)==0
   entry=0x2636 if variant=='fast' else 0x3c3f
   for n in ['console','system','cpx-gate']:
    v=linked['components'][n];i=32768+v['offset']
    assert bytes([205])+entry.to_bytes(2,'little') in data[i:i+v['size']]
   if variant=='unified':assert bytes.fromhex('cd493c') in overlay
   if 'mms-fixed' in original:
    assert hashlib.sha256(data[0xd580:0xd780]).hexdigest()==original['mms-fixed']['sha256']
   images[variant+'/'+profile+'/'+name]=dict(sha256=hashlib.sha256(data).hexdigest(),changed=changed,overlay_end=overlay.rfind(b'BCPB-CPX-ABI-1.0')+16)
assert len(images)==40
(out/'images.json').write_text(json.dumps(images,indent=1)+'\n')
print(len(images),'images')
