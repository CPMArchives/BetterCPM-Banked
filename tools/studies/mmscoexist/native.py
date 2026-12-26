from pathlib import Path as P
import sys,os
cp=sys.argv[1]=='cp'
p=P('edge.mac')
s=p.read_text()
window=65359 if cp else 65073
setup='''        LD A,I
        PUSH AF
        LD HL,0D000H
        LD DE,0D001H
        LD BC,256
        LD (HL),0D1H
        LDIR
        LD HL,GUARDED
        LD DE,0D280H
        LD BC,GSTOP-GUARDED
        LDIR
        XOR A
        LD (0D200H),A
'''
if cp:
 setup+='''        LD HL,TICKISR
        LD DE,0D1D1H
        LD BC,ISRSTOP-TICKISR
        LDIR
'''
else:
 setup+='''        LD A,51
        OUT (121),A
        LD HL,07810H
        LD DE,0D1D1H
        LD BC,4
        LDIR
        LD A,53
        OUT (121),A
        LD A,(0D1D1H)
        CP 0CDH
        JP NZ,BAD
'''
setup+='''        LD A,0D0H
        LD I,A
        IM 2
'''
for i in (0,4):
 a=s.index('        LD A,I\n',s.index('        LD A,%d\n'%(224 if i==0 else 226)))
 b=s.index('        LD A,%d\n'%(225 if i==0 else 227),a)
 block=''
 for j in ([0,1,2,3] if i==0 else [4,5]):
  block+=setup+f'''        LD A,{180+j}
        OUT (115),A
'''+('''        EI
        LD BC,10000
WAIT%d:  DEC BC
        LD A,B
        OR C
        JR NZ,WAIT%d
        DI
'''%(j,j) if j<2 else '        CALL SPECIAL\n')+'''        LD A,186
        OUT (115),A
        IM 1
        POP AF
        LD I,A
        CALL DRAIN
        LD A,187
        OUT (115),A
'''
 s=s[:a]+block+s[b:]
s=s[:s.index('TICKISR:')]+'''TICKISR:PUSH AF
        LD A,188
        OUT (115),A
        POP AF
        EI
        RETI
ISRSTOP:
DRAIN:  LD HL,%d
        LD DE,0AB00H
        LD B,128
WCHK:   LD A,(DE)
        CP (HL)
        JP NZ,BAD
        INC HL
        INC DE
        DJNZ WCHK
        LD B,200
NEXTIN: PUSH BC
        LD C,11
        CALL 5
        OR A
        JR Z,EMPTYIN
        LD C,6
        LD E,255
        CALL 5
        OUT (115),A
        POP BC
        DJNZ NEXTIN
        JP BAD
EMPTYIN:POP BC
        LD HL,%d
        LD DE,0AB00H
        LD BC,128
        LDIR
        RET
FINISHED:
'''%(window,window)
p.write_text(s)
if not cp and sys.argv[2]!='direct':
 old=P('baseirq.mac').read_text()
 handler=old[old.index('TICKISR:'):old.index('FINISHED:')]
 handler=handler.replace('        OUT (115),A\n        PUSH HL','''        PUSH HL''').replace('        LD L,A\n        INC A','''        CP 128
        JR C,ROOM
        LD A,193
        OUT (115),A
        POP AF
        POP HL
        JR RECV
ROOM:   LD L,A
        INC A''')
 s=s[:s.index('TICKISR:')]+handler+s[s.index('DRAIN:'):]
 copy=old[old.index('        LD HL,RECV'):old.index('        LD HL,GUARDED')]
 s=s.replace(setup,setup[:setup.index('        LD A,51')]+copy+'''        XOR A
        LD (0D201H),A
        LD A,0D0H
        LD I,A
        IM 2
''')
 s=s.replace('        CALL DRAIN','        CALL PUBLISH\n        CALL DRAIN')
 s=s.replace('FINISHED:', '''PUBLISH: LD A,(0D201H)
        OR A
        RET Z
        LD C,A
        LD B,0
        LD A,60
        OUT (121),A
        LD HL,0D300H
        LD DE,04500H
        LDIR
        LD A,51
        OUT (121),A
        LD HL,(07804H)
        LD DE,07839H
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD HL,(07807H)
        LD DE,07847H
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD A,(0D201H)
        LD (STOP+1),A
        LD HL,HOOK
        LD DE,07AD0H
        LD BC,HEND-HOOK
        LDIR
        LD HL,07AD0H
        LD (07807H),HL
        LD HL,07AD4H
        LD (07804H),HL
        LD A,53
        OUT (121),A
        RET
HOOK:   LD A,1
        OR A
        RET
        PUSH HL
        LD A,60
        OUT (120),A
POSN:   LD HL,0500H
        LD A,(HL)
        PUSH AF
        INC L
        LD A,L
        LD (07AD0H+POSN-HOOK+1),A
STOP:   CP 0
        JR NZ,MORE
        LD HL,07839H
        LD (07804H),HL
        LD HL,07847H
        LD (07807H),HL
MORE:   LD A,50
        OUT (120),A
        POP AF
        POP HL
        RET
HEND:
FINISHED:''')
 p.write_text(s)
if sys.argv[2].startswith('exit'):
 assert os.environ['BURST']=='4'
 s=p.read_text()
 k=s.index('        CALL DRAIN',s.index('        LD A,185\n'))
 p.write_text(s[:k]+s[k+len('        CALL DRAIN\n'):])
 q=P('run.py')
 r=q.read_text()
 r=r.replace('   while data:=conn.read(1):','''   pos=0
   while data:=conn.read(1):
    if pos>=23:data=b'BIG\\r'[pos-23:pos-22]
    pos=(pos+1)%27''')
 assert 'pos>=23' in r
 q.write_text(r.replace("   run('mmspages','MMS PASS')","""   run('mmspages','MMS PASS')
   t.expect('PASS 64512 through FCFFh',30)
   t.expect(prompt,30)"""))
