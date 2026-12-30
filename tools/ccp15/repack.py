"""Apply the PR 122 placement to a private tree after 1.4.1 driver staging."""
from pathlib import Path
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

    s=p.read_text().replace("INBOX   EQU 03200H","")
    assert s.count("CALL 061EBH")==1
    # The driver policy excludes hardware from group transactions.
    stream=Path(__file__).with_name('stream.inc').read_text()
    assert stream.count("CALL 061EBH")==1
    s=cut(s,"CHUNK:", "; Cold entry",stream)
    p.write_text(s)
    # The old page threshold cannot classify packed slots. Match the
    # validated carrier length just as the CRC path does.
    p=bank/'register.mac'
    s=p.read_text()
    old="        LD A,(IX+0)\n        CP 039H\n        JP C,BAD"
    assert s.count(old)==1
    p.write_text(s.replace(old,"        LD A,(IX+69)\n        CP 2\n        JP NZ,BAD"))
    builder=tree/'tools/build_banked.py'
    mark='        self.sources[name] = sha256(path.read_bytes()).hexdigest()'
    assert builder.read_text().count(mark)==1
    builder.write_text(builder.read_text().replace(mark,"""        if name in ('ccp','rsx-leaf'):
            (ROOT/(name+'.expanded.mac')).write_bytes(path.read_bytes())
"""+mark))

    # Only the state build owns 3993h. Its own CCP must be installed
    # before running any software on this private staged disk.
    import os
    if os.getenv('BCPM_DIRECT')=='1':
        config=tree/'src/bios/config.mac'
        marker='BCX_UNLOAD:'
        assert config.read_text().count(marker)==1
        config.write_text(config.read_text().replace(marker,marker+' CALL 03993H\n;'))

        s=config.read_text()
        i=s.index('BCX_LOAD:')
        j=s.index('BCX_OK:',i)
        store='LD      (CPTCOUNT),A'
        assert s[i:j].count(store)==1
        config.write_text(s[:i]+s[i:j].replace(store,'CALL    03A80H')+s[j:])
        overlay=bank/'cpx-overlay.mac'
        s=overlay.read_text()
        assert s.count('SKIP:   LD DE,CRCPXERR')==1
        s=s.replace('SKIP:   LD DE,CRCPXERR',"""SKIP:   LD A,(03ACFH)
        OR A
        JR Z,SKIPMSG
        POP HL
        POP AF
        POP AF
        LD E,A
        CALL USER
        LD DE,128
        LD C,26
        CALL 5
        JP UNDO
SKIPMSG: LD DE,CRCPXERR""")
        assert s.count('        RET Z\n        LD (VALID),A')==1
        overlay.write_text(s.replace('        RET Z\n        LD (VALID),A',"""        JR Z,UNDO
        LD (VALID),A
        XOR A
        LD (03ACFH),A""").replace('USER:   LD C,32',"""UNDO:   LD A,(03ACFH)
        OR A
        RET Z
        DEC A
        LD (CPTCOUNT),A
        XOR A
        LD (03ACFH),A
        LD DE,ABORTED
        LD C,9
        CALL 5
        SCF
        RET
ABORTED: DB 'CPX load rolled back',13,10,'$'
USER:   LD C,32"""))
