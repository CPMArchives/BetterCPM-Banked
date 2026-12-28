"""Exercise loader failure, reference and replacement paths within one COM."""
import struct
from binascii import crc_hqx
from check_banked_calls import assemble
import leaf

def install(w,carrier,put,k):
    a,b,c,d,e,f=[carrier(i,i%2==0) for i in range(6)]
    ab=leaf.group([a,b])
    def altered(x,i,reseal=False):
        raw=bytearray(x)
        raw[i]^=1
        if reseal:struct.pack_into('<H',raw,6,crc_hqx(raw[128:],65535))
        return bytes(raw)
    body=[]
    records=bytearray()
    def call(bc,de,ok=True):
        body.append(f"""        LD BC,{bc}
        LD DE,{de}
        CALL 5
        OR A
        JP {'NZ' if ok else 'Z'},FAIL
""")
    def send(raw,ok=False,replace=False):
        addr=0x1000+len(records)
        records.extend(bytes([len(raw)//128])+raw)
        call(0xaf0 if replace else 0x9f0,addr,ok)
    for raw in [altered(ab,6),altered(ab,10),altered(ab,5),altered(ab,-1,True),
                ab[:-128],a[:384],a+b,leaf.group([a,b,c])[:-128]]:
        send(raw)
    # The third transfer crosses the guest GET ceiling. No pending
    # directory update may survive the next independent F0h request.
    body.append(f"""        LD SP,00FF0H
        LD HL,PARTIAL
        LD DE,{0xfd00-257 if k==63 else 0xf900-257}
        LD BC,257
        LDIR
""")
    call(0x9f0,0xfd00-257 if k==63 else 0xf900-257,False)
    send(ab,True)
    def tick(n):
        call(182,'REQ')
        body.append(f"""        LD (GATE),HL
        LD E,1
        CALL EXEC
        OR A
        JP NZ,FAIL
        LD A,L
        CP {n}
        JP NZ,FAIL
""")
    tick(1)
    call(0x3f0,0)
    send(ab,False,True)
    call(0x4f0,0)
    send(altered(ab,-1,True),False,True)
    tick(2)
    send(ab,True,True)
    body.append("""        LD HL,(GATE)
        LD E,1
        CALL EXEC
        OR A
        JP Z,FAIL
""")
    tick(3)
    send(c,True)
    send(leaf.group([d,e]),True)
    send(f)
    tick(4)
    src='        ASEG\n        ORG 100H\n        LD SP,00FF0H\n'+ ''.join(f"        LD A,{65+i}\n        LD (ATSTEP),A\n"+block for i,block in enumerate(body))+"""        LD E,'+'
        JR SAY
FAIL:   LD A,(ATSTEP)
        LD E,A
SAY:    LD C,2
        CALL 5
        JP 0
EXEC:   JP (HL)
ATSTEP: DB 0
GATE:   DW 0
REQ:    DB 1,20,0,0,'AAAA',1,0
        DS 10,0
PARTIAL: DB 4
        END
"""
    code=assemble(w,'z80asm','txn',src,256)[0]+a[:256]
    assert len(code)<0xd00 and len(records)<0x6000
    put('TXN.COM',code.ljust(0xf00,b'\0')+records)
