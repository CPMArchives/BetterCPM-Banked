from pathlib import Path
def generate():
 s=Path('test.mac').read_text()
 head=s[:s.index('        LD A,(082H)')]+'''        LD A,(082H)
        LD (CMD),A
        LD A,(080H)
        LD E,A
        ; @enter@
        LD A,201
        OUT (115),A
        LD A,E
        OR A
        JP NZ,RESUME
        LD HL,0
        LD IX,TARGETS
GROW:   LD E,(IX+0)
        LD D,(IX+1)
        OR A
        SBC HL,DE
        ADD HL,DE
        JR Z,MEASURE
        PUSH HL
        LD A,1
        LD BC,1
        CALL 05603H
        POP HL
        JP C,BAD
        INC HL
        JR GROW
MEASURE: LD (N),HL
        OUT (115),A
        OUT (115),A
        OUT (115),A
        LD HL,01000H
        LD DE,01100H
        LD BC,128
        OUT (115),A
        LDIR
        OUT (115),A
'''
 # calibration uses application common space
 head=head.replace('LD HL,01000H','LD HL,0A100H').replace('LD DE,01100H','LD DE,0B100H')
 for op in ('count','writeFirst','readFirst','writeLast','readLast','dropLast','append','dropFirst','front'):
  entry={'count':15,'write':12,'read':9,'drop':6,'append':3,'front':3}[op.replace('First','').replace('Last','')]
  head+=('        LD HL,(N)\n        DEC HL\n' if 'Last' in op else '        LD HL,0\n')
  head+=f'''        LD BC,{int(entry==3)}
        LD DE,0A101H
        LD A,1
        OUT (115),A
        CALL {0x5600+entry}
        OUT (115),A
        JP C,BAD
'''
 head+='''        INC IX
        INC IX
        LD HL,(N)
        LD A,H
        CP 2
        JP NZ,GROW
        JP DONE
N:      DW 0
TARGETS: DW 1,8,32,128,256,512
'''
 return head+s[s.index('RESUME:'):s.index('        LD HL,512\nSHRINK:')]+'''        LD A,(CMD)
        AND 0DFH
        CP 046H
        JP NZ,DONE
'''+Path('fragment.mac').read_text()+'''DONE:   LD DE,OK
        JR EXIT
'''+s[s.index('BAD:    LD DE,FAIL'):].replace('EXIT:   ; @leave@','EXIT:   LD A,202\n        OUT (115),A\n        ; @leave@')
