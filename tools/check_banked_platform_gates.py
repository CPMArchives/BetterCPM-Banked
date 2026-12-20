"""Exercise 1.0.3 native gates with synthetic endpoints on two headless Z80s."""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

from build_banked import BANK, drive_source
from check_banked_calls import assemble, check

ASM = shutil.which('z80asm')


def switches(source, rc):
    if not rc:
        return source.replace('MMU     EQU 21', 'MMU     EQU 64')
    # Test with interrupts disabled. No readable selector on this board.
    # All gateway switch sites already have SP in common memory.
    return (source.replace('IN A,(MMU)', 'LD A,(SHADOW)')
            .replace('OUT (MMU),A', '''PUSH AF
        ADD A,A
        ADD A,32
        OUT (78H),A
        INC A
        OUT (79H),A
        POP AF
        LD (SHADOW),A''')
            .replace('BOUND:', 'SHADOW: DB 0\nBOUND:'))


def run(lab, work, rc):
    target = 'RC2014' if rc else 'IMSAI'
    split = 0x8000 if rc else 0xc000
    port = 0x81 if rc else 2
    source = drive_source((BANK/'gates.mac').read_text(), True)
    source = 'TIMER EQU 0\nNDRSPACE EQU 0\nSLOTS EQU 20480\n' + source.replace(
        'CBSP    EQU 07200H', 'CBSP    EQU 017F4H')
    gates, g = assemble(work, ASM, 'gates', switches(source, rc), 0x4000)
    end = g['BOUND'] + 32
    check(g['GATE'] == 0xf900 and end <= 0xfe00, 'gate or entry stack exceeds budget')
    check(g['OSEND'] <= 0x4300 and g['PROVEND'] <= 0x6100, 'private gate overflow')
    code = []
    data = []

    def copy(addr, blob):
        label = 'BLOB' + str(len(data))
        code.append(f'''        LD HL,{label}
        LD DE,{addr}
        LD BC,{len(blob)}
        LDIR''')
        rows = ['        DB ' + ','.join(map(str, blob[i:i+12])) for i in range(0, len(blob), 12)]
        data.append(label + ':\n' + '\n'.join(rows))

    def install(addr, name, text):
        body = f'        ASEG\n        ORG {addr}\n{text}\n        END\n'
        blob, _ = assemble(work, ASM, name, body, addr)
        copy(addr, blob)
        return len(blob)

    def select(bank):
        if rc:
            code.append(f'''        LD A,{32+bank*2}
        OUT (78H),A
        INC A
        OUT (79H),A
        LD A,{bank}
        LD ({g['SHADOW']}),A''')
        else:
            code.append(f'        LD A,{bank}\n        OUT (40H),A')

    code.append('        DI')
    if not rc:
        code.append('        LD A,0C0H\n        OUT (0F3H),A\n        NOP\n        NOP\n        NOP')
    copy(g['GATE'], gates[0xf900-0x4000:])
    code.append(f"""        LD A,05AH
        LD ({g['BOUND']}),A
        LD ({g['XSTACK']}),A""")
    select(0)
    copy(0x4000, gates[:g['OSEND']-0x4000])
    # The private BDOS stand-in calls the actual bank 2 leaf gateway, then
    # checks GET and PUT across the split and refusal to overwrite F900h.
    length = install(0x1000, 'dispatch', f'''        LD A,({g['VECTOR']})
        CP 2
        JR NZ,BDOS
        LD A,37
        RET
BDOS:   CP 255
        JR NZ,FAIL
        CALL {g['ECHO']}
        CP 78
        JR NZ,FAIL
        CALL {g['LEAF']}
        CP 77
        JR NZ,FAIL
        LD HL,{split-64}
        LD C,128
        CALL {g['GET']}
        OR A
        JR NZ,FAIL
        LD HL,{g['WINDOW']}
        LD B,128
NEXT:   LD A,(HL)
        CP 05AH
        JR NZ,FAIL
        CPL
        LD (HL),A
        INC HL
        DJNZ NEXT
        LD HL,{split-64}
        LD C,128
        CALL {g['PUT']}
        OR A
        JR NZ,FAIL
        LD HL,0F881H
        LD C,128
        CALL {g['PUT']}
        CP 0FFH
        JR NZ,FAIL
        LD A,42
        RET
FAIL:   LD A,68
        OUT ({port}),A
        HALT''')
    check(length < 256, 'dispatch overlap')
    install(0x1100, 'callback', f"        CALL {g['LEAF']}\n        INC A\n        RET")
    install(0x1200, 'cold', f'''        LD HL,256
        LD ({end-4}),HL
        LD HL,{g['BIOS']+3}
        LD ({end-2}),HL
        LD HL,{end-4}
        LD ({g['USERSP']}),HL
        LD SP,{g['XTOP']}
        XOR A
        PUSH AF
        INC A
        JP {g['TOUSER']}''')
    install(0x1300, 'warm', '\n'.join(
        f'        LD A,{v}\n        OUT ({port}),A' for v in b'PASS') + '\n        HALT')
    select(2)
    copy(0x6000, gates[0x2000:g['PROVEND']-0x4000])
    install(0x2000, 'echo', f"        CALL {g['PRINT']}\n        RET")
    install(0x2400, 'leaf', '        LD A,77\n        RET')
    select(1)
    install(5, 'vector', "        JP 0F900H")
    # Fill the entire tail of the transient, including the disposable
    # installer. No bytes of the probe's working stack live in that tail.
    install(0x100, 'user', f'''        LD HL,FIRST
        LD DE,0F900H-FIRST
FILL:   LD (HL),05AH
        INC HL
        DEC DE
        LD A,D
        OR E
        JR NZ,FILL
        CALL {g['BIOS']+6}
        CP 37
        JR NZ,FAIL
        CALL 5
        CP 42
        JR NZ,FAIL
        LD A,({g['BOUND']})
        CP 05AH
        JR NZ,FAIL
        LD A,({g['XSTACK']})
        CP 05AH
        JR NZ,FAIL
        LD HL,FIRST
        LD DE,{split-64}-FIRST
        LD C,05AH
        CALL CHECK
        LD DE,128
        LD C,0A5H
        CALL CHECK
        LD DE,0F900H-{split+64}
        LD C,05AH
        CALL CHECK
        RET
CHECK:  LD A,(HL)
        CP C
        JR NZ,FAIL
        INC HL
        DEC DE
        LD A,D
        OR E
        JR NZ,CHECK
        RET
FAIL:   LD A,85
        OUT ({port}),A
        HALT
FIRST:''')
    code.append('        JP 0F903H')
    text = '\n'.join(['        ASEG', '        ORG 0C000H'] + code + data + ['        END\n'])
    boot, _ = assemble(work, ASM, 'setup', text, 0xc000)
    check(len(boot) < 0x1000, 'test overlaps IMSAI boot overlays')
    if rc:
        stub, _ = assemble(work, ASM, 'rom', f'''        ASEG
        ORG 0
        DI
        LD A,62
        OUT (7AH),A
        INC A
        OUT (7BH),A
        LD A,3
        OUT (80H),A
        LD A,21
        OUT (80H),A
        LD HL,START
        LD DE,0C000H
        LD BC,{len(boot)}
        LDIR
        JP 0C000H
START:  END
''', 0)
        (work/'test.rom').write_bytes((stub + boot).ljust(524288, b'\0'))
        cmd = [lab/target/'rc2014', '-b', '-a', '-r', 'test.rom']
        result = subprocess.run(cmd, cwd=work, stdin=subprocess.DEVNULL, capture_output=True,
                                timeout=10, check=True)
        check(result.stdout == b'PASS', repr(result.stdout[-320:] + result.stderr[-240:]))
    else:
        # Execute from an actual FIF disk via the MPU-A ROM, with overlays.
        from test_imsai_system import Terminal
        loader = (BANK.parent/'platform/imsai/boot.mac').read_text()
        count = (len(boot)+127)//128
        check(count <= 22, 'setup exceeds first track')
        loader = loader.replace('0,010H', '0,0C0H').replace('LD D,4', f'LD D,{count}')
        loader = loader.replace('JP 01000H', 'JP 0C000H')
        sector, _ = assemble(work, ASM, 'sector', loader, 0)
        check(len(sector) == 128, 'boot sector')
        (work/'disks').mkdir()
        (work/'disks/disk.map').write_text('drivea.dsk\n#\n#\n#\n')
        (work/'disks/drivea.dsk').write_bytes((sector.ljust(512, b'\0') + boot).ljust(77*26*128, b'\xe5'))
        (work/'system.conf').write_text('sio1a_baud_rate 0\nsio1a_upper_case 0\n'
            'sio1a_strip_parity 0\nsio1a_drop_nulls 0\n[MEMORY 1]\n'
            'ram 0,256\nrom 0xd8,8,mpu-a-rom.hex\nboot 0xd800\n')
        terminal = Terminal(lab/target/'imsaisim', work)
        try:
            terminal.expect('PASS', 8)
        finally:
            terminal.close()
    print(f"{target} PASS split={split:04X} gate={g['GATE']:04X} bound={g['BOUND']:04X} "
          f"stack_end={end:04X} free={65536-end} below_FE00={0xfe00-end}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lab', type=Path)
    args = parser.parse_args()
    for rc in (False, True):
        with tempfile.TemporaryDirectory() as tmp:
            run(args.lab.resolve(), Path(tmp), rc)
