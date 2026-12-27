; Linear cpmsim. Port 20 gives the configured bank count, even when
; there are too few banks to start MMS. Count the common region once.
HBBANKS:LD DE,MXBANKS
        CALL PRINT
        IN A,(20)
        LD L,A
        LD H,0
        PUSH HL
        CALL PWORD
        LD DE,MXTIMES
        CALL PRINT
        LD HL,SPLIT/1024
        CALL PWORD
        LD DE,MXEQUAL
        CALL PRINT
        POP BC
        LD B,C
        LD DE,SPLIT/1024
        LD HL,0
        LD A,B
        OR A
        JR Z,MXTOTAL
MXADD:  ADD HL,DE
        DJNZ MXADD
MXTOTAL:PUSH HL
        CALL PWORD
        LD DE,MXPLUS
        CALL PRINT
        LD HL,64-SPLIT/1024
        CALL PWORD
        LD DE,MXSHARE
        CALL PRINT
        POP HL
        LD DE,64-SPLIT/1024
        ADD HL,DE
        CALL PWORD
        LD DE,MXENDKB
        JP PRINT
MXBANKS:DB 'RAM banks: $'
MXTIMES:DB ' x $'
MXEQUAL:DB ' KiB = $'
MXPLUS: DB ' KiB banked + $'
MXSHARE:DB ' KiB shared = $'
MXENDKB:DB ' KiB total',13,10,'$'
