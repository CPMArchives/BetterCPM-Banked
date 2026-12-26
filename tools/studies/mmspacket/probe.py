from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
parent=root.parent/'mmsbuffers'
# Only vary client placement. Keep the timed instructions unchanged.
def adapt(s):
 return s.replace('LD DE,PACK+1\n        LD C,2','LD DE,0FC41H\n        LD C,2')
source=(parent/'probe.py').read_text().replace("root/'extra.mac'","parent/'extra.mac'").replace("(root/'probe.mac').read_text()","adapt((parent/'probe.mac').read_text())")
if sys.argv[2]=='irq':
 src=(root.parent/'mmsburst/irq.py').read_text()
 src=src[:src.index('src=')]+src[src.index('def instrument'):src.rindex('exec(compile')]
 exec(src)
 source=source.replace("adapt((parent/'probe.mac').read_text())","adapt(instrument(name))")
if sys.argv[2] not in ('aligned','control'):
 source=source.replace('0xe000,0xe000','0xe000,0xe0cf').replace('0xaa00,0xb000','0xabff,0xb000')
if sys.argv[2]=='sweep':
 source=source.replace("parent/'extra.mac'","root/'sweep.mac'")
if sys.argv[2] in ('short','control'):
 extra=(parent/'extra.mac').read_text().split('CASES:')[0]
 extra=extra.replace('LD BC,4096','LD C,(IX+2)\n        LD B,(IX+3)').replace('JP RUNCASE','INC IX\n        INC IX\n        JP RUNCASE')
 extra+='CASES:  DW 03FFFH,1,03FFFH,128,03FFFH,512\n        DW 0B001H,1,0B001H,128,0B001H,512,0\nREFUSALS:\n'
 source=source.replace("(parent/'extra.mac').read_text()","extra")
exec(compile(source,'probe.py','exec'))
