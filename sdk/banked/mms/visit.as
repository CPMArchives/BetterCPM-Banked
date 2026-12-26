; Test example only. Copy this position-independent visitor into W.
; One mapped byte is incremented. A high application stack is required.
        psect text
        global _mms_visit
_mms_visit:
        pop hl
        pop bc
        pop de
        push de
        push bc
        push hl
        push bc
        push de
        ld hl,visitor
        ld bc,visitend-visitor
        ldir
        pop hl
        pop de
        jp (hl)
visitor:
        ld c,190
        call 5
        or a
        jr nz,finished
        ld a,(de)
        inc a
        ld (de),a
        ld bc,0ebeh
        ld de,0
        call 0fd00h
        or a
        jr nz,stophigh
finished:
        ld l,a
        ld h,0
        ret
stophigh:
        jr stophigh
visitend:
