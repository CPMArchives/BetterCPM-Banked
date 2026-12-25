# Split the private transfer at the point a checked physical unit is known.
from pathlib import Path
from check_banked_calls import assemble
def build(w,rc):
    args=dict(WIN=0xff4f,PORTM=120 if rc else 21,HOME=50 if rc else 0,META=60 if rc else 3,START=0x1000)
    src=Path('core.mac').read_text()
    src=src[:src.index('MOVE:')]+src[src.index('CEND:'):]
    src=src[:src.index('        LD A,E\n        ADD A,07FH')]+'''        OR A
        RET
'''+src[src.index('LIMIT:'):]
    if not rc:src=src.replace("POS EQU 0FF66H","POS EQU 0FF5EH")
    if rc:
        src=src.replace('        LD HL,BASE\n        LD DE,POS\n        LDIR\n        POP DE\n        LD HL,POS','        POP DE\n        LD HL,BASE').replace('        LD BC,(SPAN)\n        SBC HL,BC','        LD BC,(TAKE)\n        SBC HL,BC').replace('POS EQU 0FF66H','POS EQU 057F9H')
        src=src.replace('COUNT:  CALL ENTER\n        LD HL,0','COUNT:  LD HL,0')
        src=src.replace('        LD DE,(SPAN)\n        PUSH HL','        LD DE,(SPAN)\n        LD A,D\n        OR E\n        JR Z,HIT\n        PUSH HL').replace('        DEC DE\n        SCF\n        SBC HL,DE','        SBC HL,DE')
        del args['WIN']
        src=src[:src.index('ENTER:')]+ 'ENTER:  RET\nWIN:\n'+src[src.index('COPY:'):]
    return assemble(w,'z80asm','mms',''.join(f'{k} EQU {v}\n' for k,v in args.items())+src,0x5600)[0]
