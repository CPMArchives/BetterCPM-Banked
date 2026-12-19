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
        src = src.replace('cpmsim commands', 'HBIOS study').replace('A0:EXIT halts cpmsim.', 'A0 only. BASIC.')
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
    if name == 'mapper':
        # Classic RomWBW hd512. Keep the published mapper entry addresses.
        src = splice(src,'Z_MAP:', '        POP IX\n        XOR A', '''Z_MAP:
        PUSH IX
        LD A,(BIO_DRIVE)
        OR A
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
        LD DE,(BIO_SECTOR)
        LD A,D
        OR A
        JP NZ,Z_BADIX
        LD A,E
        CP 64
        JP NC,Z_BADIX
        AND 3
        LD (BIO_QUART),A
        SRL E
        SRL E
        ADD HL,DE
        LD (ZP_OFFSET),HL
        LD A,2
        LD (ZP_SIZE),A
        JP HBOK
        DS 09D6H-$
HBOK:''')
        src = splice(src,'Z_TRANSFER:', 'Z_BOOTREAD:', '''Z_TRANSFER:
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
