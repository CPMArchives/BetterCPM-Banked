"""Reassemble every profile and audit owned storage and installed checksums."""
import os,sys,json,hashlib,subprocess,tempfile,contextlib,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ccp15'))
from integrate import link
from check_banked_calls import assemble
from banked_ccp_media import START,SLOT
from banked_mms import module
from check_banked_cpx import DISKDEFS
from binascii import crc_hqx
if not __debug__:raise SystemExit('Enable Python assertions')
profiles,media,released=map(lambda p:Path(p).resolve(),sys.argv[1:4])
os.environ['BCPM_DIRECT']='1'
rows=[]
for mode in ('base','plain','tc'):
 for machine in ('cpmsim','romwbw'):
  for k in ([62,63] if mode=='base' else [63]):
   key=f'{machine}-{k}';p=profiles/(mode+'-out')/key
   meta=json.loads((p/'new.json').read_text())
   assert meta['common']==k*1024+256
   assert meta['rsx']['limit']-meta['rsx']['directory']==7*264
   source=(p/'tree/ccp.expanded.mac').read_text()
   staged=(p/'tree/src/banked/console.mac').read_text()
   assert 'LINEBUF EQU 0245CH' in staged
   assert 'JP 02560H' in (p/'tree/src/banked/session.inc').read_text()
   assert 'PENDING=0x255d' in (p/'tree/tools/banked_shells.py').read_text()
   original_key='factory-62' if k==62 and machine=='cpmsim' else '62-basic' if k==62 else '63-tcap' if mode=='tc' else 'factory-63' if mode=='plain' else 'factory-mms'
   original=(released/original_key/machine/'drivers.img').read_bytes()
   with tempfile.TemporaryDirectory() as td:
    w=Path(td);old,labels=assemble(w,'z80asm','original',source,0x1e00)
    stem='B2LO' if k==62 else 'B2HI'
    with contextlib.redirect_stdout(io.StringIO()):
     ccp,b2=link(w,old,labels,source,machine=='romwbw',k==62,stem+'.SYS',True)
    def at(addr,n):return ccp[addr-0x1e00:addr-0x1e00+n]
    assert at(0x245c,257)==bytes(257)
    assert at(0x255d,3)==old[0x248d-0x1e00:0x2490-0x1e00]
    assert at(0x2560,1)==b'\xc3'
    fixup=labels['CCP_COUNT']-34+14
    assert int.from_bytes(at(fixup,2),'little')==0x255e-0x1e00
    assert crc_hqx(ccp,65535)==0 and len(b2)==8192
    assert '2A0AH' in Path('tools/ccp15/install.inc').read_text()
    (w/'diskdefs').write_text(DISKDEFS)
    for image in sorted((media/mode/key).glob('*.img')):
     raw=image.read_bytes();assert raw[START:START+SLOT]==ccp
     (w/'disk').write_bytes(raw)
     for ext in ('SYS','BAK'):
      subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk','0:'+stem+'.'+ext,'b2'],cwd=w,check=True)
      assert (w/'b2').read_bytes()==b2
     shell=meta['components']['shell-overlay'];off=32768+shell['offset'];overlay=raw[off:off+shell['size']]
     assert bytes.fromhex('e1c35d25') in overlay and bytes.fromhex('e1c38d24') not in overlay
     unchanged={}
     for component in ('common','mms-fixed'):
      if component not in meta['components']:continue
      c=meta['components'][component];start=32768+c['offset'];size=c['size']
      assert raw[start:start+size]==original[start:start+size],(mode,key,component)
      if component=='mms-fixed':
       resident=module(w,'mms' if machine=='romwbw' else 'fixed',0x5600,rc=machine=='romwbw')[0]
       assert len(resident)<=512 and raw[start:start+512]==resident.ljust(512,b'Z')
      unchanged[component]=dict(size=size,sha256=hashlib.sha256(raw[start:start+size]).hexdigest())
      if component=='mms-fixed':unchanged[component]['resident_bytes']=len(resident)
     rows.append(dict(profile=mode+'/'+key,image=image.name,sha256=hashlib.sha256(raw).hexdigest(),unchanged=unchanged,rsx_admissions=7,tpa_kib=k))
print(json.dumps(rows,indent=2))
