"""Bind the isolated BASIC image after include expansion and before assembly."""
import re


def splice(src, start, end, body):
    lo = src.index(start)
    return src[:lo] + body + '\n' + src[src.index(end, lo):]


def bind(name, src):
    read = 'CALL 0FDF5H'
    if name in ("bdos","recovery-boot","system","recovery"):
        src=src.replace("        LD A,0AAH\n        OUT (160),A\n        LD A,080H\n        OUT (160),A","        DI")
    if name == 'console':
        src = src.replace('cpmsim commands', 'HBIOS study').replace('A0:EXIT halts cpmsim.', 'A: boot. BASIC.')
    if name == 'gates':
        src = src.replace('ALVIEW: DS 128', 'ALVIEW: DS 256')
        src = src.replace('IN A,(MMU)', read).replace('OUT (MMU),A', '''PUSH AF
        CALL 0FDFBH
        POP AF''')
    if name == 'bridge':
        src = src.replace('OUT (21),A', '''LD SP,0FDF0H
        CALL 0FDFBH''')
    if name == 'system':
        src = splice(src, '        OUT (23),A', '        LD HL,03000H', '''        CALL WARMKIT
        CALL 0FDF5H
        OR A
        JP NZ,FAIL''')
    if name in ('manager', 'recovery-return'):
        src = src.replace('IN A,(21)', read)
    if name == 'memquery':
        src = src.replace('IN A,(22)', 'LD A,128')
    if name in ('reader','recovery-boot'):
        src = splice(src,'READ:   LD A,D','        OR A\n        RET NZ', 'READ:   CALL 07809H')
    if name == 'recovery':
        src = src.replace('MAPOK:', 'MAPOK:  LD HL,ROUTES\n        CALL 0781FH')
        # No RTC or periodic timer is required. The launcher can request
        # the menu on fast emulators where the poll window is very short.
        src = splice(src, '; cpmsim seconds', 'WAITKEY:', """        LD A,(07814H)
        CP 'R'
        JR NZ,NORMAL
        XOR A
        LD (07814H),A
        JR ENTER
NORMAL: LD DE,180""")
        src = splice(src, 'TICK:   IN A,(26)', 'LIMIT:', 'TICK:')
        src = splice(src, '        LD HL,UNIT', '        LD A,(ACTION)', """        LD A,(ACTION)
        OR A
        JR Z,QUIET
        LD HL,UNIT
        CALL SAY
        LD A,(0780FH)
        RRCA
        RRCA
        RRCA
        RRCA
        CALL DIGIT
        LD A,(0780FH)
        CALL DIGIT
        LD HL,NEWLINE
        CALL SAY
QUIET:""")
        src = splice(src, 'UNIT:   DB', 'ENABLED:', """UNIT:   DB 'A: HBIOS unit 0x',0
NEWLINE: DB 13,10,0""")
        src = src.replace('BetterCP/M recovery', 'BetterCP/M Banked recovery')
    if name == 'bios':
        # Even IBM 3740's 128-byte records arrive via 512-byte HBIOS I/O.
        src = splice(src, 'ZR_SIZE:', 'ZR_SLOT:', 'ZR_SIZE: LD A,2\n        RET')
    if name == 'drive-query':
        # Configuration saves are unavailable on this profile.
        src = src.replace('CP 053H\n        JP Z,SAVEMAP', 'CP 049H\n        JP Z,07824H')
    if name == 'mapper':
        # Classic RomWBW hd512. Keep the published mapper entry addresses.
        src = splice(src,'Z_MAP:', '        POP IX\n        XOR A', '''Z_MAP:
        PUSH IX
        LD A,(BIO_DRIVE)
        CP 16
        JP NC,Z_BADIX
        CALL Z_DPH
        LD DE,17
        ADD HL,DE
        LD A,(HL)               ; SPT identifies the installed format
        CP 26
        JP Z,IBM
        CP 40
        JR Z,MM
        CP 64
        JP NZ,Z_BADIX
        LD HL,(BIO_TRACK)
        LD DE,1040
        OR A
        SBC HL,DE
        JP NC,Z_BADIX
        ADD HL,DE
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD B,64
        JR SECTOR
; MMI008 data image follows the reserved hd512 system area.
MM:     LD HL,(BIO_TRACK)
        LD DE,160
        OR A
        SBC HL,DE
        JP NC,Z_BADIX
        ADD HL,DE
        ADD HL,HL
        LD D,H
        LD E,L
        ADD HL,HL
        ADD HL,HL
        ADD HL,DE
        INC H
        LD B,40
SECTOR: LD DE,(BIO_SECTOR)
        LD A,D
        OR A
        JP NZ,Z_BADIX
        LD A,E
        CP B
        JP NC,Z_BADIX
        AND 3
        LD (BIO_QUART),A
        SRL E
        SRL E
        LD A,B
        CP 40
        JR NZ,LINEAR
        ; Resolve logical slot through the FDF's 1-based physical IDs.
        PUSH HL
        LD A,(BIO_DRIVE)
        CALL Z_DPH
        LD DE,36
        ADD HL,DE
        LD DE,(BIO_SECTOR)
        SRL E
        SRL E
        ADD HL,DE
        LD E,(HL)
        DEC E
        POP HL
LINEAR: ADD HL,DE
        JR STORE
; IBM 3740 uses 26 skewed 128-byte records per track. Translate the
; record before choosing the quarter of a 512-byte HBIOS sector.
IBM:    LD DE,(BIO_SECTOR)
        LD A,D
        OR A
        JP NZ,Z_BADIX
        LD A,E
        CP 26
        JP NC,Z_BADIX
        ADD HL,DE               ; HL pointed to SPT
        LD DE,19
        ADD HL,DE
        LD C,(HL)
        DEC C
        LD B,0
        LD HL,(BIO_TRACK)
        LD A,H
        OR A
        JP NZ,Z_BADIX
        LD A,L
        CP 77
        JP NC,Z_BADIX
        ADD HL,HL
        LD D,H
        LD E,L
        ADD HL,HL
        ADD HL,DE
        ADD HL,HL
        ADD HL,HL
        ADD HL,DE
        ADD HL,BC
        LD A,L
        AND 3
        LD (BIO_QUART),A
        SRL H
        RR L
        SRL H
        RR L
        INC H
STORE:  LD (ZP_OFFSET),HL
        LD A,2
        LD (ZP_SIZE),A
        JP HBOK
        DS 09D6H-$
HBOK:''')
        src = splice(src,'Z_TRANSFER:', 'Z_BOOTREAD:', '''Z_TRANSFER:
        PUSH AF
        LD A,(BIO_DRIVE)
        LD (07822H),A
        POP AF
        LD DE,(ZP_OFFSET)
        JP 0780CH
        DS 0A60H-$''')
        src = splice(src,'Z_BOOTIO:', 'Z_API:', '''Z_BOOTIO:
        OR A
        JR NZ,HBNO
        LD A,C
        OR A
        JR NZ,HBNO
        CALL 07809H
        PUSH AF
        LD DE,128
        ADD HL,DE
        POP AF
        RET
HBNO:   LD A,1
        OR A
        RET
        DS 0AD1H-$''')
    src = src.replace('IN A,(0)', 'CALL 07806H').replace('IN A,(1)', 'CALL 07803H')
    src = src.replace('OUT (1),A', 'CALL 07800H').replace('OUT (5),A','NOP\n        NOP')
    src = re.sub(r'OUT +\((10|17|25|160)\),A', 'NOP\n        NOP', src)
    src = re.sub(r'IN +A,\(2[56]\)', 'LD A,0',src)
    return src
