"""PYTHONPATH=tools:tools/ccp15 python3 -B tools/audit16/ledger.py BUILD OUTPUT"""
import json,sys,os,hashlib,subprocess,contextlib,io
from tempfile import TemporaryDirectory
from pathlib import Path
import integrate
from banked_mms import module
from check_banked_cpx import DISKDEFS
from banked_ccp_media import START,SLOT
root,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True,parents=True)
os.environ['BCPM_DIRECT']='1'
manifest=json.load(open('docs/engineering/evidence/2026-12-30-ccp15-correction/images.json'))
def gaps(entries,end):
 pos=0;holes=[]
 for a,b,title in sorted(entries):
  assert pos<=a<b<=end,(pos,a,b,title)
  if a>pos:holes.append((pos,a))
  pos=b
 if pos<end:holes.append((pos,end))
 return holes
def matches(regions):
 idx={};found=[]
 for tag,data in regions.items():
  for i in range(len(data)-23):
   key=data[i:i+24]
   if len(set(key))<10: continue
   for other,j in idx.get(key,[]):
    src=regions[other]
    if i*j and src[j-1]==data[i-1]:continue
    n=24
    while i+n<len(data) and j+n<len(src) and data[i+n]==src[j+n]:n+=1
    if tag==other and i-j<n:continue
    found.append((n,other,j,tag,i))
   idx.setdefault(key,[]).append((tag,i))
 return sorted(found,reverse=True)
