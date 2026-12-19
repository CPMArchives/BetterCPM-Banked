"""Banked utility support files live in a fixed user area, independently of PATH."""


def adapt_fdb(tree, edit):
    # Only the implicit catalogue and the internal viewer use B0. Named files
    # still belong to the caller. Restore user on close and on error paths.
    edit('utilities/disk/fdbsession.inc','        LD HL,DISKNAME',
         '        CALL BKENTER\n        LD HL,DISKNAME')
    edit('utilities/disk/fdbsession.inc',"DISKNAME:DB 0,", "DISKNAME:DB 2,")
    edit('utilities/disk/fdbviewload.inc',"VIEWFCB:DB 0,", "VIEWFCB:DB 2,")
    edit('utilities/disk/fdbviewload.inc','        LD HL,VIEWFCB',
         '        CALL BKENTER\n        LD HL,VIEWFCB')
    edit('utilities/fdb.mac','EXITMSG:\n        PUSH HL','EXITMSG:\n        PUSH HL\n        CALL BKLEAVE')
    edit('utilities/fdb.mac','        LD (INOPEN),A\n        RET\nCREATEOUT:',"""        LD (INOPEN),A
        JP BKLEAVE
BKOLD:  DB 255
BKENTER:LD E,255
        LD C,32
        CALL BDOS
        LD (BKOLD),A
        LD E,0
        JR BKUSER
BKLEAVE:LD A,(BKOLD)
        CP 255
        RET Z
        LD E,A
        LD A,255
        LD (BKOLD),A
BKUSER: LD C,32
        JP BDOS
CREATEOUT:""")
    # Keep the resident part below the fixed import arena at 3600h.
    for old, new in [
        ('Use FDB /HELP for help.', 'FDB /HELP'),
        ('invalid definition or unsupported FDF text.', 'invalid FDF text.'),
        ('destination exists; nothing replaced.', 'destination exists.'),
        ('cannot export this encoding losslessly.', 'lossy export refused.'),
    ]:
        edit('utilities/fdb.mac',old,new)
