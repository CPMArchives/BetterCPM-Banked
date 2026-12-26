from pathlib import Path
from check_banked_calls import assemble
def build(w,rc):
    args=dict(WIN=0xff4f,PORTM=120 if rc else 21,HOME=50 if rc else 0,META=255,MAPPED=119 if rc else 24,CAP=63)
    src=Path('core.mac').read_text()
    if rc:
        src=src.replace('        LD HL,BASE\n        LD DE,POS\n        LDIR\n        POP DE\n        LD HL,POS','        POP DE\n        LD HL,BASE').replace('        LD BC,(SPAN)\n        SBC HL,BC','        LD BC,(TAKE)\n        SBC HL,BC').replace('POS EQU 0FF66H','POS EQU 057F9H')
        src=src.replace("        CPL\n        LD L,A\n        LD A,H","        XOR 127\n        LD L,A\n        LD A,H")
        del args['WIN']
        src=src[:src.index('ENTER:')]+ 'ENTER:  RET\nWIN:\n'+src[src.index('COPY:'):]
        src=src.replace('MOVE:   OUT (24),A','''MOVE:   JR C,UPPER
        OUT (118),A
        JR MOVING
UPPER:  OUT (119),A
MOVING:''')
        src=src.replace('        LD A,H\n        SRL L','''        LD A,L
        ADD A,A
        LD A,H
        RLA
        RES 7,L
        PUSH AF
        SRL L''').replace('FROM:   CALL WIN','FROM:   POP AF\n        CALL WIN')
    return assemble(w,'z80asm','mms',''.join(f'{k} EQU {v}\n' for k,v in args.items())+src,0x5600)[0]
if __name__=='__main__':
    for r in [False,True]:print(len(build(Path.cwd(),r)))
