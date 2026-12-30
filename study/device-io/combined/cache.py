"""Run copies of the actual linked adapters in the TPA with counted device stubs."""
from pathlib import Path
import sys
import hashlib

def cache_probe(build,rom,assemble_com):
    io=(build/'io.bin').read_bytes()
    private=b'' if rom else (build/'linear-private.bin').read_bytes()
    for item in [io,private]:
        if item:print('adapter',len(item),hashlib.sha256(item).hexdigest())
    assert len(io)<1024
    if rom:
        assert io[0x1ad]==0xf3 and io[0x1f1]==1
        setup="""        LD (079ADH),A
        LD HL,DEVICE
        LD (079AEH),HL
        LD A,1
        LD (0780FH),A"""
        read="""        LD A,013H
        LD (079AAH),A
        LD HL,07C00H
        LD (079ABH),HL
        LD HL,123
        LD DE,0
        LD A,2
        JP 0792AH"""
        valid='07AD6H'
    else:
        assert io[0x58:0x5b]==bytes.fromhex('cd4083')
        assert io[0xca:0xcd]==bytes.fromhex('ed5361') and private[0x348]==197
        setup="""        LD (0780CH),A
        LD (078CAH),A
        LD HL,DEVICE
        LD (0780DH),HL
        LD (078CBH),HL"""
        read="""        LD DE,123
        LD HL,07C00H
        XOR A
        JP 08348H"""
        valid='083ADH'
    # The ROM path calls firmware twice per miss (seek and transfer).
    step=2 if rom else 1
    code=f"""        LD A,195
{setup}
        CALL FETCH
        LD A,(COUNT)
        CP {step}
        JP NZ,FAIL
        CALL FETCH
        LD A,(COUNT)
        CP {step}
        JP NZ,FAIL
        CALL RAW
        JP NZ,FAIL
        LD A,(09000H)
        CP {2*step}
        JP NZ,FAIL
        LD A,({valid})
        OR A
        JP NZ,FAIL
        CALL FETCH
        LD A,(COUNT)
        CP {3*step}
        JP NZ,FAIL
        LD A,1
        LD (ERROR),A
        CALL RAW
        JP Z,FAIL
        LD A,({valid})
        OR A
        JP NZ,FAIL
        CALL FETCH
        JP Z,FAIL
        LD A,({valid})
        OR A
        JP NZ,FAIL
        LD A,(COUNT)
        CP {3*step+2}
        JP NZ,FAIL
        XOR A
        LD (ERROR),A
        CALL FETCH
        JP NZ,FAIL
        LD A,(07C00H)
        CP {4*step+2}
        JP NZ,FAIL
        LD DE,GOOD
        JR SAY
FAIL:   LD DE,BAD
SAY:    LD C,9
        CALL 5
        JP 0
GOOD:   DB 'CACHE HANDOFF PASS$'
BAD:    DB 'CACHE HANDOFF FAIL$'
RAW:    LD DE,1
        LD HL,09000H
        CALL 07858H
        OR A
        RET
FETCH:
{read}
DEVICE: LD A,(COUNT)
        INC A
        LD (COUNT),A
        LD (07C00H),A
        LD A,(ERROR)
        OR A
        RET
ERROR:  DB 0
COUNT:  DB 0"""
    probe=assemble_com('cache',256,code)
    return probe.ljust(0x7700,b'\0')+io.ljust(0x800,b'\0')+private

source=(Path(__file__).parent/'rawcheck.py').read_text()
assert sys.argv[2]=='mms'
source=source.replace('from credit import Managed,Paste',
    "put('cache.com',cache_probe(b,rc,asm))\nfrom credit import Managed,Paste")
start=source.index("        for name in ('bad','mask','vers'):")
end=source.index('\nfinally:',start)
source=source[:start]+"""        test('cache','CACHE HANDOFF PASS')
        test('ver /v','BetterCP/M Banked')
        print('CACHE VERIFIED')
        sys.exit(0)
"""+source[end:]
exec(compile(source,'cache-trial','exec'))
