"""Unchanged SDK mapping probe and additional extension/64 KiB coverage."""
from reduced import *
sys.path.insert(0,str(ROOT/'sdk/banked'))
from leaf import group,package
def patch(src,dest,rc,peak):
    raw=src.read_bytes();a=bytearray(raw[1024:] if rc else raw)
    with TemporaryDirectory() as tmp:
        w=Path(tmp)
        def guest(name,s,origin=256):
            d=assemble(w,'z80asm',name,s,origin)[0]
            if origin==0xc000:d=bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(d))+bytes.fromhex('edb0c300c0')+d
            put(a,name.upper().ljust(8).encode()+b'COM',d)
        sdk=ROOT/'sdk/banked'
        code=assemble(w,'z80asm','leaf',(sdk/'counter.mac').read_text().replace('HL,52','HL,436'),0)[0]
        modules=[bytes(package('PLUGIN'+i,'ZZZ'+i,code,1,large=True)) for i in 'ABCDEFGH']
        put(a,b'SEVEN   RSX',group(modules[:7]))
        put(a,b'EIGHT   RSX',modules[7])
        guest('last',(sdk/'client.mac').read_text().replace("'TICK'","'ZZZG'"))
        guest('nest',(ROOT/'tools/shell13/nest.mac').read_text().replace('        INCLUDE shell.inc',(sdk/'shell/shell.inc').read_text()))
        map=(sdk/'mms/map.mac').read_text()
        for f in ['mms.inc','calls.inc']:map=map.replace('        INCLUDE '+f,(sdk/'mms'/f).read_text())
        guest('sdkmap',map)
        # SDK discovery plus a conventional fallback when no usable memory exists.
        s=(SRC/'free.mac').read_text().replace('LD HL,0A011H','LD HL,(0A00EH)\n        LD DE,(0A010H)\n        LD A,H\n        OR L\n        OR D\n        OR E\n        JR Z,ABSENT\n        LD HL,0A011H').replace('MMS unavailable','Conventional TPA fallback')
        guest('fallback',s)
        if peak:
            s=(SRC/'rc/sweep.mac').read_text()
            # Use an exact 64 KiB request instead of MAXALLOC; preserve production
            # whole-object write and separate reread implementation.
            start=s.index('        LD DE,MAX\n')
            end=s.index('        LD HL,MAX\n',start)
            s=s[:start]+'''        LD HL,0000AH
        LD (MAX),HL
        LD HL,0
        LD (MAX+2),HL
        INC HL
        LD (MAX+4),HL
        LD DE,MAX
        LD C,190
        CALL 5
        CP 9
        JP Z,NO64
        OR A
        JP NZ,BAD
'''+s[end:]
            s=s.replace('FAIL:   DB', 'NO64:   LD DE,NO64MSG\n        JP PRINT\nNO64MSG: DB \'64 KiB refused: SPACE$\'\nFAIL:   DB')
            guest('need64',s,0xc000)
    dest.write_bytes((raw[:1024] if rc else b'')+a)
if __name__=='__main__':patch(Path(sys.argv[1]),Path(sys.argv[2]),bool(int(sys.argv[3])),int(sys.argv[4]))
