"""Study-only binding and reentry probe. Requires the matching expanded CCP."""
from pathlib import Path
from hashlib import sha256
from check_banked_calls import assemble
from build_banked_commands import package
import re

def install(w,s,select,restore,rc,put):
    sysmap='LD A,50\n        OUT (120),A\n        INC A\n        OUT (121),A' if rc else 'XOR A\n        OUT (21),A'
    s=s.replace('CALL 09100H','CALL 05400H').replace('SKIPCMD EQU 4479','SKIPCMD EQU 02F04H')
    s=s.replace('004BH             ; prospective','02F06H            ; prospective')
    s=s.replace('        CALL    CCP_RESTART','        JP      09100H')
    s=s.replace('P_LINE EQU 01758H','P_LINE EQU 02EC0H')
    s=re.sub(r'P_CPX:  DW \d+,','P_CPX:  DW 02FA0H,',s)
    s=s.replace('LD      A,(LY_LERR)','LD      A,(02F05H)')
    s=s.replace('LD HL,LY_PD2\n        LD DE,V_HEAD','LD HL,09800H\n        LD DE,V_HEAD').replace('LD HL,(LY_PD2+8)','LD HL,(09808H)')
    assert '02F06H' in s and 'JP      09100H' in s and 'CALL 05400H' in s
    code,l=assemble(w,'z80asm','split',s,0x3200)
    assert len(code)==8694
    src=Path('src/system')
    pw=(src/'pds-worker.mac').read_text()
    bind=pw[pw.index('PW_BIND:'):pw.index('; HISTORY v1')]+pw[pw.index('MC_INSTALL:'):pw.index('MC_SOURCE:')]
    bind=bind.replace('(LY_SYS+08CH)','(02F00H)').replace('(LY_PD2+','(09800H+').replace('CALL PH_VALIDATE','LD HL,(0980CH)\n        XOR A')
    bind=bind.replace('LD HL,LY_PD2\n        LD BC,12','LD HL,09800H\n        LD BC,12')
    links='LY_PD2 EQU 29428\nLY_HIST EQU 57604\nLY_BDOS EQU 24576\nPW_BASE EQU 01700H\n'
    def asm(name,addr,text):
        return assemble(w,'z80asm',name,f'        ASEG\n        ORG {addr}\n'+links+text+'\n        END\n',addr)[0]
    worker=asm('fix',0x5400,'MC_SOURCE EQU 09600H\nMC_SIZE EQU 436\n'+bind)
    assert len(worker)<=512
    runtime=(src/'mcl-worker.inc').read_text()
    mc=asm('mc',0x9600,runtime)
    oracle=asm('expect',l['CCP_MCL'],runtime)
    assert len(mc)==len(oracle)==455 and mc[-19:]==bytes(19)
    main=f"""        DI
        LD SP,09FF0H
        {sysmap}
        CALL PH_VALIDATE
        JP NZ,FAIL
        LD (0980CH),HL
        LD HL,LY_PD2
        LD DE,09800H
        LD BC,12
        LDIR
        {select}
        LD HL,0A000H
        LD DE,03200H
        LD BC,02200H
        LDIR
        LD HL,0C200H
        LD DE,05400H
        LD BC,{len(worker)}
        LDIR
        LD HL,03200H
        LD (02F00H),HL
        LD HL,1
        LD (02F04H),HL
        LD HL,DESC
        LD DE,02FA0H
        LD BC,8
        LDIR
        LD A,05AH
        LD (02E00H),A
        JP 03200H
DESC:   DW 0,PROXY,0,0
        DS 09100H-$,0
        LD HL,{l['CCP_MCL']}
        LD DE,0C400H
        LD BC,436
        CALL COMPARE
        JP NZ,FAIL
        LD HL,(02F02H)
        LD DE,{l['P_CPX']}
        OR A
        SBC HL,DE
        JP NZ,FAIL
        LD HL,TEXT
        LD DE,{l['CCP_DATA']}
        LD BC,9
        LDIR
        LD HL,TEXT
        LD DE,{l['CCP_DATA']+127}
        LD BC,9
        LDIR
        LD A,9
        LD ({l['CCP_COUNT']}),A
        CALL {l['CPX_DISPATCH']}
        JP NC,FAIL
        LD HL,(02F10H)
        LD DE,04B4FH
        OR A
        SBC HL,DE
        JP NZ,FAIL
        LD A,'X'
        LD ({l['CCP_DATA']}),A
        CALL {l['CPX_DISPATCH']}
        JP NC,FAIL
        LD A,(02E00H)
        CP 05AH
        JP NZ,FAIL
        LD HL,0
        ADD HL,SP
        LD DE,02EB0H
        OR A
        SBC HL,DE
        JP NZ,FAIL
        LD E,'+'
        JR EXIT
FAIL:   LD E,'!'
EXIT:   {restore}
        LD SP,09FF0H
        LD C,2
        CALL 5
        JP 0
TEXT:   DB 'PROMPT OK'
COMPARE:LD A,(DE)
        CP (HL)
        RET NZ
        INC DE
        INC HL
        DEC BC
        LD A,B
        OR C
        JR NZ,COMPARE
        RET
PROXY:  LD (SAVED),SP
        LD SP,09FF0H
        {restore}
        LD C,182
        LD DE,REQ
        CALL 5
        OR A
        JP NZ,FAIL
        LD E,1
        CALL INVOKE
        DI
        OR A
        JP NZ,FAIL
        LD A,L
        CP 3
        JP NZ,FAIL
        {select}
        LD SP,(SAVED)
        SCF
        RET
INVOKE: JP (HL)
SAVED:  DW 0
REQ:    DB 1,20,0,0,'AAAA',1,0
        DS 10,0
"""+(src/'pds-directory.inc').read_text()
    bridge=asm('bridge',0x9000,main)
    assert len(bridge)<=0x600
    payload=package(code)
    print('split',sha256(payload).hexdigest(),'worker',len(worker),'bridge',len(bridge),flush=True)
    data=bridge.ljust(0x600,b'\0')+mc[:-19]
    data=data.ljust(0x1000,b'\0')+payload+worker
    data=data.ljust(0x3400,b'\0')+oracle[:-19]
    put('BIND.COM',bytes.fromhex('c30090')+bytes(0x9000-259)+data)
    # A new COM supplies only the common harness and independent oracle.
    # No CCP, patch routine or MCL template is copied into Bank 2 here.
    resume=main[:main.index('        LD HL,0A000H')]+"""        LD SP,02EB0H
        LD HL,(02F10H)
        LD DE,04B4FH
        OR A
        SBC HL,DE
        JP NZ,FAIL
        JP 09100H
"""+main[main.index('        DS 09100H'):]
    resume=resume.replace('        CP 3\n','        CP 4\n')
    reboot=asm('resume',0x9000,resume)
    assert len(reboot)<=0x600
    put('AGAIN.COM',bytes.fromhex('c30090')+bytes(0x9000-259)+reboot.ljust(0x3400,b'\0')+oracle[:-19])
