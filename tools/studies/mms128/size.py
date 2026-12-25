from pathlib import Path
from check_banked_calls import assemble
def build(w,rc,wide):
 args=dict(WIN=0xfc22 if rc else 0xff4f,PORTM=120 if rc else 21,HOME=50 if rc else 0,META=((34 if rc else 4) if wide else (60 if rc else 3)),NP=239 if wide else 56,EXTRA=36 if rc else 5,STRIDE=128 if rc else 255)
 src=Path('core.mac').read_text()
 if rc:
  del args['WIN']
  src=src[:src.index('ENTER:')]+ 'ENTER:  RET\nWIN:\n'+src[src.index('COPY:'):]
 return assemble(w,'z80asm','mms',''.join(f'{k} EQU {v}\n' for k,v in args.items())+src,0x5600)[0]
if __name__=='__main__':print(len(build(Path.cwd(),False,False)))