def profile(w,mode,m,k):
 rc=m=='romwbw';low=k==62
 key=mode+'/'+m+'-'+str(k)
 tree=root/'profiles'/(mode+'-out')/(m+'-'+str(k))
 meta=json.loads((tree/'new.json').read_text())
 src=(tree/'tree/ccp.expanded.mac').read_text()
 old,b=integrate.assemble(w,'z80asm','original',src,0x1e00)
 name='B2LO.SYS' if low else 'B2HI.SYS'
 writes=[];tags={};ranges=[];sym={}
 def trace(f,e,v):
  if e!='return' or f.f_globals.get('__name__')!='integrate':return
  x=f.f_locals
  if f.f_code.co_name=='asm' and v:
   tags[(x['start'],v[0])]=x['tag']
   if x['tag'] in ('blocks','loop','variables','check','gates','keygate'):sym[x['tag']]=v[1]
  if f.f_code.co_name=='put' and 'stop' in x:
   a=x['addr'];writes.append([x['bank'],a,x['stop'],tags.get((a,bytes(x['data'])),'patch/data')])
  if f.f_code.co_name=='link':ranges.extend(x['runs'])
 sys.setprofile(trace)
 try:
  with contextlib.redirect_stdout(io.StringIO()):slot,seg=integrate.link(w,old,b,src,rc,low,name,True)
 finally:sys.setprofile(None)
 assert (sym['blocks']['GET0START'],sym['blocks']['PUT0START'])==(0x5108,0x5145)
 assert sum(z-a for a,z in ranges)==197
 fixed=module(w,'mms' if rc else 'fixed',0x5600,rc=rc)[0] if 'mms-fixed' in meta['components'] else b''
 hashes={}
 for image in sorted((root/'composed'/key).glob('*.img')):
  raw=image.read_bytes();digest=hashlib.sha256(raw).hexdigest()
  assert digest==manifest[key+'/'+image.name],key
  assert raw[START:START+SLOT]==slot
  (w/'disk').write_bytes(raw)
  for file in (name,name[:4]+'.BAK'):
   (w/'seg').unlink(missing_ok=True)
   subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disk','0:'+file,'seg'],cwd=w,check=True)
   assert (w/'seg').read_bytes()==seg
  if fixed:assert len(fixed)<=512 and raw[0xd580:0xd780]==fixed.ljust(512,b'Z')
  hashes[image.name]=digest
 rs=meta['rsx'];d=rs['directory'];assert rs['limit']==d+7*264
 leaf=(tree/'tree/rsx-leaf.expanded.mac').read_text()
 assert 'DB 1,4,7,10,13,32,43' in leaf and 'BACKUP  EQU 06A00H' in leaf
 spans=[(p*256,p*256+768,'service slot '+str(i+1)) for i,p in enumerate([1,4,7,10,13,32,43])]
 spans.extend([(4096,d,'engine'),(d,d+1848,'directory'),(0x2400,0x2700,'leaf and receiver'),(0x2700,0x2840,'NDR stage'),(0x2900,0x2b00,'working carrier'),(0x2e00,0x2e50,'editor stack'),(0x2e50,0x2eb0,'dispatch stack'),(0x2f80,0x2f84,'stream state'),(0x3000,0x3200,'NDR'),(0x3200,0x5200,'split CCP'),(0x5e00,0x6000,'alternate NDR'),(0x6000,0x6a00,'gateway verification plan and hash'),(0x6a00,0x713b,'RSX rollback'),(0x7300,0x7400,'service stack')])
 cap=meta['split']
 if rc and not low:
  cap=0x7400
  if mode=='tc':spans.append((0x5600,0x5d00,'TCAP alias'))
 holes=gaps(spans,cap)
 summary=[sum(z-a for a,z in holes),max(z-a for a,z in holes)]
 comps=meta['components']
 parts={n:raw[32768+x['offset']:32768+x['offset']+x['size']] for n,x in comps.items() if n not in ('ccp','boot','recovery')}
 # The packed image may contain overwritten staging sections. Hash matches only.
 valid={n:data for n,data in parts.items() if hashlib.sha256(data).hexdigest()==comps[n]['sha256']}
 valid.update(CCP0=slot,CCP2=seg)
 dup=matches(valid)
 assert old[b['V_READY']-7680:b['V_EXPAND']-7680]==slot[b['V_READY']-7680:b['V_EXPAND']-7680]
 assert set(comps)-set(valid)=={'ccp','boot','recovery'}
 assert valid['reader'][25:53]==bytes.fromhex('1a13ac673e0829300af57cee10677dee216ff13d20f00b78b120e5c9')
 assert valid['cpx-overlay'][399:427]==valid['reader'][25:53]
 assert valid['cpx-gate'].find(bytes.fromhex('cd9911'))>=0
 # Hold back full enclosing regions for dynamic operands even when the link map is sparse.
 keep=[(0x3593,0x3600,'cursor, monitor and history scratch envelope'),(0x38f8,0x38fc,'history binding'),(0x391e,0x391f,'kind'),(0x3990,0x3a90,'EPUSH 1'),(0x3b40,0x3cc0,'history envelope'),(0x3cf7,0x3df6,'line and raw'),(0x3df6,0x3ef6,'EPUSH 2'),(0x3fbd,0x4000,'variable header and mapping envelope'),(0x4eb0,0x5100,'variable transfer window')]
 sub=gaps([(0,0x3200,'below segment')]+keep+[(a,z,n) for bank,a,z,n in writes if bank==2],0x5200)
 loader=tree/'loader-budget.json'
 info=dict(mms_code_bytes=len(fixed),loader=json.loads(loader.read_text()) if loader.exists() else None,
           b2_envelopes=keep,b2_segment_unclassified=sub,linked_var={k:v for k,v in sym['variables'].items() if k in ('V_READY','V_EXPAND','V_COMMAND','CCP_WORD','V_VISIBLE')},images=hashes,ram=meta['memory'],rsx=rs,session=meta['session'],component_manifest=comps,
           slot_writes=sorted(writes),b0_patterns=ranges,b2_reservations=sorted(spans),b2_top=cap,b2_unassigned=holes,
           unassigned_total_largest=summary,matched_image_components=list(valid),exact_sequences=dup,
           labels={n:v for n,v in b.items() if n.startswith(('V_EXPAND','CCP_EDCUR','CCP_PBUF','CCP_COUNT','CLDPTR','V_OWNER','V_CAP','CCP_DATA','CCP_MCL','V_READY','V_COMMAND','CCP_WORD','CCP_PSKIP'))})
 print(key,len(hashes),summary,len(valid),len(dup),dup[:3],flush=True)
 if key=='base/romwbw-63':print(sorted(writes),info['labels'],flush=True)
 return info
with TemporaryDirectory(dir='/tmp') as t:
 w=Path(t);(w/'diskdefs').write_text(DISKDEFS)
 result={mode+'/'+m+'-'+str(k):profile(w,mode,m,k) for mode,k in [('base',63),('tc',63),('plain',63),('base',62)] for m in ['romwbw','cpmsim']}
 assert sum(len(v['images']) for v in result.values())==20
 (out/'maps.json').write_text(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n')
