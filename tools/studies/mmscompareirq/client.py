import os,sys,subprocess
from pathlib import Path as P
rc=sys.argv[1]=='rc'
mode=os.environ['ARM']
bridge=mode=='bridge'
periodic=mode=='period'
assert mode in ('base','period','bridge')
port,meta,app,hook=(120,64,52,0xcb6) if rc else (21,16,1,0xcae)
p=P('wide.mac')
s=p.read_text()
a=s.index('        LD A,I')
b=s.index('        LD A,1\n        LD (0B820H)',a)
init='''        XOR A
        LD (0B280H),A
'''
if bridge:
    init+='''        LD A,I
        LD (OLDI),A
        LD HL,0B000H
        LD DE,0B001H
        LD BC,256
        LD (HL),0B1H
        LDIR
        LD A,0B0H
        LD I,A
        IM 2
'''
if periodic:
    init+=f'''        LD HL,PATCH
        LD DE,0B300H
        LD BC,ENDPAT-PATCH
        LDIR
        CALL 0B300H
'''
if mode!='base':
    init+='''        LD HL,ISR
        LD DE,0B1B1H
        LD BC,ISRSTOP-ISR
        LDIR
'''
s=s[:a]+init+s[b:]
recv=f'''        PUSH AF
        PUSH HL
POLL:   IN A,({128 if rc else 0})
        AND 1
        JR Z,DONE
        IN A,({129 if rc else 1})
        LD HL,0B280H
        INC (HL)
        LD L,(HL)
        SET 7,L
        LD (HL),A
        LD A,188
        OUT (115),A
        JR POLL
DONE:   POP HL
        POP AF
'''
handler=recv+('''        EI
        RETI
''' if bridge else '''        LD HL,(041BH)
        RET
''')
if periodic and rc:
    handler='''        IN A,(128)
        AND 1
        JR Z,SKIP
        LD (0B270H),SP
        LD SP,0B400H
        LD A,50
        OUT (120),A
        LD HL,(0038H)
        LD (0B272H),HL
        LD HL,(003AH)
        LD (0B274H),HL
        LD HL,(07810H)
        LD (0038H),HL
        LD HL,(07812H)
        LD (003AH),HL
        LD A,63
        OUT (123),A
        EI
        NOP
        DI
        LD A,55
        OUT (123),A
        LD A,50
        OUT (120),A
        LD A,51
        OUT (121),A
        LD HL,(0B272H)
        LD (0038H),HL
        LD HL,(0B274H)
        LD (003AH),HL
        LD A,64
        OUT (120),A
        LD SP,(0B270H)
SKIP:   LD HL,(041BH)
        RET
'''
if mode=='base':handler='        RET\n'
patch=f'''PATCH:  LD A,{meta}
        OUT ({port}),A
        LD HL,({hook})
        LD DE,01B2AH
        OR A
        SBC HL,DE
        JR NZ,BADPAT
        LD A,({hook+2})
        CP 4
        JR NZ,BADPAT
        LD A,0CDH
        LD ({hook}),A
        LD HL,0B1B1H
        LD ({hook+1}),HL
        JR BACK
BADPAT: HALT
BACK:   LD A,{app}
        OUT ({port}),A
        RET
UNPAT:  LD A,{meta}
        OUT ({port}),A
        LD HL,01B2AH
        LD ({hook}),HL
        LD A,4
        LD ({hook+2}),A
        JR BACK
ENDPAT:
''' if periodic else ''
s=s[:s.index('ISR:')]+patch+'ISR:\n'+handler+'ISRSTOP:\n'+s[s.index('FAIL:'):]
s=s.replace('        LD A,181\n        OUT (115),A\n        EI\n        NOP\n        NOP\n        DI','')
s=s.replace('        LD (MARK),A','        LD (MARK),A')
s=s.replace('        OUT (115),A\n        POP AF\n        CALL STATUS','''        OUT (115),A
        CALL DRAIN
        POP AF
        CALL STATUS''')
s=s.replace('FAIL:   LD DE,BAD','''DRAIN:  LD A,(0B280H)
        OR A
        JR Z,NATIVE
        LD B,A
        LD HL,0B281H
NEXTQ:  LD A,(HL)
        OUT (115),A
        INC HL
        DJNZ NEXTQ
        XOR A
        LD (0B280H),A
NATIVE: LD C,11
        CALL 5
        OR A
        JR Z,EMPTY
        LD C,6
        LD E,255
        CALL 5
        OUT (115),A
        JR NATIVE
EMPTY:  LD A,187
        OUT (115),A
        RET
FAIL:   LD DE,BAD''')
s=s.replace('        IM 1\n        LD A,(OLDI)\n        LD I,A',('        IM 1\n        LD A,(OLDI)\n        LD I,A' if bridge else ''))
if periodic:s=s.replace('EXIT:   DI','EXIT:   DI\n        PUSH DE\n        CALL 0B300H+UNPAT-PATCH\n        POP DE')
if periodic:s=s.replace('JR FAIL','JP FAIL')
p.write_text(s)
subprocess.run(['z80asm','-fb','-owide.bin','wide.mac'],check=True)
