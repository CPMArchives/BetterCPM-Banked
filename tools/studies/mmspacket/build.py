from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
parent=root.parent/'mmsbuffers'
s=(parent/'build.py').read_text().replace("root/'move.mac'","root.parent/'mmsburst/move.mac'")
s=s.replace('0x3b0','0x39c').replace('944','924').replace('80]', '100]').replace('[80:]', '[100:]')
exec(compile(s,str(parent/'build.py'),'exec'))
p=P('dispatch.mac')
s=p.read_text().replace('        JR NC,NOHIGH','        JP NC,NOHIGH')
a=s.index("        LD L,A\n        LD H,01DH")
b=s.index("        LD HL,(LEFT)",a)
s=s[:a]+s[a:b].replace("LD L,A","LD E,A").replace("LD H,01DH","LD D,01DH").replace("SUB L","SUB E").replace("        EX DE,HL\n","")+s[b:]
p.write_text(s)
# Preserve all 128 bytes in both directions. BC is always exactly 128 here.
fast='FAST128:LDI\n        LDI\n        LDI\n        LDI\n        JP PE,FAST128\n        RET\n'
if rc:
 s=s.replace('TEMPLATE:',fast+'TEMPLATE:')
else:
 f=P('prefix.mac')
 f.write_text(f.read_text().replace('        DS 0400H-$',fast+'        DS 0400H-$'))
for dest in ('SHADOW','WINDOW'):
 old='        LD DE,'+dest+'\n        LD BC,128\n        LDIR'
 assert old in s
 s=s.replace(old,old[:-4]+'CALL FAST128',1)
p.write_text(s)
