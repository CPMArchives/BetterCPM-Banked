"""Reassemble the matching default image. Stop before the first unmapped worker."""
from banked_ccp_media import views
from check_banked_calls import assemble
from build_banked_commands import package
from hashlib import sha256

def install(w,root,image,rc,k,put,dispatch=False):
    with image.open('rb') as f:disk=f.read(131072)
    slot=bytes(disk[i] for i in views(image.stat().st_size)[int(rc and k==62)])
    for path in sorted(root.glob('*.mac')):
        s=path.read_text()
        old,_=assemble(w,'z80asm','old',s,0x1e00)
        if package(old)==slot:break
    else:raise ValueError('missing exact CCP source')
    assert len(old)==8694
    s=s.replace('CCPBASE EQU 7680','CCPBASE EQU 12800').replace('CCP_STACK EQU 07000H','CCP_STACK EQU 02E00H').replace('CCP_STKTOP EQU 070B0H','CCP_STKTOP EQU 02EB0H')
    start=s.index('CCP_ENTRY:')
    end=s.index('        CALL V_INIT',start)
    first=s[start:end]
    assert first.count('LY_SYS+08CH')==3 and 'CALL PW_BASE+6' in first
    s=s[:start]+first.replace('LY_SYS+08CH','02F00H').replace('CALL PW_BASE+6','CALL 09100H')+s[end:]
    if dispatch:
        s=s.replace('CPXHEAD         EQU     LY_SYS+086H','CPXHEAD         EQU     02F02H').replace('P_FMT EQU 01718H','P_FMT EQU 02F10H')
        assert 'CPXHEAD         EQU     02F02H' in s and 'P_FMT EQU 02F10H' in s
    code,l=assemble(w,'z80asm','move',s,0x3200)
    payload=package(code)
    print('source',path.name,'relocated',sha256(payload).hexdigest(),len(code),'entry',hex(l['CCP_ENTRY']),flush=True)
    select='LD A,54\n        OUT (120),A\n        LD A,%d\n        OUT (121),A'%(63 if k==63 else 55) if rc else 'LD A,2\n        OUT (21),A'
    restore='LD A,52\n        OUT (120),A\n        INC A\n        OUT (121),A' if rc else 'LD A,1\n        OUT (21),A'
    if dispatch=='bind':
        import bind
        return bind.install(w,s,select,restore,rc,put)
    for name in ('stage','check'):
        op="""LD HL,0A000H
        LD DE,03200H
        LD BC,02200H
        LDIR
        LD HL,03200H
        LD (02F00H),HL
        JP 03200H""" if name=='stage' else """LD HL,03200H
        LD DE,0A000H
        LD BC,02200H
        CALL COMPARE
        LD E,'='
        JR Z,LEAVE
        LD HL,03200H
        LD DE,EXPECT
        LD BC,4
        CALL COMPARE
        LD E,'!'
        JR NZ,LEAVE
        LD HL,04080H
        LD DE,0AE80H
        LD BC,01380H
        CALL COMPARE
        LD E,'X'
        JR Z,LEAVE
        LD E,'!'
        JR LEAVE"""
        if dispatch:
            op=f"""LD HL,0A000H
        LD DE,03200H
        LD BC,02200H
        LDIR
        LD SP,02EB0H
        LD HL,{l['P_CPX']}
        LD (02F02H),HL
        LD HL,INPUT
        LD DE,{l['CCP_DATA']}
        LD BC,70
        LDIR
        LD HL,INPUT
        LD DE,{l['CCP_DATA']+127}
        LD BC,70
        LDIR
        LD A,70
        LD ({l['CCP_COUNT']}),A
        LD A,05AH
        LD (02F50H),A
        LD (02E00H),A
        CALL {l['CPX_DISPATCH']}
        JR NC,FAIL
        LD HL,INPUT+7
        LD DE,02F10H
        LD BC,65
        CALL COMPARE
        JR NZ,FAIL
        LD A,(02E00H)
        CP 05AH
        JR NZ,FAIL
        LD E,'+'
        JP LEAVE
FAIL:   LD E,'!'
        JP LEAVE
INPUT:  DB 'PROMPT '
        DS 63,051H
        DB 0,05AH
"""
        text=f"""        ASEG
        ORG 09000H
        DI
        LD SP,09FF0H
        {select}
        {op}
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
EXPECT: DB 'BRSG'
LEAVE:  {restore}
        LD SP,09FF0H
        LD C,2
        CALL 5
        JP 0
        DS 09100H-$,0
        LD HL,0
        ADD HL,SP
        LD DE,02EAEH
        OR A
        SBC HL,DE
        LD E,'!'
        JP NZ,LEAVE
        LD E,'@'
        JP LEAVE
        END
"""
        bridge,_=assemble(w,'z80asm',name,text,0x9000)
        if dispatch:name='local'
        put(name.upper()+'.COM',(bytes.fromhex('c30090')+bytes(0x9000-259)+bridge).ljust(0x9f00,b'\0')+payload)
        if dispatch:break
