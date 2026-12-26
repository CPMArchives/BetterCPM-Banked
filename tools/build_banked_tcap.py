"""Build optional MMS 63K media with checked ANSI and VT52 selection."""
import argparse
import binascii
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from check_banked_calls import assemble

ROOT=Path(__file__).resolve().parents[1]
here=ROOT/'src/banked/tcap'

def prepare(w):
    w.mkdir()
    for n in ('src','tools','metadata','sdk','third_party/ted','profiles','docs/user','specifications'):
        shutil.copytree(ROOT/n,w/n,dirs_exist_ok=True)
    bank=w/'src/banked'
    # Reject changed layout assumptions before injecting any linked code.
    # Addresses in different mappings must never be compared as one memory space.
    def require(path, *markers):
        source=path.read_text()
        for marker in markers:
            if marker not in source:
                raise ValueError(f'Review terminal reservation in {path.name}: {marker}')

    require(w/'profiles/tpa63/linear/layout.patch', "g['DIRBUF'] != 0x8800",
            "scratch = '08880H' if linear", 'builder.build(2,0x9000,')
    require(bank/'rsx-package.inc', 'BACKUP  EQU 04E00H', 'LD BC,7*STRIDE+3')
    require(bank/'rsx-leaf.mac', 'STRIDE  EQU 264')
    require(w/'tools/build_banked.py', 'm.span != 512', '0x6000-m.span')
    require(w/'profiles/tpa63/select.mac', 'LD HL,0D600H', 'LD DE,0C400H', 'LD BC,00A00H')
    require(bank/'mms/rc/switch.mac', 'LD A,63', 'OUT (079H),A')

    for rc,org in [(False,0x8900),(True,0xd600)]:
        if rc:
            alias=org-0x8000
            assert 0x4e00+7*264+3 <= alias and alias+1792 <= 0x6000-512
        else:
            assert 0x8880+128 <= org and org+1792 <= 0x9000
        n='rc' if rc else 'cp'
        folder=w/'src/rsx/compact'
        defs=dict(IMAGE=org,D_ENTRY=org+12)
        for kind,renderer,key in [('ansi','ansi-host','ACRC'),('vt52','host','VCRC'),
                                  ('dec','ansi-host','DCRC')]:
            source='ansi' if kind=='dec' else kind
            s=(folder/(source+'.mac')).read_text().replace('BASE EQU 08000H',f'BASE EQU {org}')
            s=s[:s.index('D_RAW:')]+'D_RAW:  JP 0645H\n'+s[s.index('D_CURSOR:'):]
            s=s.replace('        INCLUDE display-renderer.inc',(folder/(renderer+'.inc')).read_text())
            s=s.replace('OUT (1),A','CALL 07800H')
            data,l=assemble(w,'z80asm',n+kind,'HOSTTERM EQU 1\nM2BANK EQU 0\n'+s,org)
            print(n,kind,len(data),flush=True)
            assert len(data)<=1513 and l['D_ENTRY']==org+12
            def jump(addr):
                return b'\xc3'+addr.to_bytes(2,'little')
            shim=b''.join(jump(l[k]) for k in ('D_TCAP','D_RESET','D_ACTIVATE'))
            flags,style=(15,2) if source=='ansi' else (7,0)
            assert data[l['D_DESC']-org:l['D_DESC']-org+8]==bytes([84,67,2,8,24,80,flags,style])
            args=dict(GRAPH=int(kind=='dec'),HSTR=l.get('H_STR',0),PUTC=l.get('A_PUTC',0),BASE=org,TCALL=l['D_TCAP'],FLAGS=flags,STYLE=style,PLATFORM=32 if rc else 2)
            extra=assemble(w,'z80asm',n+kind+'direct',''.join(f'{k} EQU {v}\n' for k,v in args.items())+(here/'direct.mac').read_text(),org+1536)[0]
            image=((data.ljust(1513,b'\0')+shim).ljust(1536,b'\0')+extra).ljust(1792,b'\0')
            assert len(image)==1792
            (w/(n+kind+'.dat')).write_bytes(image)
            defs[key]=binascii.crc_hqx(image,65535)
        cli=(here/'monitor.mac').read_text()
        cli=cli.replace('        INCLUDE profile.inc',(bank/'mms/profile.inc').read_text())
        cli=cli.replace('        INCLUDE tcap2.inc',(ROOT/'src/utilities/common/tcap2.inc').read_text())
        platform=0xfd9a if rc else 0xfe90
        front=assemble(w,'z80asm',n+'monitor',f'PLATFORM EQU {platform}\n'+cli,256)[0]
        assert len(front)<=0xf00
        command=front.ljust(0xf00,b'\0')+(w/(n+'ansi.dat')).read_bytes()+(w/(n+'vt52.dat')).read_bytes()+(w/(n+'dec.dat')).read_bytes()
        (bank/(n+'monitor.com')).write_bytes(command)
        switch=(bank/'monitor-switch.mac').read_text().split('        IF HASANSI EQ 1')[0]+(here/'tail.inc').read_text()
        switch=switch.replace('JP WARMTEST','JP WARMTEST\n        JP STATUS')
        (bank/('terminal'+str(int(rc))+'.inc')).write_text(''.join(f'{k} EQU {v}\n' for k,v in defs.items())+switch)
    demo=(ROOT/'sdk/banked/tcap/demo.mac').read_text()
    demo=demo.replace('        INCLUDE tcap2.inc',(ROOT/'src/utilities/common/tcap2.inc').read_text())
    demo=demo.replace('        INCLUDE regions.inc',(ROOT/'sdk/banked/tcap/regions.inc').read_text())
    payload=assemble(w,'z80asm','tdemo',demo,256)[0]
    (bank/'tdemo.com').write_bytes(payload + bytes([26])*(-len(payload)%128))
    p=w/'tools/banked_mms.py'
    marker='    # The one-shot runs'
    assert p.read_text().count(marker)==1
    hook="    from build_banked_tcap import link\n    link(tree, rc, edit)\n"
    code=p.read_text().replace(marker,hook+marker)
    marker="    from banked_mms import system_commands"
    assert code.count(marker)==1
    code=code.replace(marker, """    monitor=ROOT/'src/banked'/('cpmonitor.com' if linear else 'rcmonitor.com')
    (files/'monitor.com').write_bytes(monitor.read_bytes())
    (files/'tdemo.com').write_bytes((monitor.parent/'tdemo.com').read_bytes())
""" + marker)
    p.write_text(code)


