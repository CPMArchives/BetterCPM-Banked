from pathlib import Path
import subprocess
p=Path('wide.mac')
s=p.read_text()
a='        CALL SNAP\n        LD A,(MARK)'
b='        CALL ENTER\n        PUSH AF'
assert s.count(a)==s.count(b)==1
s=s.replace(a,'''        CALL SNAP
        LD HL,05AA5H
        LD (0AFFAH),HL
        LD (0AFF8H),HL
        LD (0AFF6H),HL
        LD A,(MARK)''')
s=s.replace(b,'''        CALL ENTER
        LD B,A
        LD DE,05AA5H
'''+''.join(f'''        LD HL,(0{addr:X}H)
        OR A
        SBC HL,DE
        JR NZ,CHANGED
''' for addr in (0xaffa,0xaff8,0xaff6))+'''        LD A,248
        JR CHECKED
CHANGED:LD A,239
CHECKED:OUT (115),A
        LD A,B
        PUSH AF''')
p.write_text(s)
subprocess.run(['z80asm','-fb','-owide.bin','wide.mac'],check=True)
