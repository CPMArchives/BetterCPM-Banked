from pathlib import Path as P
import sys
v=sys.argv[1]
cp=v=='cp'
f=P('run.py')
s=f.read_text().replace(' t=Terminal', '''
 import threading
 os.mkfifo(w/"tx")
 os.mkfifo(w/"rx")
 (w/'auxiliaryin.txt').write_bytes(b'abcdef')
 def feeder():
  with open(w/"tx","rb",0) as conn,open(w/"rx","wb",0) as ack:
   while data:=conn.read(1):
    assert os.write(t.master,data)==1
    ack.write(b'.')
 t=Terminal''').replace(" prompt=r", " threading.Thread(target=feeder,daemon=True).start()\n prompt=r").replace("  if (w/'watch')", "  if (w/'events').exists():shutil.copyfile(w/'events',tag+'.events')\n  if (w/'watch')")
f.write_text(s)
f=P('edge.mac')
s=f.read_text()
def trial(i):
 return f"""        LD A,{180+i}
        OUT (115),A
"""+("""        EI
        LD BC,30000
POLL%d:  CALL RECV
        DEC BC
        LD A,B
        OR C
        JR NZ,POLL%d
        DI
"""%(i,i) if i<2 else '        CALL REPORT\n')+"""        LD A,186
        OUT (115),A
        EI
        NOP
        LD B,32
DRAIN%d: CALL RECV
        DJNZ DRAIN%d
        DI
"""%(i,i)+('        IN A,(5)\n        OUT (115),A\n' if cp else '')+"""        LD A,187
        OUT (115),A
"""
for marker,first in [(224,0),(226,4)]:
 k=s.index('        CALL REPORT',s.index(f'LD A,{marker}'))
 s=s[:k]+"""        LD HL,(38H)
        PUSH HL
        LD A,(3AH)
        PUSH AF
        LD A,0C3H
        LD (38H),A
        LD HL,TICKISR
        LD (39H),HL
        IM 1
"""+''.join(trial(j) for j in range(first,first+ (4 if not first else 2)))+"""        POP AF
        LD (3AH),A
        POP HL
        LD (38H),HL
"""+s[k+len('        CALL REPORT\n'):]
f.write_text(s.replace("FINISHED:","")+"""
TICKISR:PUSH AF
        CALL RECV
        LD A,188
        OUT (115),A
        POP AF
        EI
        RETI
RECV:   IN A,(%d)
        BIT 0,A
        RET Z
%s        IN A,(%d)
        OUT (115),A
        RET
FINISHED:
"""%(0 if cp else 128,'' if cp else '        BIT 5,A\n        JR Z,GOODRX\n        LD A,189\n        OUT (115),A\nGOODRX: NOP\n',1 if cp else 129))
