# Run from the reviewed checkout with python3 -B
from pathlib import Path as P
import re, tarfile, gzip, json, base64, zipfile, hashlib, subprocess
q=P('../Banked152qa')
e=P('docs/releases/evidence/banked-1.5.2')
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
old='c6665f298b28b8510a033825668422a6b301165a'
new='b6c39f85506b8193b0817c85d4f8dd449e21bb57'
rev='1ecec959d5ec92bd44ffeb64607a83029c8b5fbd'
git=lambda *args:subprocess.check_output(['git',*args])
assert __debug__ and git('rev-parse','HEAD').decode().strip()==new and not git('status','--porcelain')
for a,b in ((old,rev),(rev,new)):git('merge-base','--is-ancestor',a,b)
prov=read(e/'package-provenance.json')
assert prov['source_revision']==rev and sha((q/'package-lab/RCZ80_std.rom').read_bytes())==prov['stock_rom_sha256']
assert sha((q/'released/SHA256SUMS').read_bytes())==prov['template_manifest']
catalog=lambda v:{r['profile']+'/'+r['image']:r['sha256'] for r in read(P('packaging/banked-'+v+'/qualified-images.json'))}
prev=catalog('1.5.1')
current=catalog('1.5.2')
assert current==prov['composed_images'] and len(current)==20
def getfiles(d):
 result={}
 for i in range(131072,147456,32):
  r=d[i:i+32]
  if r[0]==229:continue
  blocks=[int.from_bytes(r[j:j+2],'little') for j in range(16,32,2)]
  body=b''.join(d[131072+b*4096:135168+b*4096] for b in blocks if b)
  result[r[:12]]=result.get(r[:12],b'')+body[:128*(128*(r[12]%2)+r[15])]
 return result
seen=set()
def checkimage(a,b,key):
 assert sha(a)==prev[key] and sha(b)==current[key] and len(a)==len(b)==8519680
 if key in seen:return
 seen.add(key)
 fields=[b'1.4 cpmsim linear',b'1.5.2 cpmsim'] if 'cpmsim' in key else [b'1.4 HBIOS study',b'1.5.2 RomWBW']
 start=a.index(fields[0]); assert start<131072 and b[start:start+len(fields[0])]==fields[1].ljust(len(fields[0]))
 assert set(re.findall(rb'Banked ([0-9.]+)',b))=={b'1.5.2'}
 x,y=getfiles(a),getfiles(b)
 assert x.keys()==y.keys()
 changed=sorted(n[1:].decode().replace(' ','') for n in x if x[n]!=y[n])
 assert changed==['BANKEDTXT','INFOCOM','RCPCPX','STATCOM','VERCOM'],changed
 assert b'Banked 1.5.2 Memory map' in y[b'\0STAT    COM']
 assert b'Banked 1.5.2   A0: system' in y[b'\0INFO    COM']
 for n in [b'\0VER     COM',b'\0RCP     CPX',b'\0BANKED  TXT']:assert b'Banked 1.5.2' in y[n]
 print('image',key,'banner at',hex(start),'changed system byte offsets outside banner',[hex(i) for i,(l,r) in enumerate(zip(a[:131072],b[:131072])) if l!=r and not start<=i<start+len(fields[0])][:30])
 assert sha((q/'fixed/composed'/key).read_bytes())==sha((q/'replay/composed'/key).read_bytes())==current[key]
p=q/'preview'
live=p/'website/live'
html=(p/'build/Banked-1.5.2-Live.html').read_bytes()
for js in ['journal.js','romwbw.js','console.js','console.css']:
 data=(live/js).read_bytes()
 assert data in html
 if js!='console.js':assert data==(P('website/live')/js).read_bytes()
media=read(p/'media.json')
assert len(media)==8 and media==read(e/'runtime/live-media.json') and read(p/'browser.json')==read(e/'runtime/live-browser.json')
for filename,m in media.items():
 b=(live/filename).read_bytes()
 assert sha(b)==m['sha256'] and base64.b64encode(b) in html
 disk=gzip.decompress(b) if filename.endswith('.bin') else b.ljust(8519680,b'\xe5')
 assert sha(disk)==m['disk']==current[m['profile']+'/complete.img']
 print(filename,sha(b))
