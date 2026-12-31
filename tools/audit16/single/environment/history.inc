; The editor sees only the five jumps below. HLEN is the bound span.
H_PREV: JP HUP
H_NEXT: JP HDOWN
H_CLEAR: JP HCLEAR
H_STORE: JP HSTORE
H_COLD: CALL HFETCH
        CALL CCP_HINIT
        CALL HWRITE
        LD HL,REJOIN
        JP KEYOUT
HUP:    CALL HFETCH
        JP CCP_EDUP
HDOWN:  CALL HFETCH
        JP CCP_EDDOWN
HCLEAR: CALL HFETCH
        JP CCP_HCLEAR
HSTORE: CALL HFETCH
        CALL CCP_HADD
        JP HWRITE
HFETCH: LD HL,HCAP
        LD BC,4
        CALL GET0
        LD HL,(HCAP)
        LD BC,9
        ADD HL,BC
        JR C,HOFF
        LD (HLEN),HL
        LD A,H
        OR L
        JR Z,HOFF
        LD BC,385
        OR A
        SBC HL,BC
        JP NC,HOFF
        LD HL,(HADDR)
        LD DE,PDLOW
        OR A
        SBC HL,DE
        JP C,HOFF
        ADD HL,DE
        LD BC,(HLEN)
        ADD HL,BC
        JR C,HOFF
        LD DE,PDEND
        OR A
        SBC HL,DE
        JP NC,UPPER
        JR HVALID
UPPER:  JP NZ,HOFF
HVALID: CALL HPTR
        JP READAT
HOFF:   XOR A
        LD (HLEN),A
        LD (HLEN+1),A
        LD (CCP_HPOS),A
        RET
HPTR:   LD DE,(HADDR)
        LD HL,HISTBASE
        LD BC,(HLEN)
        RET
HWRITE: LD HL,(HLEN)
        LD A,H
        OR L
        RET Z
        CALL HPTR
        JP WRITEAT
HWAIT:  JP CCP_EDGET
CCP_EDUP:                               ; recall previous history entry
        LD A,(HLEN)
        OR A
        JR Z,CCP_EDDOWN
        CALL    CCP_HINIT
        LD      A,(HISTBASE+3)
        LD      HL,CCP_HPOS
        CP      (HL)
        JP      Z,HWAIT
        INC     (HL)
        SUB     (HL)                    ; zero-based oldest-to-newest record index
        CALL    CCP_HGET
        JP      HSEND

CCP_EDDOWN:                             ; recall next history entry
        LD      A,(CCP_HPOS)
        OR      A
        JP      Z,HWAIT
        DEC     A
        LD      (CCP_HPOS),A
        JR      Z,CCP_HCLEAR
        LD      B,A
        LD      A,(HISTBASE+3)
        SUB     B
        CALL    CCP_HGET
        JP      HSEND

CCP_HCLEAR:                             ; restore live line after history
        XOR     A
        LD      (CCP_COUNT),A
        LD      (CCP_EDCUR),A
        LD      (CCP_HPOS),A
        ; Fall through to redraw.

  ; Redraw the whole logical line with the character under the cursor in the
  ; platform cursor presentation. Plain terminals use their own cursor.
  ; Erase one stale trailing cell, return to the left margin, then
  ; print only through the logical cursor; no terminal escapes are required.

; -------------------------------------------------------------------------------
; Display and Redraw
; -------------------------------------------------------------------------------


HSEND:  CALL HWRITE
        JP CCP_EDDRAW
CCP_HINIT:                              ; validate persistent history header
        LD A,(HLEN)
        OR A
        RET Z
        LD      A,(HISTBASE)
        CP      'B'
        JR      NZ,CCP_HRESET
        LD      A,(HISTBASE+1)
        CP      'H'
        JR      NZ,CCP_HRESET
        LD      A,(HISTBASE+2)
        CP      1
        RET     Z

CCP_HRESET:                             ; reset persistent history
        LD      HL,HISTBASE
        LD      (HL),'B'
        INC     HL
        LD      (HL),'H'
        INC     HL
        LD      (HL),1
        INC     HL
        XOR     A
        LD      (HL),A                  ; record count
        INC     HL
        LD      (HL),A                  ; used byte count, little endian
        INC     HL
        LD      (HL),A
        RET

  ; A selects a zero-based record from oldest to newest. Copy the complete line
  ; into the reloadable CCP edit buffer and place the logical cursor at its end.

; -------------------------------------------------------------------------------
; History Retrieval
; -------------------------------------------------------------------------------

CCP_HGET:                               ; fetch selected history entry
        LD      B,A
        LD      HL,HISTDATA

CCP_HGLOOP:                             ; scan packed history records
        LD      A,B
        OR      A
        JR      Z,CCP_HGFOUND
        LD      E,(HL)
        LD      D,0
        INC     DE
        ADD     HL,DE
        DJNZ    CCP_HGLOOP

CCP_HGFOUND:                            ; copy selected history record
        LD      A,(HL)
        LD      (CCP_COUNT),A
        LD      (CCP_EDCUR),A
        LD      C,A
        LD      B,0
        INC     HL
        LD      DE,CCP_DATA
        LDIR
        RET

; -------------------------------------------------------------------------------
; History Insertion and Space Management
; -------------------------------------------------------------------------------

CCP_HADD:                               ; append command to history
        LD A,(HLEN)
        OR A
        RET Z
        LD A,(CCP_COUNT)
        OR A
        RET Z
        INC A
        LD HL,(HLEN)
        LD DE,-10
        ADD HL,DE
        CP L
        JR C,HA_SIZEOK
        JR Z,HA_SIZEOK
        LD A,H
        OR A
        RET Z
HA_SIZEOK:
        CALL    CCP_HINIT
        LD      A,(CCP_COUNT)
        INC     A
        LD      (CCP_HTMP),A            ; required length byte plus command data

CCP_HROOM:                              ; make room for history record
        LD      HL,(HISTBASE+4)
        LD      A,(CCP_HTMP)
        LD      E,A
        LD      D,0
        ADD     HL,DE
HPCAP:
        LD      DE,(HCAP)
        OR      A
        SBC     HL,DE
        JR      C,CCP_HAPPEND
  ; Evict the oldest record and compact the packed region toward HISTDATA.
        LD      A,(HISTDATA)
        INC     A
        LD      (CCP_HSKIP),A
        LD      E,A
        LD      D,0
        LD      HL,(HISTBASE+4)
        OR      A
        SBC     HL,DE
        LD      (HISTBASE+4),HL
        LD      B,H
        LD      C,L
        LD      HL,HISTDATA
        ADD     HL,DE
        LD      DE,HISTDATA
        LD      A,B
        OR      C
        JR      Z,CCP_HEMPTY
        LDIR

CCP_HEMPTY:                             ; reset empty history area
        LD      HL,HISTBASE+3
        DEC     (HL)
        JR      CCP_HROOM

CCP_HAPPEND:                            ; append packed history record
        LD      HL,HISTDATA
        LD      DE,(HISTBASE+4)
        ADD     HL,DE
        LD      A,(CCP_COUNT)
        LD      (HL),A
        INC     HL
        EX      DE,HL
        LD      HL,CCP_DATA
        LD      C,A
        LD      B,0
        LDIR
        LD      HL,(HISTBASE+4)
        LD      A,(CCP_HTMP)
        LD      E,A
        LD      D,0
        ADD     HL,DE
        LD      (HISTBASE+4),HL
        LD      HL,HISTBASE+3
        INC     (HL)
        XOR     A
        LD      (CCP_HPOS),A
        RET
