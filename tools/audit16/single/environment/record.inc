; Host-only final write. V_PREFIX holds marked length and delete flag. V_SUFFIX holds new used count.
INSREC: LD DE,(V_SLOT)
        LD A,(V_KLEN)
        LD (DE),A
        INC DE
        LD C,A
        LD B,0
        LD A,(V_PREFIX)
        LD (DE),A
        INC DE
        LD HL,V_KEY
        LDIR
        AND 127
        JR Z,PUBLISH
        LD C,A
        LD HL,(V_VALUE)
        LDIR
PUBLISH: LD HL,(V_OWNER)
        LD DE,(V_SUFFIX)
        LD (HL),E
        INC HL
        LD (HL),D
        SCF
        RET
