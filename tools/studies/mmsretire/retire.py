from pathlib import Path
import sys
def change(f,a,b):
 p=Path(f)
 s=p.read_text()
 assert a in s,a
 p.write_text(s.replace(a,b))
change('services.mac','TRANSFER: CALL QUERY','TRANSFER: CALL CANPASS')
change('services.mac','LD (IX+0),0\n        JP TRIM','JP RETIRE')
change('dispatch.mac','TEMPLATE:', '''CANPASS: CALL QUERY
        RET C
        LD A,(IX+1)
        CP 255
        CCF
        RET
; A reserved descriptor with owner zero is a tombstone. Never trim past it.
RETIRE: LD A,(IX+1)
        ADD A,1
        LD A,0
        RRA
        LD (IX+0),A
        JP TRIM
TEMPLATE:''')
if sys.argv[1]=='cp':
 change('gen.py','0x78c','0x7a5')
 change('gen.py','0xf8c','0xfa5')
 change('cp.mac','0F8CH','0FA5H')
if sys.argv[1]=='rc':
 change('run.py','0x4dd2-rc','0x4dd2-2*rc')
change('gen.py','+probe)',"+probe+Path('../exhaust.mac').read_text())")
