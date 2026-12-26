; Called inside bank 2 before compact, wide, group or cold admission.
        DS 061B0H-$,0
        LD HL,(02942H)
        LD DE,04354H
        OR A
        SBC HL,DE
        JR NZ,MC
        LD HL,(02944H)
        LD DE,05041H
        JR CHECKEND
MC:     LD HL,(02942H)
        LD DE,0434DH
        OR A
        SBC HL,DE
        JR NZ,GOOD
        LD HL,(02944H)
        LD DE,04E4FH
CHECKEND:
        OR A
        SBC HL,DE
        JR NZ,GOOD
        LD A,255
        OR A
        RET
GOOD:   LD HL,02900H
        LD B,6
        XOR A
        RET
        END
