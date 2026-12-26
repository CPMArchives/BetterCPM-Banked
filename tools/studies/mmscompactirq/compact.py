from pathlib import Path
import os,sys,subprocess
p=Path('wide.mac')
s=p.read_text()
rc=sys.argv[1]=='rc'
# The emulator supplies 78h on RC and FFh on cpmsim.
v=int(os.environ.get('RCV','78'),16) if rc else 255
assert v in (120,255)
pairs=[120,255] if os.getenv('PAIR') else [v]
# Keep real pointer words distinct from any uniform-byte IM 2 table.
a=s.index('        LD HL,0B000H')
b=s.index('        LD HL,ISR',a)
s=s[:a]+'''        LD HL,0B091H
'''+''.join(f'        LD (0B0{i:02X}H),HL\n' for i in pairs)+s[b:]
s=s.replace('LD DE,0B1B1H','LD DE,0B091H').replace('        LDIR\n        LD A,1\n        LD (0B820H)', '''        LDIR
        LD A,0B0H
        LD I,A
        IM 2
        LD A,1
        LD (0B820H)''')
s=s.replace('        INC (HL)\n        LD L,(HL)','''        BIT 4,(HL)
        JR NZ,POLL
        INC (HL)
        LD L,(HL)''')
s=s.replace('JR FAIL','JP FAIL')
assert s.count('IM 2')==1 and 'LD BC,256\n' not in s and 'BIT 4' in s
p.write_text(s)
subprocess.run(['z80asm','-fb','-lcompact.lst','-owide.bin','wide.mac'],check=True)
