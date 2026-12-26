from pathlib import Path as P
def make(asm,sym,rc,meta,app,port):
    def part(org,lo,hi,q,end):
        src=f"""        ASEG
        ORG {org}
        DI
Q EQU {q}
        LD HL,{lo}
NEXT:   LD (WHERE),HL
        LD SP,HL
        LD A,H
        CP 0FDH
        JR Z,LOW
        LD (HL),05AH
LOW:    DEC HL
        DEC HL
        DEC HL
        LD A,H
        OR A
        JR Z,GO
        LD (HL),0A5H
GO:
        LD HL,0A22H
        LD (Q),HL
        LD HL,0FFFFH
        LD (Q+2),HL
        LD DE,Q
        LD C,190
        CALL 5
        OR A
        JP NZ,BAD
        LD HL,(Q+2)
        LD DE,256
        OR A
        SBC HL,DE
        JP NZ,BAD
        LD HL,(WHERE)
        OR A
        SBC HL,SP
        JP NZ,BAD
        LD HL,(WHERE)
        LD A,H
        CP 0FDH
        JR Z,DOWN
        LD A,(HL)
        CP 05AH
        JP NZ,BAD
DOWN:   DEC HL
        DEC HL
        DEC HL
        LD A,H
        OR A
        JR Z,GOOD
        LD A,(HL)
        CP 0A5H
        JP NZ,BAD
GOOD:   LD HL,(WHERE)
        INC HL
        LD DE,{hi+1}
        OR A
        SBC HL,DE
        ADD HL,DE
        LD A,H
        CP {((hi+1)>>8)}
        JP NZ,NEXT
        LD A,L
        CP {(hi+1)&255}
        JP NZ,NEXT
        {end}
BAD:    LD SP,0B000H
        LD HL,(WHERE)
        LD A,H
        OUT (115),A
        LD A,L
        OUT (115),A
        LD DE,ERR
        JR SHOW
PASS:   LD SP,0B000H
        LD DE,OK
SHOW:   LD C,9
        CALL 5
        JP 0
WHERE:  DW 0
ERR:    DB 'MMS SWEEP FAIL$'
OK:     DB 'MMS SWEEP OK$'
SECOND: DB 0"""
        return asm('sweep'+str(org),src,org)[0]
    low=part(0x2000,0xa000,0xfd00,0x9000,'JP PASS')
    high=part(0xc000,0x102,0x9fff,0xb000,f"""LD HL,SECOND
        LD DE,02000H
        LD BC,{len(low)}
        LDIR
        JP 02000H""")[:-1]+low
    loader,_=asm('sweep',f"""        ASEG
        ORG 0100H
        DI
        LD HL,BODY
        LD DE,0C000H
        LD BC,{len(high)}
        LDIR
        JP 0C000H
BODY:   DB 0""",256)
    P('pres.bin').write_bytes(loader[:-1]+high)
