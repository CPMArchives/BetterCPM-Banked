"""Private CCP data movement. No shared or application scratch."""
def emit(asm, put, slot, segment, switch, refs, rc, mode):
    # Keep both instruction streams identical while Bank 0 is selected.
    # Z in alternate AF selects an exact one-byte tail instead of four.
    code=''
    for read in (True,False):
        label='FETCH' if read else 'STORE'
        code+=f"""{label}: {switch(0)}
        EX AF,AF'
"""
        for i,r in enumerate("BCDE"):
            code+=f"        LD {r},(HL)\n" if read else f"        LD (HL),{r}\n"
            if i==0: code+=f"        JR Z,{label}DONE\n"
            if i<3: code+="        INC HL\n"
        code+=f"""{label}DONE: EX AF,AF'
        {switch(2)}
        EX AF,AF'
        RET
"""
    data,sym=asm('burst',0x3920,code)
    for buf in (slot,segment):
        put(buf,0x3920,data,0x3990)
    # Never call STATUS with a partial mapping. PAINTCALL resumes the
    # suspended editor stack. SERVICE owns the ordinary command stack.
    chk="""POLLIRQ:
        PUSH AF
        PUSH BC
        PUSH DE
        PUSH HL
        PUSH IX
        PUSH IY
        LD IX,07806H
        LD HL,0
        ADD HL,SP
        LD DE,02E50H
        OR A
        SBC HL,DE
        JR C,EDIT
        CALL SERVICE
        JR DONE
EDIT:   CALL PAINTCALL
DONE:   POP IY
        POP IX
        POP HL
        POP DE
        POP BC
        POP AF
        RET
""" if rc and mode=='checkpoint' else 'POLLIRQ: RET\n'
    # Selective import requires BOTH the original bound base and extent.
    # Copy the full validated table including padding and the live descriptor.
    chk+="""
READPD: LD BC,268
        JR DOMAIN
WRITEPD: LD BC,256
DOMAIN: LD HL,(V_CAP)
        DEC H
        LD A,H
        OR L
        JR NZ,ALL
        LD HL,(V_OWNER)
        LD DE,04FF4H
        OR A
        SBC HL,DE
        LD HL,04FF4H
        RET Z
ALL:    LD HL,04EB0H
        LD BC,0250H
        RET
"""
    d,ck=asm('checkpoints',0x4b40,chk,refs)
    put(segment,0x4b40,d,0x4c00)
    body=''
    for read in (True,False):
        op='READ' if read else 'WRITE'
        tag='GET0' if read else 'PUT0'
        label='FETCH' if read else 'STORE'
        setup='        LD HL,04EB0H\n        LD BC,0250H' if mode=='register' else f'        CALL {ck[op+"PD"]}'
        body+=f"""{op}PD:
{setup}
{op}PDBYTE:
        LD A,022H
        JR {tag}START
{tag}: XOR A
{tag}START:
        LD ({tag}OFFSET+1),A
        PUSH DE
{tag}LOOP:
        LD A,C
        AND 03FH
        CALL Z,POLLIRQ
        LD A,C
        AND 3
        JR Z,{tag}FOUR
        DEC BC
        XOR A
        JR {tag}COPY
{tag}FOUR:
        DEC BC
        DEC BC
        DEC BC
        DEC BC
        OR 1
{tag}COPY:
        PUSH BC
        EX AF,AF'
"""
        adjust=f"""        PUSH HL
        LD A,H
{tag}OFFSET: ADD A,0
        LD H,A
        CALL {label}
        POP HL
"""
        if read: body+=adjust
        else: body+="        EX AF,AF'\n        PUSH HL\n"
        for i,r in enumerate('BCDE'):
            body+=f"        LD (HL),{r}\n" if read else f"        LD {r},(HL)\n"
            body+="        INC HL\n"
            if i==0: body+=f"        JR Z,{tag}TAIL\n"
        body+=f"{tag}TAIL:\n"
        if not read: body+="        EX AF,AF'\n        EX (SP),HL\n"+adjust+"        POP HL\n"
        body+=f"""        POP BC
        LD A,B
        OR C
        JR NZ,{tag}LOOP
        POP DE
        RET
"""
    d,labels=asm('blocks',0x5100,body,{**ck,**sym})
    put(segment,0x5100,d,0x5200)
    return {**labels,'POLLIRQ':ck['POLLIRQ']}
