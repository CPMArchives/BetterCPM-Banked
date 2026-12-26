from pathlib import Path
p=Path("gen.py")
s=p.read_text()
i=s.index(" assert 2048+len(data)")
p.write_text(s[:i]+''' assert not rc and len(data)<=0x740
 prep,_=asm('prep',values({k:g[k] for k in ['STACK','BURST','SOURCE','TARGET']})+values(constants)+origin(0xf40)+Path('prep.mac').read_text(),0xf40)
 data=data.ljust(0x740,b'\\0')+prep
'''+s[i:])
