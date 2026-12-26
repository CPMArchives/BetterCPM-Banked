from pathlib import Path as P
import os,subprocess
width=int(os.environ['FRAME'])
assert width in (4,12,14,16,20,22)
p=P('wide.mac')
s=p.read_text()
more=['BC','DE','HL','IX','IY','AF','BC','DE','HL'][:(width-4)//2]
s=s.replace('ISR:    PUSH AF\n','ISR:    PUSH AF\n'+''.join('        PUSH '+r+'\n' for r in more)).replace('        OUT (115),A\n        POP AF\n        EI','        OUT (115),A\n'+''.join('        POP '+r+'\n' for r in reversed(more))+'        POP AF\n        EI')
assert s.count('ISR:    PUSH AF')==1
p.write_text(s)
subprocess.run(['z80asm','-fb','-otarget.bin','wide.mac'],check=True)
if width==4: assert P('target.bin').read_bytes()==P('wide.bin').read_bytes()
P('wide.bin').write_bytes(P('target.bin').read_bytes())
# Check the live switcher bytes on every marked return, then restore the
# reference after a mismatch so subsequent probes remain independent.
s=s.replace('        LD (MARK),A','''        LD HL,0FD4EH
        LD DE,0B100H
        LD BC,52
        LDIR
        LD (MARK),A''').replace('        CALL ENTER\n        PUSH AF','''        CALL ENTER
        PUSH AF
        LD HL,0FD4EH
        LD DE,0B100H
        LD B,52
EDGE:   LD A,(DE)
        CP (HL)
        JR NZ,MISS
        INC HL
        INC DE
        DJNZ EDGE
        JR CLEAN
MISS:   LD A,199
        OUT (115),A
        LD HL,0B100H
        LD DE,0FD4EH
        LD BC,52
        LDIR
CLEAN:''')
assert s.count('EDGE:')==1
p.write_text(s)
subprocess.run(['z80asm','-fb','-owide.bin','wide.mac'],check=True)
exec((P(__file__).parent/'room.py').read_text())
