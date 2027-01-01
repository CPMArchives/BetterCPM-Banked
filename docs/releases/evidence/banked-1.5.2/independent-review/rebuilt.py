from pathlib import Path as P
from hashlib import sha256
from binascii import crc_hqx
import json,subprocess
assert __debug__
q=P('../Banked152qa')
e=P('docs/releases/evidence/banked-1.5.2')
rev='1ecec959d5ec92bd44ffeb64607a83029c8b5fbd'
def digest(b):return sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
assert subprocess.check_output(['git','-C',q/'source','rev-parse','HEAD']).decode().strip()==rev
assert not subprocess.check_output(['git','-C',q/'source','status','--porcelain'])
sources=read(e/'source-sha256.json')
for path,h in sources.items():
 assert digest(subprocess.check_output(['git','show',rev+':'+path]))==h==digest(P(path).read_bytes())
print(len(sources),'source hashes matched pinned and reviewed revisions')
new=q/'reviewer-build'
catalog=read(e/'package-provenance.json')['composed_images']
assert len(catalog)==20 and set(catalog)=={str(x.relative_to(new/'composed')) for x in (new/'composed').rglob('*.img')}
for name,h in sorted(catalog.items()):
 mode,platform,img=name.split('/')
 data=(new/'composed'/name).read_bytes()
 assert digest(data)==h
 old=(q/'packages'/('BetterCPM-Banked-1.5.2-'+('cpmsim' if 'cpmsim' in platform else 'Slices'))/'drivers')
 label='62-basic' if '62' in platform else {'tc':'63-tcap','base':'63-basic','plain':'63-plain'}[mode]
 assert data==(old/label/('' if img=='complete.img' else 'providers')/img).read_bytes()
 start=64*512+227*128
 ccp=data[start:start+68*128]
 assert crc_hqx(ccp,65535)==0
 assert ccp[0x65c:0x75d]==bytes(257) and ccp[0x760]==195
 meta=read(new/'profiles'/(mode+'-out')/platform/'new.json')
 assert meta['common']==int(platform[-2:])*1024+256
 assert meta['rsx']['limit']-meta['rsx']['directory']==7*264
 print(name,h)
files=sorted(x.name for x in (q/'verified').iterdir())
assert len(files)==8 and files==sorted(x.name for x in (q/'reviewer-packages').iterdir())
for f in files:
 data=(q/'reviewer-packages'/f).read_bytes()
 assert data==(q/'verified'/f).read_bytes()==(q/'replay-zips'/f).read_bytes()
 print(f,digest(data))
print('PASS')
