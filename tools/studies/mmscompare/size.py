from pathlib import Path
from check_banked_calls import assemble
def build(w,rc):
    args=dict(WIN=0xff4f,PORTM=120 if rc else 21,HOME=50 if rc else 0,META=60 if rc else 3,START=0x1000)
    src=Path('core.mac').read_text()
    if rc:
        src=src.replace('        LD HL,BASE\n        LD DE,POS\n        LDIR\n        POP DE\n        LD HL,POS','        POP DE\n        LD HL,BASE').replace('        LD BC,(SPAN)\n        SBC HL,BC','        LD BC,(TAKE)\n        SBC HL,BC').replace('POS EQU 0FF66H','POS EQU 057F9H')
        # libz80 wraps the FFFFh subtrahend before accounting for borrow.
        # Match the original explicit zero-span path. RC ENTER is a RET.
        src=src.replace('COUNT:  CALL ENTER\n        LD HL,0','COUNT:  LD HL,0')
        src=src.replace('        LD DE,(SPAN)\n        PUSH HL','        LD DE,(SPAN)\n        LD A,D\n        OR E\n        JR Z,HIT\n        PUSH HL').replace('        DEC DE\n        SCF\n        SBC HL,DE','        SBC HL,DE')
        del args['WIN']
        src=src[:src.index('ENTER:')]+ 'ENTER:  RET\nWIN:\n'+src[src.index('COPY:'):]
        src=src.replace('MOVE:   OUT (24),A','''MOVE:   JR C,UPPER
        OUT (118),A
        JR MOVING
UPPER:  OR A
        OUT (119),A
MOVING:''')
        src=src.replace('        LD A,H\n        LD H,L','''        LD A,L
        ADD A,A
        LD A,H
        RLA
        RES 7,L
        PUSH AF
        LD H,L''').replace('FROM:   JP WIN','FROM:   POP AF\n        JP WIN')
    return assemble(w,'z80asm','mms',''.join(f'{k} EQU {v}\n' for k,v in args.items())+src,0x5600)[0]
if __name__=='__main__':
    for r in [False,True]:print(len(build(Path.cwd(),r)))
