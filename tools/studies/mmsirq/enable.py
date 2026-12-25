from pathlib import Path as P
import sys
cp=sys.argv[1]=='cp'
f=P('edge.mac')
s=f.read_text()
# Replace both IM1 controls with an IM2 vector in transient common memory.
for n in (180,184):
 a=s.index('        LD HL,(38H)')
 b=s.index('        LD A,'+str(n),a)
 s=s[:a]+"""        LD A,I
        PUSH AF
        LD HL,0D000H
        LD DE,0D001H
        LD BC,256
        LD (HL),0D1H
        LDIR
        LD HL,TICKISR
        LD DE,0D1D1H
        LD BC,ISRSTOP-TICKISR
        LDIR
        LD HL,GUARDED
        LD DE,0D280H
        LD BC,GSTOP-GUARDED
        LDIR
        XOR A
        LD (0D200H),A
        LD A,0D0H
        LD I,A
        IM 2
"""+s[b:]
s=s.replace('''        POP AF
        LD (3AH),A
        POP HL
        LD (38H),HL''','''        IM 1
        POP AF
        LD I,A''')
for i in range(6):
 key=f'        LD A,{180+i}\n'
 s=s.replace(key,'        XOR A\n        LD (0D201H),A\n'+key)
 if i>=2:
  key=f'        LD A,{180+i}\n        OUT (115),A\n        CALL REPORT\n'
  s=s.replace(key,key+'''        LD A,(0D201H)
        CP %d
        JP NZ,BAD
        LD HL,0D300H
        LD B,A
        LD A,65
QCHECK%d: CP (HL)
        JP NZ,BAD
        INC A
        INC HL
        DJNZ QCHECK%d
'''%(16 if i%2 else 1,i,i))
# Only measured reports use the opt-in gate. Keep the original REPORT for other fixtures.
a=s.index('REPORT: LD A,165')
b=s.index('ROW:',a)
special=s[a:b].replace('REPORT:', 'SPECIAL:').replace('CALL OWNERS','''LD C,14
                LD HL,@dispatch
                CALL 0D280H
                DI
                PUSH AF
                XOR A
                LD (0D200H),A
                POP AF''')
s=s[:a].replace('CALL REPORT','CALL SPECIAL',4)+special+s[a:]
s=s[:s.index('TICKISR:')]+'''GUARDED:LD A,(0D200H)
        OR A
        SCF
        RET NZ
        INC A
        LD (0D200H),A
        LD DE,0AA00H
        EI
        LD A,%d
        JP %d
GSTOP:
TICKISR:PUSH AF
        PUSH BC
        PUSH HL
        LD A,(0D200H)
        OR A
        JR Z,NOPROBE
        LD C,11
        CALL 0D280H
        LD A,191
        JR C,REFUSED
        INC A
REFUSED:OUT (115),A
NOPROBE:CALL 0D230H
        LD A,188
        OUT (115),A
        POP HL
        POP BC
        POP AF
        EI
        RETI
ISRSTOP:
RECV:   IN A,(%d)
        BIT 0,A
        RET Z
%s        IN A,(%d)
        OUT (115),A
        PUSH HL
        PUSH AF
        LD A,(0D201H)
        LD L,A
        INC A
        LD (0D201H),A
        LD H,0D3H
        POP AF
        LD (HL),A
        POP HL
        JR RECV
RXSTOP:
FINISHED:
'''%(3 if cp else 60,65522 if cp else 64911,0 if cp else 128,'' if cp else '        BIT 5,A\n        JR Z,GOODRX\n        LD A,189\n        OUT (115),A\nGOODRX: NOP\n',1 if cp else 129)
s=s.replace('        LD HL,TICKISR','''        LD HL,RECV
        LD DE,0D230H
        LD BC,RXSTOP-RECV
        LDIR
        LD HL,TICKISR''')
assert s.count('CALL SPECIAL')==4
f.write_text(s)
p=P('gen.py')
p.write_text(p.read_text().replace("return Path(file+'.mac').read_text()", """return Path(file+'.mac').read_text().replace('@dispatch',str(sym['DISPATCH']))"""))
if cp:
 # Use the last byte in the overlay and 14 of 16 bytes before PREP.
 q=P('cp.mac')
 q.write_text(q.read_text().replace('JP 013C6H','JP 013B8H').replace('        OR A\n        RET','        JP 013BFH'))
 p.write_text(p.read_text().replace('origin(0x13c6)+',"""origin(0x13b8)+'''        LD A,I
        DI
        PUSH AF
        JP 013C6H
        POP AF
        JP PO,OFFIRQ
        EI
OFFIRQ: OR A
        RET
'''+""").replace(',0x13c6)',',0x13b8)').replace('<=0xbc6','<=0xbb8').replace('ljust(0xbc6','ljust(0xbb8'))
if sys.argv[2]=='stress':
 f.write_text(f.read_text().replace("        CP 16\n","        CP 128\n").replace("        INC A\n        INC HL\n        DJNZ QCHECK","        AND 15\n        ADD A,65\n        INC HL\n        DJNZ QCHECK"))
