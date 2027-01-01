; Owner: session
; Exports: STARTCCP
; Imports: CCP_ENTRY CLEAN COMPOSE GATE LY_LERR MONBASE PD2 SYS UB_ENTRY CCPFAIL FAIL FINISH LGADD EVSHELL STARTMON
STARTCCP:
        LD A,041H                  ; CRT console and list
        LD (3),A
        CALL MONBASE
        LD HL,CCP_ENTRY
        LD (SYS+08CH),HL
        ; BCST controls the command only. Supply
        ; the normal cold defaults directly to the real composition path.
        LD HL,192
        LD (PD2+4),HL
        LD HL,0
        LD (PD2+6),HL
        LD (PD2+8),HL
        CALL COMPOSE
        INCLUDE ccp-check.inc
        LD HL,(SYS+088H)
        LD DE,PD2-192
        OR A
        SBC HL,DE
        INCLUDE ccp-check.inc
        ; PW_COMPOSE also emits the private CALL 5 trampoline. Its
        ; address is not the public TPA boundary.
        LD HL,GATE
        LD (SYS+090H),HL
        ; Explicit B0 search path on this single-filesystem test machine.
        LD HL,0201H
        LD (LY_LERR+1),HL
        XOR A
        LD (LY_LERR+3),A
        CALL CLEAN
        INCLUDE console-banner.inc
        LD C,9
        CALL UB_ENTRY
        JP CCP_ENTRY
BANNER: DB 'BetterCP/M Banked 1.0   cpmsim random I/O',13,10
        DB 'Try RANDOM, BIG, STAT MEM or EXIT.',13,10,'$'
