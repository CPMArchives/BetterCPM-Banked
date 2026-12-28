"""PYTHONPATH=tools python3 -B tools/studies/ccponly/build.py KIT OUT ROM"""
from pathlib import Path
import sys,os
import build_banked_13 as build

def cut(s,a,b,t):
    i=s.index(a)
    return s[:i]+t+s[s.index(b,i):]

def repack(tree):
    bank=tree/'src/banked'
    leaf=bank/'rsx-leaf.mac'
    s=leaf.read_text()
    s=cut(s,'        ; Each ordinal','PAGEOK:',"""        LD A,(IX+69)
        OR A
        JR NZ,D_WIDE
        LD A,(IX+68)
        CP 128
        JP NZ,BROKEN
        JR PAGEIDX
D_WIDE: CP 2
        JP NZ,BROKEN
        LD A,(IX+68)
        OR A
        JP NZ,BROKEN
PAGEIDX: LD A,C
        CALL SLOTADDR
""")
    s=cut(s,'        LD C,A\n        LD A,(FILELEN+1)\n        OR A\n        LD A,C\n        JR Z,COMPACT','SAME:',"""        LD A,(FILELEN+1)
        CP (IX+69)
        JP NZ,ERROR
        LD A,(IX+0)
""")
    s=cut(s,'        LD C,FIRST\nVLOOP:', '        PUSH BC\n        CALL PAGECRC',"""        LD C,0
VLOOP:  LD A,(IX+0)
        OR A
        JR Z,VNEXT
        LD A,C
        CALL SLOTADDR
        CP (IX+0)
        RET NZ
""")
    s=s.replace('        LD BC,128\n        CP WIDE\n        JR C,PCALC','        LD BC,128\n        BIT 1,(IX+69)\n        JR Z,PCALC')
    assert 'WIDE\n' not in s.replace('NZ,D_WIDE','')
    leaf.write_text(s)
    p=bank/'rsx-package.inc'
    s=p.read_text().replace('INBOX   EQU 0100H','INBOX   EQU 03200H').replace('04E00H','06A00H')
    s=cut(s,'; Physical base pages','; A=page. Adjust',"""PAGES:  DB 1,4,7,10,13,32,43
ORDINAL:
        PUSH HL
        LD HL,PAGES
        LD C,0
OLOOP:  INC C
        CP (HL)
        INC HL
        JR NZ,OLOOP
        LD A,C
        POP HL
        RET
NEWPAGE:LD A,(SERIAL)
SLOTADDR:
        LD HL,PAGES
        ADD A,L
        LD L,A
        JR NC,READP
        INC H
READP:  LD A,(HL)
        RET
STATEPTR:
        LD H,A
        LD L,61
        BIT 1,(HL)
        LD L,128
        RET Z
        INC H
        INC H
        LD L,0
        RET
""")
    p.write_text(s)
    p=tree/'tools/build_banked_tcap.py'
    s=p.read_text().replace('04E00H','06A00H').replace('0x4e00+7*264+3 <= alias','0x6a00+7*264+3 <= 0x7300 and 0x5400 <= alias')
    p.write_text(s)

stage=build.stage
def prepare(path):
    tree=stage(path)
    repack(tree)
    if os.environ.get('HIGH')=='1':
        path=tree/'tools/build_banked_tpa.py'
        marker='    if mms:\n        from banked_mms import stage_sources'
        assert marker in path.read_text()
        path.write_text(path.read_text().replace(marker,"""    if name=='linear':
        inc=tree/'src/banked/rsx-package.inc'
        inc.write_text(inc.read_text().replace('INBOX   EQU 03200H','INBOX   EQU 07400H'))
"""+marker))
    builder=tree/'tools/build_banked.py'
    mark='        self.sources[name] = sha256(path.read_bytes()).hexdigest()'
    patch="""        if name=='ccp':
            import os
            where=Path(os.environ['CCPDUMP'])
            (where/(sha256(path.read_bytes()).hexdigest()+'.mac')).write_bytes(path.read_bytes())
"""
    assert mark in builder.read_text()
    builder.write_text(builder.read_text().replace(mark,patch+mark))
    return tree
build.stage=prepare
if __name__=='__main__':
    os.environ["CCPDUMP"]=str(Path(sys.argv[2]).resolve())
    build.build(*(Path(a).resolve() for a in sys.argv[1:]))