def link(tree, rc, edit):
    """Resolve the selected gateway and hardware profile before linking."""
    # Apply after the target has selected its own MMU and gate layout.
    # In particular the cpmsim leaf stride and RomWBW gateway must survive.
    copy=(here/'copy.inc').read_text()
    path_part,return_part=copy.split('; Return fragment')
    replacements=[
        ('launch.mac','        LD BC,255\n        LDIR', '''        LD BC,255
        LDIR
        ; Cold CCP installation only. Application RAM may power up nonzero.
        ; LDIR has left HL=00FFh, DE=0100h, BC=0000h.
        LD L,040H
        LD E,L
        DEC D
        LD C,24
        CALL SEND'''),
        # Keep the current warm-return IOBYTE logic in its 512-byte slot.
        ('launch.mac','NEXTREC: JP CL_NEXT','NEXTREC EQU CL_NEXT'),
        ('launch.mac','JP NC,BADFILE','JR NC,BADFILE'),
        ('launch.mac','SBC HL,DE\n        JP NZ,BADFILE','SBC HL,DE\n        JR NZ,BADFILE'),
        ('launch.mac','JP NEXTREC','JR CL_NEXT'),
        ('launch.mac','JP COPYREC','JR COPYREC'),
        ('launch.mac','JP LOADED','JR LOADED'),
        ('launch.mac','JP CL_NEXT','JR CL_NEXT'),
        ('path-bridge.mac','        END\n',path_part+'IOERR: POP BC\n        RET\n        END\n'),
        ('recovery-return.mac','        END\n','        DS 058C0H-$,0\n'+return_part),
        ('verify.mac','        END\n',(here/'names.inc').read_text()),
        ('rsx-leaf.mac','CHECKFILE:\n        LD HL,IMAGE\n        LD DE,MAGIC\n        LD B,6','CHECKFILE:\n        CALL 061B0H\n        RET NZ\n        LD DE,MAGIC'),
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
        JR NOACCESS
REGULAR:'''),
        ('system.mac','        CP 182','''        CP 0F7H
        JR C,OTHERBD
        CP 0F9H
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
    ]
    folder=tree/'src/banked'
    (folder/'monitor-switch.mac').write_bytes((folder/('terminal'+str(int(rc))+'.inc')).read_bytes())
    for filename, old, new in replacements:
        edit(folder/filename, old, new)
    p=tree/'tools/build_banked_modules.py'
    edit(p,"if name == 'resolver':",f'''if name in ('path-bridge','recovery-return'):
            if name == 'path-bridge':
                self.tlinks=base.select(links,'GET PUT WINDOW')
            else:
                links.update(self.tlinks)
            links.update(TESTCRC=self.reader_crc,IMAGE={0xd600 if rc else 0x8900})
        if name == 'resolver':''')
    edit(p, "('CP      5', 'CP      8')", "('LD      (HL),8', 'LD      (HL),10'), ('CP      5', 'CP      8')")
    edit(p,"('CP      5', 'CP      8')","('CP      5', 'CP      9')")
    edit(p,"('LD      (HL),4', 'LD      (HL),8')","('LD      (HL),4', 'LD      (HL),9')")
    edit(p,"self.switch_links = base.select(links, 'STATE GET WINDOW')",'''self.switch_links = base.select(links, 'STATE GET WINDOW')
            links.update(TERMIMAGE=%d)''' % (0xd600 if rc else 0x8900))
    edit(p,"('LD      (HL),2', 'LD      (HL),1')","('LD      (HL),2', 'LD      (HL),2')")
    edit(p,"('CP      3', 'CP      2')","('CP      3', 'CP      3')")

