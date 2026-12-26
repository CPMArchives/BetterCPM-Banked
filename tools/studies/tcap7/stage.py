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

        def jump(addr):
            return b'\xc3'+addr.to_bytes(2,'little')
        shim=b''.join(jump(l[k]) for k in ('D_TCAP','D_RESET','D_ACTIVATE'))
        flags,style=(15,2) if kind=='ansi' else (7,0)
        assert data[l['D_DESC']-org:l['D_DESC']-org+8]==bytes([84,67,2,8,24,80,flags,style])
        args=dict(BASE=org,VT=int(kind=='vt52'),TCALL=l['D_TCAP'],FLAGS=flags,STYLE=style,PLATFORM=32 if rc else 2)
        extra=assemble(w,'z80asm',n+kind+'direct',''.join(f'{k} EQU {v}\n' for k,v in args.items())+(here/'direct.mac').read_text(),org+1536)[0]
        image=((data.ljust(1513,b'\0')+shim).ljust(1536,b'\0')+extra).ljust(1664,b'\0')
        assert len(image)==1664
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
    ('verify.mac','        END\n',(here/'names.inc').read_text()),
    ('rsx-leaf.mac','CHECKFILE:\n        LD HL,IMAGE','CHECKFILE:\n        CALL 061B0H\n        RET NZ'),
    ('system.mac','RESOLVE:\n        PUSH DE','''RESOLVE:
        PUSH DE
        CALL 058EBH
        POP DE
        PUSH AF
        PUSH DE'''),
    ('system.mac','        LD C,20\n        CALL GET\n        POP DE','''        LD C,20
        CALL GET
        POP DE
        POP BC'''),
    ('system.mac','        CALL RR_ENTRY','''        BIT 6,C
        JR Z,ORDINARY
        LD HL,TERMIMAGE+1600
        LD (HEAD),HL
ORDINARY:
        LD DE,WINDOW
        CALL RR_ENTRY
        PUSH HL
        LD HL,PROJECTION
        LD (HEAD),HL
        POP HL'''),
    ('system.mac','        LD HL,(WINDOW+12)', '''        LD HL,(WINDOW+12)
        LD A,H
        OR A
        JR NZ,REGULAR
        POP HL
        JP NOACCESS
REGULAR:'''),
    ('system.mac','        CP 182','''        CP 0F7H
        JR C,OTHERBD
        CP 0FAH
        JR NC,OTHERBD
TERMCALL:
        PUSH HL
        PUSH DE
        CALL MONSWITCH+6
        POP DE
        POP HL
        DEC A
        JP NZ,REFUSE
        JP TERMIMAGE+1536
OTHERBD:
        CP 182'''),
    ('launch.mac','        LD HL,005CH','''        CALL 06E3AH
        DEC A
        JR NZ,NOPAGE
        LD HL,TERMIMAGE+1568
        LD DE,040H
        LD BC,24
        CALL SEND
NOPAGE: LD HL,005CH'''),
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
    edit(p,"if name == 'resolver':",f'''if name == 'launch':
            links.update(TERMIMAGE={0xd600 if rc else 0x8900})
        if name in ('path-bridge','recovery-return'):
            if name == 'path-bridge':
                self.tlinks=base.select(links,'GET PUT WINDOW')
            else:
                links.update(self.tlinks)
            links.update(TESTCRC=self.reader_crc,IMAGE={0xd600 if rc else 0x8900})
        if name == 'resolver':''')
    edit(p,"('CP      5', 'CP      8')","('CP      5', 'CP      9')")
    edit(p,"('LD      (HL),4', 'LD      (HL),8')","('LD      (HL),4', 'LD      (HL),9')")
    edit(p,"self.switch_links = base.select(links, 'STATE GET WINDOW')",'''self.switch_links = base.select(links, 'STATE GET WINDOW')
            links.update(TERMIMAGE=%d)''' % (0xd600 if rc else 0x8900))
    edit(p,"('LD      (HL),2', 'LD      (HL),1')","('LD      (HL),2', 'LD      (HL),2')")
    edit(p,"('CP      3', 'CP      2')","('CP      3', 'CP      3')")
"""
p.write_text(p.read_text().replace(marker,hook+marker))
