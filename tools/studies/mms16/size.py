from pathlib import Path
from check_banked_calls import assemble

def build(w,rc,case):
    stock=case=='stock'
    meta=(34 if rc else 3) if stock else (64 if rc else 12)
    top={'stock':2,'budget':45 if rc else 39,'expanded':64}[case]
    args=dict(WIN=0xff4f,PORTM=120 if rc else 21,HOME=50 if rc else 0,
              META=meta,BASE=meta+5,TOP=top)
    src=Path('core.mac').read_text()
    if rc:
        del args['WIN']
        src=src[:src.index('ENTER:')]+ 'ENTER:  RET\nWIN:\n'+src[src.index('COPY:'):]
    else:
        # 256 units in the lower 32 KiB of each cpmsim bank.
        src=src[:src.index('        LD A,L\n        ADD A,A')]+'''        LD A,H
        ADD A,BASE
'''+src[src.index('        SRL L'):]
    code=assemble(w,'z80asm','mms',''.join(f'{k} EQU {v}\n' for k,v in args.items())+src,0x5600)[0]
    return code,top*256
