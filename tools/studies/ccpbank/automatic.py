"""Build a study-only Mini host for automatic private CPX reentry after warm return."""
from banked_ccp_media import views, ROOT
from check_banked_calls import assemble
from build_banked_commands import package,validate

def host(w,raw,rc,private,gate):
    system='LD A,50\n        OUT (120),A\n        INC A\n        OUT (121),A' if rc else 'XOR A\n        OUT (21),A'
    # After SEED, warm entry rebuilds the bridge from Mini's verified image.
    stub,s=assemble(w,'z80asm','auto',f"""        ASEG
        ORG 09000H
        DI
        {private}
        LD HL,(06100H)
        LD DE,0ABCDH
        OR A
        SBC HL,DE
        JR NZ,LEAVE
        LD HL,REDIR
        LD (6),HL
        CALL 06000H
LEAVE:  {system}
        RET
        DS {gate}-$,0
REDIR:  LD A,C
        CP 9
        JR NZ,PRINT
        LD HL,09400H
COPY:   LD A,(DE)
        LD (HL),A
        INC HL
        INC DE
        CP '$'
        JR NZ,COPY
        LD DE,09400H
PRINT:  LD A,C
        CP 182
        JR NZ,OS
        LD A,255
        RET
OS:     {system}
        CALL 5
        DI
        PUSH AF
        {private}
        POP AF
        RET
        END
""",0x9000)
    # SP must remain in common until the system page is restored.
    src=ROOT/'src/banked'
    text=(src/'mini-linear.mac').read_text().replace('        INCLUDE shell-header.inc',(src/'shell-header.inc').read_text())
    guard=(src/'mms/guard.inc').read_text().replace('@FCB@',('MRECOVER' if rc else 'MMSINIT').ljust(8)+'COM').replace('@CMD@','MRECOVER' if rc else 'MMSINIT').replace('@TAG@','MFR1' if rc else 'MFC1')
    text=text.replace('        INCLUDE guard.inc',guard).replace('        LD DE,PROMPT','''        LD A,(ARMED)
        OR A
        CALL NZ,REENTER
        LD DE,PROMPT''').replace('        LD HL,EMPTY','''        CALL ARM
        LD HL,EMPTY''',1)
    insert="""
ARM:    LD HL,(LINE+2)
        LD DE,04553H
        OR A
        SBC HL,DE
        RET NZ
        LD HL,(LINE+4)
        LD DE,04445H
        OR A
        SBC HL,DE
        RET NZ
        LD A,1
        LD (ARMED),A
        RET
ARMED:  DB 0
REENTER:
        LD (REST+1),SP
        LD HL,BRIDGE
        LD DE,09000H
        LD BC,LAST-BRIDGE
        LDIR
        LD SP,09FF0H
        CALL 09000H
REST:   LD SP,0
        RET
BRIDGE:
""" + ''.join('        DB '+','.join(map(str,stub[i:i+12]))+'\n' for i in range(0,len(stub),12))+'LAST:   DB 0\n'
    code,labels=assemble(w,'z80asm','autohost',text.replace('        END\n',insert+'        END\n'),0x1e00)
    print('Mini host bytes',len(code),'bridge',len(stub),'arm',labels['ARM'],'reentry',labels['REENTER'],flush=True)
    blob=package(code)
    validate(blob)
    for view in views(16*len(raw) if rc else len(raw)):
        for i,v in zip(view,blob):raw[i]=v
