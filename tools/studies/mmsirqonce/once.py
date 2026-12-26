from pathlib import Path as P
import os
p=P('run.py')
s=p.read_text().replace("  t.close();", "  if (w/'pages').exists():shutil.copyfile(w/'pages','pages')\n  t.close();")
p.write_text(s)
if os.getenv('OLDPATH'):quit()
# Replace JP TOUSER by JP to conditional continuation, selected only by installed 190 route.
s=s.replace(" pre=bytes.fromhex('3e40d378cd361e3e32d378c9')",""" assert a[x+0x4028:x+0x402b]==bytes.fromhex('c35bfb')
 a[x+0x4028:x+0x402b]=bytes.fromhex('c3ec57')
 pre=bytes.fromhex('3af857b7ca5bfbd378c3361e00')""")
p.write_text(s)
p=P('gen.py')
s=p.read_text()
a=s.index('        EXX',s.index('PATCH:  CP 190'))
b=s.index('PLIMIT:',a)
s=s[:a]+'''        LD A,64
        LD (057F8H),A
        RET
'''+s[b:]
s=s.replace('        LD HL,{gate}\n        LD (64851),HL','        LD HL,{gate}+5\n        LD (64851),HL')
p.write_text(s)
p=P('dispatch.mac')
s=p.read_text()
a=s.index('PRESAVE:')
b=s.index('IRQLIMIT:',a)
s=s[:a]+'''PRESAVE:XOR A
        LD (057F8H),A
        LD HL,(0FBFDH)
        LD (SAVED),HL
        LD (SIX+2),IX
        LD (SIY+2),IY
        LD HL,0FD53H
        LD (0FBFDH),HL
        POP AF
        EX AF,AF'
        LD HL,API
        LD A,(0F412H)
        SUB 2
        OUT (121),A
        LD A,(0FD77H)
        OR A
        JP NZ,0FD5DH
        LD SP,0FD53H
        JP 0FD5DH
'''+s[b:]
p.write_text(s)
if os.getenv('FULLSLOT'):quit()
# The unused part of the dispatch slot gets a normal-return jump before installation.
p=P('run.py')
s=p.read_text().replace(" a[x+0x4028:x+0x402b]=bytes.fromhex('c3ec57')",""" assert a[x+0x13e8:x+0x1400]==bytes.fromhex('0e26c30060')+bytes(19)
 a[x+0x13f1:x+0x13f4]=bytes.fromhex('c35bfb')
 a[x+0x4028:x+0x402b]=bytes.fromhex('c3f113')""").replace("3af857b7ca5bfbd378c3361e00","3e40d378c3361e")
idx=s.rindex(" assert a[x+0x13e8:x+0x1400]")
s=s[:idx]+s[idx:].replace("bytes(19)","bytes(4)+bytes.fromhex('c35bfb')+bytes(12)",1)
p.write_text(s)
p=P('gen.py')
s=p.read_text()
a=s.index('        LD A,64',s.index('PATCH:  CP 190'))
b=s.index('PLIMIT:',a)
s=s[:a]+'''        LD (013FFH),A
        RET
        LD A,(013FFH)
        OR A
        JP Z,0FB5BH
        XOR A
        LD (013FFH),A
        JP 057ECH
        DB 0
'''+s[b:]
p.write_text(s)
p=P('dispatch.mac')
s=p.read_text().replace('PRESAVE:XOR A\n        LD (057F8H),A\n        LD HL,(0FBFDH)','PRESAVE:LD HL,(0FBFDH)')
p.write_text(s)
