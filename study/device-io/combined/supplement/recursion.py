"""Use an isolated resolver that requests the same missing command again."""
from pathlib import Path
s=(Path(__file__).parent/'rawcheck.py').read_text()
s=s.replace('from credit import Managed,Paste',"""cpm('cpmrm','boot.img','0:ecp.com')
put('ecp.com',asm('again',256,'''        LD DE,MSG
        LD C,9
        CALL 5
        LD DE,PACKET
        LD C,238
        CALL 5
        JP 0
MSG:    DB 'RESOLVER HIT',13,10,'$'
PACKET: DB 6,'AGAINX'
        DS 121,0'''))
from credit import Managed,Paste""")
start=s.index("        test('arm','PASS')")
end=s.index("\nfinally:",start)
s=s[:start]+"""        for i in range(2):
            text=test('againx','RESOLVER HIT')
            assert text.count('RESOLVER HIT')==1 and '?' in text
            test('write',' done')
            test('ver /v','BetterCP/M Banked')
            big()
        print('ECP ONE REPLACEMENT VERIFIED')
        sys.exit(0)
"""+s[end:]
exec(compile(s,'resolver','exec'))
