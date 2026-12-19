"""Bind the isolated BASIC image after include expansion and before assembly."""
import re


def splice(src, start, end, body):
    lo = src.index(start)
    return src[:lo] + body + '\n' + src[src.index(end, lo):]


def bind(name, src):
    read = 'LD A,(0FFE0H)\n        SUB 089H'
    if name in ("bdos","recovery-boot","system","recovery"):
        src=src.replace("        LD A,0AAH\n        OUT (160),A\n        LD A,080H\n        OUT (160),A","        DI")
    if name == 'console':
        src = src.replace('cpmsim commands', 'HBIOS study').replace('A0:EXIT halts cpmsim.', 'A0 only. BASIC.')
    if name == 'gates':
        src = src.replace('IN A,(MMU)', read).replace('OUT (MMU),A', '''PUSH AF
        ADD A,089H
        CALL 0FFF3H
        POP AF''')
    if name == 'bridge':
        src = src.replace('OUT (21),A', '''LD SP,0FDF0H
        ADD A,089H
        CALL 0FFF3H''')
    if name == 'system':
        src = splice(src, '        OUT (23),A', '        LD HL,03000H', '''        CALL WARMKIT
        LD A,(0FFE0H)
        CP 089H
        JP NZ,FAIL''')
    if name in ('manager', 'recovery-return'):
        src = src.replace('IN A,(21)', read)
    if name == 'memquery':
        src = src.replace('IN A,(22)', 'LD A,128')
    if name in ('reader','recovery-boot'):
        src = splice(src,'READ:   LD A,D','        OR A\n        RET NZ', 'READ:   CALL 07809H')
    if name == 'recovery':
        src = src.replace("R: recovery  Enter: boot", "HBIOS engineering boot")
        src = splice(src,'; cpmsim seconds','AUTO:', '        JR AUTO')
    if name == 'mapper':
        src = splice(src,'  ; cpmsim geometry interface v2','        POP IX\n        XOR A', '''        LD A,(ZP_DRIVE)
        OR A
        JP NZ,Z_BADIX
        LD A,(ZP_SIZE)
        CP 2
        JP NZ,Z_BADIX
        LD HL,(ZP_TBYT)
        LD DE,5120
        OR A
        SBC HL,DE
        JP NZ,Z_BADIX
        JP HBOK
        DS 09D6H-$
HBOK:''')
        src = splice(src,'Z_TRANSFER:', 'Z_BOOTREAD:', '''Z_TRANSFER:
        LD (ZP_COMMAND),A
        LD A,(ZP_TRACK)
        CP 160
        JR NC,HBERR
        LD D,A
        LD A,(ZP_OFFSET)
        OR A
        JR NZ,HBERR
        LD A,(ZP_OFFSET+1)
        SRL A
        JR C,HBERR
        CP 10
        JR NC,HBERR
        LD E,A
        LD A,(ZP_COMMAND)
        JP 0780CH
HBERR:  LD A,1
        OR A
        RET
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