def sums(b):return {n:h for h,n in (x.split(None,1) for x in b.decode().splitlines())}
manifest=sums((e/'package-SHA256SUMS').read_bytes())
assert len(manifest)==6 and set(manifest)=={a.name for a in (q/'verified').glob('*.zip')}
for name,h in manifest.items():
 z=q/'verified'/name
 prior=q/'released'/name.replace('1.5.2','1.5.1')
 assert sha(z.read_bytes())==h==sha((q/'replay-zips'/name).read_bytes())
 assert sha(prior.read_bytes())==sums((q/'released/SHA256SUMS').read_bytes())[prior.name]
 with zipfile.ZipFile(z) as newzip,zipfile.ZipFile(prior) as oldzip:
  members=newzip.namelist()
  assert len(set(n.casefold() for n in members))==len(members)
  assert all(n.startswith(z.stem+'/') and '..' not in P(n).parts and '\\' not in n for n in members)
  files={n[len(z.stem)+1:]:newzip.read(n) for n in members if not n.endswith('/')}
  assert sums(files['SHA256SUMS'])=={n:sha(b) for n,b in files.items() if n!='SHA256SUMS'}
  assert json.loads(files['image-provenance.json'])==prov and rev.encode() in files['SOURCE.txt']
  assert files['RELEASE.md']==git('show',rev+':docs/releases/BANKED-1.5.2.md')
  changed=[]
  for n,b in files.items():
   assert b==(q/'packages'/z.stem/n).read_bytes()
   a=oldzip.read(prior.stem+'/'+n)
   if a!=b:changed.append(n)
   if n.startswith('drivers/') and n.endswith('.img'):
    mode,k={'62-basic':('base','62'),'63-basic':('base','63'),'63-plain':('plain','63'),'63-tcap':('tc','63')}[n.split('/')[1]]
    machine='cpmsim' if 'cpmsim' in name else 'romwbw'
    checkimage(a,b,mode+'/'+machine+'-'+k+'/'+P(n).name)
   if n.endswith('.ide'):assert b.endswith(files[n[:-4]+'.img'])
   if n.startswith('factory/') and n.endswith('drivea.dsk'):
    prof={'mms':'tc/cpmsim-63','63':'plain/cpmsim-63','62':'base/cpmsim-62'}[n.split('/')[1]]
    assert sha(b)==current[prof+'/complete.img']
   if n=='Banked-Boot.img':assert len(b)==16*8519680 and a[8519680:]==b[8519680:]
   if n.endswith(('.txt','.md','.html','.py','.command')) and b'1.5.1' in b and n not in ('RELEASE.md','SOURCE.txt','drivers/README.md'):print('inspect old reference',n)
  print(name,h,len(files),'members, changed',changed,flush=True)
assert seen==set(current)
idx=read(e/'runtime/log-index.json')
with tarfile.open(e/'runtime/runtime-logs.tar.gz') as t:
 assert sorted(t.getnames())==sorted(r['path'] for r in idx)
 runs=0
 for r in idx:
  n=r['path'];b=t.extractfile(n).read()
  assert sha(b)==r['retained_sha256'] and sha((q/n).read_bytes())==r['original_sha256']
  assert not re.search(rb'/(Users|home|private|tmp)/',b)
  if n.endswith('.terminal') and not n.startswith('input-fixed/'):
   assert re.search(rb'BetterCP/M Banked 1\.5\.2 (cpmsim|RomWBW).*?A0:INFO.*?Banked 1\.5\.2   A0: system',b,re.S),n
   assert set(re.findall(rb'Banked ([0-9.]+)',b))=={b'1.5.2'}
   runs+=1
 print(len(idx),'log pairs verified,',runs,'startup logs')
 assert runs==64
print('PASS')