def verify(tree, output, rc):
    """Read the final filesystem back, including the dual-layout ROM disk."""
    from romwbw_media import DISKDEFS, SIZE
    from banked_mms import module
    image=output/('Banked-Boot.img' if rc else 'disks/drivea.dsk')
    with image.open('rb') as disk:
        volume=disk.read(SIZE)
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        (work/'diskdefs').write_text(DISKDEFS)
        (work/'boot.img').write_bytes(volume)
        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',
                        '0:monitor.com','read.com'],cwd=work,check=True)
        name='rcmonitor.com' if rc else 'cpmonitor.com'
        assert (work/'read.com').read_bytes()==(tree/'src/banked'/name).read_bytes()
        subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',
                        '0:tdemo.com','demo.com'],cwd=work,check=True)
        assert (work/'demo.com').read_bytes()==(tree/'src/banked/tdemo.com').read_bytes()
        fixed=module(work,'mms' if rc else 'fixed',0x5600,rc=rc)[0]
        assert len(fixed)<=512 and volume[0xd580:0xd780]==fixed.ljust(512,b'Z')
        print(image.name, 'MONITOR verified, MMS bytes',len(fixed))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kit',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--rom',type=Path,help='also build dual-layout RomWBW images')
    parser.add_argument('--shells',action='store_true',help='include the optional nested shell profile when installed')
    args=parser.parse_args()
    if not __debug__:
        parser.error('assertions required')
    if args.shells and not (ROOT/'tools/banked_shells.py').is_file():
        parser.error('shell profile is missing')
    env=os.environ.copy()
    env.pop('BCPM_SHELLS',None)
    if args.shells:
        env['BCPM_SHELLS']='1'
    with TemporaryDirectory() as tmp:
        tree=Path(tmp)/'tree'
        prepare(tree)
        cmd=[sys.executable,'-B',tree/'tools/build_banked_tpa.py',args.kit.resolve(),
             args.output.resolve(),'--linear','--mms']
        if args.rom:
            cmd.extend(['--rom',args.rom.resolve()])
        subprocess.run(cmd,check=True,env=env)
        verify(tree,args.output,False)
        if args.rom:
            verify(tree,args.output,True)

if __name__=='__main__':
    main()
