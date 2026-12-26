import os
from pathlib import Path as P
if os.environ.get('ROOM'):
    d=P('dispatch.mac')
    code=d.read_text()
    for lower in (0x90,0x91):
        orig=f'CP 0{lower:X}H\n        JP C,INVALID\n        CP 0FDH'
        assert code.count(orig)==1
        code=code.replace(orig,f'SUB 0{lower:X}H\n        CP 0{0xfd-lower:X}H')
        for a in range(256):
            assert (lower<=a<253)==(((a-lower)&255)<253-lower)
    d.write_text(code.replace('BACKUP+64','BACKUP+70').replace('BACKUP: DS 64','BACKUP: DS 70'))
