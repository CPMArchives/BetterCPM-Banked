from pathlib import Path as P
import os
p=P('run.py')
s=p.read_text().replace("  t.close();","  shutil.copyfile(w/'routes','routes')\n  t.close();")
p.write_text(s)
if os.getenv('MARKED'):quit()
a=s.index(' a[x+0x13f1:')
b=s.index(' pre=bytes',a)
s=s[:a]+""" assert a[x+0x4017:x+0x402b]==bytes.fromhex('3122fcf5dd2a1a41fd2a1c41af32f8fb3cc35bfb')
"""+s[b:]
s=s.replace("bytes(4)+bytes.fromhex('c35bfb')+bytes(12)","bytes(19)")
p.write_text(s)
p=P('gen.py')
s=p.read_text()
a=s.index('        LD (013FFH),A',s.index('PATCH:  CP 190'))
b=s.index('PLIMIT:',a)
s=s[:a]+'''        LD SP,0FC22H
        PUSH AF
        LD IX,(0411AH)
        LD IY,(0411CH)
        XOR A
        LD (0FBF8H),A
        JP 057ECH
'''+s[b:]
p.write_text(s)
