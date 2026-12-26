"""Prepare isolated terminal personalities and inject the trial after layout selection."""
from pathlib import Path
import shutil,sys,binascii
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from check_banked_calls import assemble
w=Path(sys.argv[1]).resolve()
if not __debug__ or w.is_relative_to(Path.cwd()):
    raise SystemExit('Use assertions and a new directory outside this checkout')
w.mkdir()
for n in ('src','tools','metadata','sdk','third_party/ted','profiles','docs/user','specifications'):
    shutil.copytree(n,w/n,dirs_exist_ok=True)
bank=w/'src/banked'
for rc,org in [(False,0x8900),(True,0xd600)]:
    n='rc' if rc else 'cp'
    folder=w/'src/rsx/compact'
    defs=dict(IMAGE=org,D_ENTRY=org+12)
    for kind,renderer,key in [('ansi','ansi-host','ACRC'),('vt52','host','VCRC')]:
        s=(folder/(kind+'.mac')).read_text().replace('BASE EQU 08000H',f'BASE EQU {org}')
        s=s[:s.index('D_RAW:')]+'D_RAW:  JP 0645H\n'+s[s.index('D_CURSOR:'):]
        s=s.replace('        INCLUDE display-renderer.inc',(folder/(renderer+'.inc')).read_text())
        s=s.replace('OUT (1),A','CALL 07800H')
        data,l=assemble(w,'z80asm',n+kind,'HOSTTERM EQU 1\nM2BANK EQU 0\n'+s,org)
        print(n,kind,len(data),flush=True)
        assert len(data)<=1513 and l['D_ENTRY']==org+12
        if kind=='vt52':
            water=assemble(w,'z80asm',n+'water',f"START EQU {org+800}\nREAL EQU {l['D_TCAP']}\n"+(here/'water.mac').read_text(),org+800)[0]
            assert len(data)<=800
            data=data.ljust(800,b'\0')+water
            l['D_TCAP']=org+800
        def jump(addr):
            return b'\xc3'+addr.to_bytes(2,'little')
        shim=jump(org+1522)+jump(l['D_RESET'])+jump(l['D_ACTIVATE'])
        shim+=b'\xfe\x80\xda'+l['D_TCAP'].to_bytes(2,'little')+b'\xe6\x7f'+jump(l['D_ENTRY'])
        image=(data.ljust(1513,b'\0')+shim).ljust(1536,b'\0')
        assert len(image)==1536
        (w/(n+kind+'.dat')).write_bytes(image)
        defs[key]=binascii.crc_hqx(image,65535)
    switch=(bank/'monitor-switch.mac').read_text().split('        IF HASANSI EQ 1')[0]+(here/'tail.inc').read_text()
    switch=switch.replace('JP WARMTEST','JP WARMTEST\n        JP STATUS')
    (bank/('trial'+str(int(rc))+'.inc')).write_text(''.join(f'{k} EQU {v}\n' for k,v in defs.items())+switch)
# Only patch after the target has applied its own MMU and gate layout.
# In particular the cpmsim leaf stride and RomWBW gateway must survive.
copy=(here/'copy.inc').read_text()
path_part,return_part=copy.split('; Return fragment')
replacements=[
    ('path-bridge.mac','        END\n',path_part+'IOERR: POP BC\n        RET\n        END\n'),
    ('recovery-return.mac','        END\n','        DS 058C0H-$,0\n'+return_part),
    ('system.mac','        CALL RR_ENTRY','''        CALL MONSWITCH+6
        DEC A
        JR NZ,ORDINARY
        LD HL,058E4H
        LD (HEAD),HL
ORDINARY:
        LD DE,WINDOW
        CALL RR_ENTRY
        PUSH HL
        LD HL,PROJECTION
        LD (HEAD),HL
        POP HL'''),
    ('rsx-dispatch.inc','EXTCALL:\n','''EXTCALL:
        CP 135
        JR NZ,XNORMAL
        LD A,(XGRANT+6)
        CP 7
        JP NZ,REFUSE
        PUSH DE
        CALL MONSWITCH+6
        POP DE
        DEC A
        JP NZ,REFUSE
        LD A,E
        OR A
        JP NZ,TERMIMAGE+1513
        CALL TERMIMAGE+1513
        LD DE,4
        ADD HL,DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD A,(HL)
        EX DE,HL
        LD B,A
        XOR A
        RET
XNORMAL:
'''),
    ('rsx-leaf.mac','LOAD:   LD A,(SERIAL)\n        CP 7','LOAD:   LD A,(SERIAL)\n        CP 6'),
]
p=w/'tools/banked_mms.py'
marker='    # The one-shot runs'
assert p.read_text().count(marker)==1
hook='    replacements='+repr(replacements)+"""
    folder=tree/'src/banked'
    (folder/'monitor-switch.mac').write_bytes((folder/('trial'+str(int(rc))+'.inc')).read_bytes())
    for filename, old, new in replacements:
        edit(folder/filename, old, new)
    p=tree/'tools/build_banked_modules.py'
    edit(p,"if name == 'resolver':",f'''if name in ('path-bridge','recovery-return'):
            if name == 'path-bridge':
                self.tlinks=base.select(links,'GET PUT WINDOW')
            else:
                links.update(self.tlinks,TERMGATE=self.tgate)
            links.update(TESTCRC=self.reader_crc,IMAGE={0xd600 if rc else 0x8900})
        if name == 'resolver':''')
    edit(p,"links.update(RSXPOS=",'''self.tgate=links["S0"]+%d
            links.update(RSXPOS=''' % (49 if rc else 28))
    edit(p,"self.switch_links = base.select(links, 'STATE GET WINDOW')",'''self.switch_links = base.select(links, 'STATE GET WINDOW')
            links.update(TERMIMAGE=%d)''' % (0xd600 if rc else 0x8900))
    edit(p,"('LD      (HL),2', 'LD      (HL),1')","('LD      (HL),2', 'LD      (HL),2')")
    edit(p,"('CP      3', 'CP      2')","('CP      3', 'CP      3')")
"""
p.write_text(p.read_text().replace(marker,hook+marker))
