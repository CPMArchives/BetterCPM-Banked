"""Bind the RomWBW CONFIG front end and its standalone ASSIGN peer."""
import shutil
from check_banked_calls import assemble
from fixtures.hbios103.bind import splice


def configure(root, b, cli, change):
    common = (b/'romwbw/native-cli.inc').read_text()
    src = cli.read_text()
    src = src.replace('; @show-host@', '''LD A,(VI+11)
        CALL NNAME
        CALL PUTS''').replace("DB 'IDE0  Slice ',0","DB '  Slice ',0")
    src = src.replace('; @show-unit@', '''LD A,(VI+3)
        CALL NNAME
        CALL PUTS
        LD DE,0''').replace("DB 'IDE0  Fixed slice ',0","DB '  Fixed slice ',0")
    src = src.replace('; @choose-host@', '''LD HL,NASK
        CALL VDINPUT
        CALL TWODIG
        CP 16
        JP NC,LDEDIT
        CALL NNAME
        JP Z,LDEDIT
        LD A,(NSEL)
        LD (PROFILE+3),A''')
    src = src.replace('IDE0 slice [0-15]', 'Slice [0-63]').replace('[N] IDE0 slice','[N] Native slice')
    src = src.replace('IDE0  HD512   8 MiB slices 0-15','Native layout follows the boot disk. ASSIGN /L lists units.')
    src = splice(src,'VDISK:  ; @parse-host@','VNUMBER:', '''VDISK:  PUSH HL
        PUSH BC
        CALL NFIND
        POP BC
        JP C,USAGE
        LD (VI+11),A
        POP DE
        LD A,E
        SUB L
        ADD A,B
        LD B,A
        CALL VSPACE
        CALL VDIGIT
        LD C,A
        LD A,B
        OR A
        JP Z,VSLICE
        LD A,(HL)
        CP ' '
        JP Z,VSLICE
        LD A,C
        ADD A,A
        LD C,A
        ADD A,A
        ADD A,A
        ADD A,C
        LD C,A
        CALL VDIGIT
        ADD A,C
        CP 64
        JP NC,USAGE
        LD C,A
        JP VSLICE''')
    change(b/'config-save.inc','        LD HL,0081H','        CALL NINIT\n        LD HL,0081H')
    cli.write_text(src + "\nNASK: DB 13,10,'HBIOS unit [0-15] (see ASSIGN /L): ',0\n" + common)
    # Both transients use the same drive reset and gate error handling.
    commands = (b/'romwbw/assign-cli.mac').read_text()
    ops = src[src.index('VRESET:'):src.index('VDIGIT:')]
    messages = src[src.index('VOK:'):src.index('VFORM:')]
    code = commands.replace('; @native@',common).replace('; @ops@',ops+messages)
    (root/'assign.com').write_bytes(assemble(root,shutil.which('z80asm'),'assign-cli',code,256)[0])
