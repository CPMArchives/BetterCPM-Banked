"""Run from the staged integrated directory with run.py at the PR revision."""
from pathlib import Path
source=(Path(__file__).parent/'rawcheck.py').read_text()
def patch(old,new):
    global source
    assert source.count(old)==1
    source=source.replace(old,new)
patch("from credit import Managed,Paste", """patterns={}
for j in range(2):
    # Different fill in every 128-byte record, including embedded EOF.
    patterns['src%d.bin'%j]=b''.join(hashlib.sha256(bytes([j,i])).digest()*4 for i in range(137))
for n,block in patterns.items():put(n,block)
put('edge.zex',b'X'*128)
from credit import Managed,Paste""")
patch("        suite('live')","""        test('config /assoc zex c big','Association saved')
        for j in range(2):
            test('dripip out%d.bin=src%d.bin[o]'%(j,j))
            test('edge.zex','PASS 64512 through FCFFh' if mms else '62 KiB COM passed')
            test('get note.txt','LOADED')
            test('ver /v','BetterCP/M Banked')
            test('left','PASS')
        test('config /assoc zex -','Association')
        test('dripip again.bin=out0.bin[o]')
        test('left','PASS')
        suite('live')""")
patch("print('MEDIA VERIFIED')","""for name,block in patterns.items():
    for target in [name,name.replace('src','out')]+(['again.bin'] if name=='src0.bin' else []):
        cpm('cpmcp','after.img','0:'+target,'back-'+target)
        data=(w/('back-'+target)).read_bytes()
        assert data==block,(target,len(data),len(block))
        print('VERIFIED',target,len(data),hashlib.sha256(data).hexdigest())
print('STORAGE VERIFIED')""")
exec(compile(source,'driver-storage','exec'))
