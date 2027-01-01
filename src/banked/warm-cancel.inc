; Owner: recovery
; Exports: CANCEL
; Imports: STATE SYS
; Private abort only. Normalize the route and latch cancellation before AGAIN.
CANCEL: LD SP,07400H
        ; An aborted command cannot supply a dependable user IOBYTE.
        LD A,(3)
        AND 0FCH
        OR 1
        LD (3),A
        LD HL,SYS+095H
        SET 2,(HL)
        LD A,1
        LD (STATE),A
