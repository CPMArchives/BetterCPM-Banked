from pathlib import Path
import shutil,sys,struct
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from check_banked_calls import assemble
w=Path(sys.argv[1]).resolve()
w.mkdir(exist_ok=True)
for n in ('src','tools','metadata','sdk','third_party/ted','profiles','docs/user','specifications'): shutil.copytree(n,w/n,dirs_exist_ok=True)
for rc,org in [(False,0x8900),(True,0xd600)]:
    n='rc' if rc else 'cp'
    folder=w/'src/rsx/compact'
    s=(folder/'ansi.mac').read_text().replace('BASE EQU 08000H',f'BASE EQU {org}')
    s=s[:s.index('D_RAW:')]+'D_RAW:  JP 0645H\n'+s[s.index('D_CURSOR:'):]
    s=s.replace('        INCLUDE display-renderer.inc',(folder/'ansi-host.inc').read_text())
    s=s.replace('OUT (1),A','CALL 07800H')
    data,labels=assemble(w,'z80asm',n,'HOSTTERM EQU 1\nM2BANK EQU 0\n'+s,org)
    total=(len(data)+127)//128*128
    print(n,len(data),total,hex(org+total),flush=True)
    assert total<=1792 and labels['D_END']==org+len(data)
    (w/(n+'.dat')).write_bytes(data.ljust(total,b'\0'))
    p=w/'src/banked/monitor-switch.mac'
    switch=p.read_text().split('        IF HASANSI EQ 1')[0]+(here/'tail.inc').read_text()
    defs=dict(TESTSUM=__import__('binascii').crc_hqx(data.ljust(total,bytes(1)),65535),IMAGE=org,RECS=total//128,**{k:labels[k] for k in ['D_ENTRY','D_TCAP','D_ACTIVATE','D_RESET','D_DESC']})
    (w/'src/banked'/('trial'+str(int(rc))+'.inc')).write_text(''.join(f'{k} EQU {v}\n' for k,v in defs.items())+switch)
p=w/'tools/banked_mms.py'
s=p.read_text().replace('def stage_sources(tree, *, rc):',"""def stage_sources(tree, *, rc):
    folder=tree/'src/banked'
    (folder/'monitor-switch.mac').write_bytes((folder/('trial'+str(int(rc))+'.inc')).read_bytes())""")
p.write_text(s)
p=w/'tools/build_banked_modules.py'
p.write_text(p.read_text().replace("SWITCHBASE=SWITCH_BASE,\n                                HASANSI","SWITCHBASE=SWITCH_BASE, TESTCRC=self.reader_crc,\n                                HASANSI"))
