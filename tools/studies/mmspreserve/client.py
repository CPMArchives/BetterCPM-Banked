from pathlib import Path as P
import os
def make(asm,sym,rc,meta,app,port):
    # High guest code and stack remain visible across low mappings.
    fault=os.getenv('FAULT','DW')
    assert fault in ('DW','EW','BW','DR','ER','BR')
    target={'D':0x1c80,'E':0x1d00,'B':0x1f00}[fault[0]]
    forms=[10,6,192,192,15,22,15,10,10,11,34,2,6,14]
    text=f'''        ASEG
        ORG 0C000H
Q EQU 0A4F9H
BUF EQU 04000H
        DI
        LD SP,0B000H
        LD A,1
        LD (0B820H),A
        LD A,{meta}
        OUT ({port}),A
        LD HL,READERR
        LD ({sym['RREC']+1}),HL
        LD HL,WRITERR
        LD ({sym['WREC']+1}),HL
        LD A,{app}
        OUT ({port}),A
        LD A,65
        LD (FAILMSG+9),A
        LD A,205
        OUT (115),A
'''
    def emit(s):
        nonlocal text
        text+=''.join('        '+x+'\n' for x in s.split('|'))
    def stage(c): emit(f'LD A,{ord(c)}|LD (FAILMSG+9),A|LD A,205|OUT (115),A')
    def req(op,delta=0):
        emit(f'LD HL,{op*256+forms[op]+delta}|CALL PREP')
    def reject(scratch=False):
        emit('CALL LATE' if scratch else 'CALL REJECT')
    for i in range(14):
        for delta in (-1,1):
            req(i,delta)
            reject()
    stage('B')
    emit('XOR A|LD (0B820H),A')
    for i in range(14):
        req(i)
        reject()
    emit('LD A,1|LD (0B820H),A')
    stage('C')
    for i in (0,1,2,3,4,5,6,7,8,9,13):
        req(i)
        if i in (0,8): emit('LD HL,0|LD (Q+2),HL|LD (Q+4),HL')
        reject()
    emit('LD DE,0|LD BC,3774|CALL 0FD00H|OR A|JP Z,FAIL')
    stage('D')
    emit('CALL NEW|LD HL,(Q+6)|LD (KEY),HL|LD HL,(Q+8)|LD (KEY+2),HL')
    for i in (2,3,4,5,7,9,13):
        req(i)
        if i in (2,3):emit('LD HL,Q+64|LD (Q+12),HL')
        if i==4:emit('LD HL,513|LD (Q+10),HL')
        if i==5:emit('LD HL,513|LD (Q+18),HL')
        if i==7:emit('LD HL,0|LD (Q+6),HL')
        if i==9:emit('XOR A|LD (Q+6),A')
        if i==13:emit('LD HL,0|LD (Q+10),HL')
        reject()
    stage('E')
    # Force a scan of the bitmap with a live object. Fail the second page read.
    req(12)
    emit('LD A,2|LD (RLEFT),A')
    reject()
    emit('CALL FIRED')
    # Test a real mapped refusal and retry release using the high gateway.
    stage('F')
    req(13)
    emit('CALL GOOD|CALL SNAP|LD BC,3774|LD DE,1|CALL 0FD00H|OR A|JP Z,FAIL|CALL COMPARE|LD BC,3774|LD DE,0|CALL 0FD00H|OR A|JP NZ,FAIL|CALL COMPARE')
    for i,letter in [(2,'G'),(3,'H'),(4,'I'),(5,'J'),(7,'K')]:
        stage(letter)
        emit('CALL SEED')
        if i==5:
            req(4)
            emit('LD HL,256|LD (Q+6),HL|LD A,51|LD (Q+14),A|CALL GOOD')
        req(i)
        if i==5:emit('LD HL,256|LD (Q+14),HL')
        if i==7:emit('LD HL,768|LD (Q+6),HL')
        emit('LD A,2|LD ('+('RLEFT' if i==2 else 'WLEFT')+'),A')
        reject(i in (2,3))
        emit('CALL FIRED')
        if i!=2:
            req(2)
            if i==5:emit('LD HL,256|LD (Q+6),HL')
            emit('CALL GOOD')
        first,second={2:(17,34),3:(34,17),4:(68,17),5:(51,17),7:(17,17)}[i]
        emit(f'LD HL,BUF|LD A,{first}|CALL REGION|LD A,{second}|CALL REGION')
    stage('L')
    # Force a dirty descriptor page switch at object 19. This is last on disposable media.
    emit('LD B,17')
    text+='MORE:   PUSH BC\n'
    emit('CALL NEW|POP BC|DJNZ MORE|LD A,1|LD (MLEFT),A')
    req(0)
    if fault!='DW':
        text=text.replace('        LD A,1\n        LD (MLEFT),A\n','')
        if fault in ('DR','ER'):
            emit('CALL NEW')
            req(6 if fault=='DR' else 11)
        elif fault in ('BW','BR'):
            req(8)
            emit('LD HL,3|LD (Q+4),HL')
        emit('LD A,1|LD (MLEFT),A')
    emit('CALL SNAP|CALL ENTER|PUSH AF|CALL FIRED|POP AF|OR A|JP Z,MASKED|CALL COMPARE')
    req(10)
    reject()
    emit('LD DE,OKMSG|JR DONE')
    text+=f'''MASKED: LD HL,(Q+6)
        LD DE,(SAVE+7)
        OR A
        SBC HL,DE
        JP Z,FAIL
        LD DE,MASKMSG
        JR DONE
FAIL:   LD DE,FAILMSG
DONE:   PUSH DE
        LD A,{meta}
        OUT ({port}),A
        LD HL,{sym['GETP']}
        LD ({sym['RREC']+1}),HL
        LD HL,{sym['PUTP']}
        LD ({sym['WREC']+1}),HL
        LD A,{app}
        OUT ({port}),A
        POP DE
        LD C,9
        CALL 5
        JP 0
OKMSG:  DB 'PRES OK$'
MASKMSG: DB 'PRES MASKED$'
FAILMSG: DB 'PRES FAIL?$'
KEY:    DW 0,0
RLEFT:  DB 0
WLEFT:  DB 0
MLEFT:  DB 0
HIT:    DB 0
READERR: LD A,(RLEFT)
        OR A
        JP Z,{sym['GETP']}
        DEC A
        LD (RLEFT),A
        JP NZ,{sym['GETP']}
        JR TRIP
WRITERR: LD A,D
        CP 28
        JR NZ,PLAIN
        LD A,E
        CP 128
        JR NZ,PLAIN
        LD A,(MLEFT)
        OR A
        JR Z,PLAIN
        DEC A
        LD (MLEFT),A
        JR TRIP
PLAIN:  LD A,(WLEFT)
        OR A
        JP Z,{sym['PUTP']}
        DEC A
        LD (WLEFT),A
        JP NZ,{sym['PUTP']}
TRIP:   LD A,206
        OUT (115),A
        LD A,1
        LD (HIT),A
        SCF
        RET
FIRED:  LD A,(HIT)
        OR A
        JP Z,FAIL
        XOR A
        LD (HIT),A
        RET
REGION: LD B,128
NEXTB:  CP (HL)
        JP NZ,FAIL
        INC HL
        DJNZ NEXTB
        RET
SEED:   LD HL,1024+15
        CALL PREP
        LD A,17
        LD (Q+14),A
        LD HL,512
        LD (Q+10),HL
        CALL GOOD
        LD HL,BUF
        LD DE,BUF+1
        LD BC,255
        LD (HL),34
        LDIR
        RET
NEW:    LD HL,10
        CALL PREP
GOOD:   CALL ENTER
        OR A
        JP NZ,FAIL
        RET
ENTER:  LD DE,Q
        LD C,190
        CALL 5
        DI
        RET
REJECT: CALL SNAP
        CALL ENTER
        OR A
        JP Z,FAIL
COMPARE: LD BC,194
        JR CMP
LATE:   CALL SNAP
        CALL ENTER
        OR A
        JP Z,FAIL
        LD A,(Q+192)
        CP 90
        JP NZ,FAIL
        LD BC,65
CMP:    LD HL,Q-1
        LD DE,SAVE
CLOOP:  LD A,(DE)
        CP (HL)
        JP NZ,FAIL
        INC DE
        INC HL
        DEC C
        JR NZ,CLOOP
        RET
SNAP:   LD HL,Q-1
        LD DE,SAVE
        LD BC,194
        LDIR
        RET
PREP:   PUSH HL
        LD HL,Q-1
        LD B,194
        LD A,77
PAINT:  LD (HL),A
        ADD A,37
        INC HL
        DJNZ PAINT
        LD A,90
        LD (Q+192),A
        POP HL
        LD (Q),HL
        LD A,H
        OR A
        JR Z,SIZE
        CP 8
        JR Z,SIZE
        CP 10
        RET NC
HANDLE: PUSH AF
        LD HL,KEY
        LD DE,Q+2
        LD BC,4
        LDIR
        POP AF
        CP 1
        RET Z
        CP 6
        RET Z
        CP 9
        RET Z
        CP 5
        JR Z,COPY
        LD HL,0
        LD (Q+6),HL
        LD (Q+8),HL
        CP 7
        RET Z
        LD HL,256
        LD (Q+10),HL
        LD HL,BUF
        CP 4
        JR NZ,LOCAL
        LD HL,0
        LD A,68
        LD (Q+14),A
LOCAL:  LD (Q+12),HL
        RET
SIZE:   LD HL,512
        LD (Q+2),HL
        LD HL,0
        LD (Q+4),HL
        RET
COPY:   LD HL,KEY
        LD DE,Q+6
        LD BC,4
        LDIR
        LD HL,0
        LD (Q+10),HL
        LD (Q+12),HL
        LD (Q+14),HL
        LD (Q+16),HL
        LD (Q+20),HL
        LD HL,256
        LD (Q+18),HL
        RET
SAVE:   DS 194
'''
    text=text.replace('        CP 10\n        RET NC','        CP 13\n        JR Z,HANDLE\n        CP 10\n        RET NC')
    text=text.replace('CP 28\n        JR NZ,PLAIN',f'CP {target>>8}\n        JR NZ,PLAIN').replace('CP 128\n        JR NZ,PLAIN',f'CP {target&255}\n        JR NZ,PLAIN')
    if fault.endswith('R'):
        a=text.index('WRITERR: LD A,D')
        b=text.index('PLAIN:  LD A,(WLEFT)')
        meta_check=text[a:b].replace('WRITERR:','READERR:').replace('PLAIN','SKIPR')
        text=(text[:a]+'WRITERR: LD A,(WLEFT)'+text[b+len('PLAIN:  LD A,(WLEFT)'):]).replace('READERR: LD A,(RLEFT)',meta_check+'SKIPR:  LD A,(RLEFT)')
    high,_=asm('presbody',text,0xc000)
    assert len(high)<0x2800
    loader,_=asm('pres',f"""        ASEG
        ORG 0100H
        DI
        LD HL,BODY
        LD DE,0C000H
        LD BC,{len(high)}
        LDIR
        JP 0C000H
BODY:   DB 0""",256)
    P('pres.bin').write_bytes(loader[:-1]+high)
