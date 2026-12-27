hexcode=probe[probe.index('HEX:'):probe.index('TURN:')]
if not rc:com('wire','''        LD SP,0F700H
        LD DE,MSG
        LD C,9
        CALL 5
        DI
'''+home+'''        CALL RX
        LD (BUF),A
        CALL RX
        LD (BUF+1),A
        CALL RX
        LD (BUF+2),A
'''+back+'''        LD A,(BUF)
        CALL HEX
        LD A,(BUF+1)
        CALL HEX
        LD A,(BUF+2)
        CALL HEX
        JP 0
RX:     CALL 07806H
        OR A
        JR Z,RX
        JP 07803H
BUF:    DS 3
MSG:    DB 'WIRE READY$'
'''+hexcode)
put('route.com',asm('route',256,'''        LD SP,08000H
        LD DE,MSG
        LD C,9
        CALL 5
        LD HL,(1)
        LD DE,3
        ADD HL,DE
        LD (STAT+1),HL
        ADD HL,DE
        LD (GET+1),HL
        LD A,(3)
        PUSH AF
        AND 0FCH
        LD (3),A
STAT:   CALL 0
        LD (SVAL),A
GET:    CALL 0
        LD (RVAL),A
        POP AF
        LD (3),A
        LD A,(SVAL)
        CALL HEX
        LD A,(RVAL)
        CALL HEX
        JP 0
MSG:    DB 'ROUTE$'
SVAL:   DB 0
RVAL:   DB 0
'''+hexcode))
