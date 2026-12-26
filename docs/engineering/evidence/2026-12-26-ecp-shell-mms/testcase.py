from pathlib import Path
import sys
base=Path(sys.argv[1]).resolve()
n=int(sys.argv[2])
patch=Path('shell/patch.py').read_text()
patch=patch[:patch.index('    assert bytes(c[0x168')]+"""    assert bytes(c[0x168:0x16f])==bytes.fromhex('cd091700c3c14e')
    assert c[0x1ef8]==33 and c[0x4d:0x4f]==bytes.fromhex('771f')
    manager(disk,0x8000,70528)
    path.write_bytes(disk)

"""+patch[patch.index('def manager'):]
patch=patch.replace('    b=memoryview(disk)',"""    def place(addr,code,previous=None):
        start=0x7f80+addr
        if previous is None:previous=bytes(len(code))
        assert disk[start:start+len(code)]==previous,(addr,code[:5])
        disk[start:start+len(code)]=code
    look=Path('lookup.bin').read_bytes()
    if disk[0x7f80+0x3c2:0x7f80+0x3c7]==bytes.fromhex('b7ed42281e'):
        for old,new in [('ed4bc103','ed4bc003'),('ed4bc903','ed4bc803'),('cdea04','cde904')]:
            assert look.count(bytes.fromhex(old))==1
            look=look.replace(bytes.fromhex(old),bytes.fromhex(new))
    place(0x500,look)
    place(0x580,Path('acquire.bin').read_bytes())
    hook=bytes.fromhex('c38005')+Path('copy.bin').read_bytes()
    place(0x4ec1,hook,bytes.fromhex('3005cd4f4837c9cd4048cd9024c36f1f')+bytes(len(hook)-16))
    assert disk[0x7f80+0x48fc]==0
    b=memoryview(disk)""")
Path('install.py').write_text(patch)
s=(base/'test.py').read_text()
s=s.replace("def cpm(*args):","""from install import install
install(w/'boot.img')
def cpm(*args):""")
s=s.replace("cpm('fprobe.com','0:fprobe.com')","""cpm('fprobe.com','0:fprobe.com')
for name in ['ONE.RSX','MENU.COM','FILES.COM','VIEW.COM','TOOLS.COM','EMPTY.COM','PACK.COM']:
    cpm(str(P/'shell'/name),'0:'+name)""")
s=s.replace("    test('ping','03RESOLVER>ping','OK',count=1)","""    test('rsx load one','RSX updated')
    test('pack','PACK PASS')
    names=['MENU','FILES','VIEW','TOOLS'][:DEPTH]
    saves=[f'{name} SAVED {i+1} LINE' for i,name in enumerate(names)]
    pops=[f'1{name} VERIFIED 36 POP {i}' for i,name in reversed(list(enumerate(names)))]
    test('jnest','03RESOLVER>jnest',*saves,'82RESOLVER>runmax',big,'F REPORT ','81RESOLVER>ping',*pops,count=3)
    test('empty','EMPTY PASS')
    test('rsx unload xone','RSX updated')
    test('ping','03RESOLVER>ping','OK',count=1)""".replace('DEPTH',str(n)))
s=s.replace(",('empty.com',b'')","").replace("len(packets)==2","len(packets)==3").replace('else 3)','else 12)').replace('PROMPT,200','PROMPT,150 if rc else 8')
Path('run.py').write_text(s)
