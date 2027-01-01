"""Reassemble the split images, compare with the unmodified profile, check ownership."""
import sys,os,json,hashlib,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import integrate
from check_banked_cpx import DISKDEFS
from banked_ccp_media import START,SLOT
base,media,dest=map(Path,sys.argv[1:])
control=json.loads(Path('docs/engineering/evidence/ccp16-audit/maps.json').read_text())
os.environ['BCPM_DIRECT']='1'
out={}
for key,row in control.items():
 mode,platform=key.split('/')
 tree=base/'profiles'/(mode+'-out')/platform
 meta=json.loads((tree/'new.json').read_text())
 assert meta['memory']==row['ram'] and meta['rsx']==row['rsx'] and meta['session']==row['session']
 low=platform.endswith('62')
 rc=platform.startswith('romwbw')
 name='B2LO.SYS' if low else 'B2HI.SYS'
 src=(tree/'tree/ccp.expanded.mac').read_text()
 with TemporaryDirectory() as tmp:
  w=Path(tmp)
  old,b=integrate.assemble(w,'z80asm','original',src,0x1e00)
  assert (b['V_READY'],b['V_HEAD'],b['V_CAP'],b['LY_PD2'])==(0x360b,0x3fbd,0x3fc9,0x72f4)
  ranges=[]
  def trace(f,e,v):
   if e=='return' and f.f_globals.get('__name__')=='integrate' and f.f_code.co_name=='put':
    x=f.f_locals
    ranges.append([x['bank'],x['addr'],x['stop']])
  sys.setprofile(trace)
  try: slot,seg=integrate.link(w,old,b,src,rc,low,name,True)
  finally:sys.setprofile(None)
  (w/'diskdefs').write_text(DISKDEFS)
  hashes={}
  for image,digest in row['images'].items():
   old=(base/'composed'/key/image).read_bytes()
   assert hashlib.sha256(old).hexdigest()==digest
   raw=(media/key/image).read_bytes()
   assert raw[START:START+SLOT]==slot
   assert raw[:START]==old[:START] and raw[START+SLOT:65536]==old[START+SLOT:65536]
   assert raw[0xd580:0xd780]==old[0xd580:0xd780]
   (w/'disk').write_bytes(raw)
   for file in (name,name[:4]+'.BAK'):
    (w/'seg').unlink(missing_ok=True)
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk','0:'+file,'seg'],cwd=w,check=True)
    assert (w/'seg').read_bytes()==seg
   hashes[image]=hashlib.sha256(raw).hexdigest()
  diffs=[]
  for bank,start,stop in ranges:
   baseline=[end for bk,addr,end,*_ in row['slot_writes'] if (bk,addr)==(bank,start)]
   if bank==2 and baseline!=[stop]:
    assert len(baseline)==1
    diffs.append([hex(start),baseline[0]-start,stop-start])
  out[key]=dict(changed_spans=diffs,net_bank2_reduction=sum(a-z for _,a,z in diffs),images=hashes,mms=row['mms_code_bytes'])
assert sum(len(x['images']) for x in out.values())==20
dest.write_text(json.dumps(out,indent=2)+'\n')
