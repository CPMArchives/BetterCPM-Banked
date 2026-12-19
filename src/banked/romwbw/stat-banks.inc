; Called by STAT MEM only after the Banked build and split checks.
; SYSGET MEMINFO returns the RAM count in E, ROM count in D.
; SYSGET APPBNKS returns the application pool count in L, size in pages in E.
HBBANKS:
        LD BC,0F8F1H
        CALL 0FFF0H
        JR NZ,HBNA
        LD A,E
        OR A
        JR Z,HBNA
        LD (HBRAM),A
        LD BC,0F8F5H
        CALL 0FFF0H
        JR NZ,HBNA
        LD A,E
        CP 128
        JR NZ,HBNA
        LD A,L
        LD (HBAPP),A
        LD DE,HBTOTAL
        CALL PRINT
        LD A,(HBRAM)
        CALL HBCOUNT
        LD DE,HBUNIT
        CALL PRINT
        LD A,(HBRAM)
        LD L,A
        LD H,0
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        CALL PWORD
        LD DE,HBPOOL
        CALL PRINT
        LD A,(HBAPP)
        CALL HBCOUNT
        JP CRLF
HBCOUNT:LD L,A
        LD H,0
        JP PWORD
HBNA:   LD DE,HBERRMSG
        JP PRINT
HBRAM:  DB 0
HBAPP:  DB 0
HBTOTAL:DB 'RAM banks: $'
HBUNIT: DB ' x 32 KiB = $'
HBPOOL: DB ' KiB total    HBIOS application banks: $'
HBERRMSG: DB 'HBIOS bank counts unavailable',13,10,'$'
