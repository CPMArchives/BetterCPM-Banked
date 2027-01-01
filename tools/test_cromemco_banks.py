"""Boot a disposable RDOS disk and exercise a replicated Z80 bank gateway."""
import argparse
from pathlib import Path
import tempfile

from test_cromemco_hardware import SOURCE, IMAGE_BYTES, assemble, run

PROBE = """
        ASEG
        ORG 01000H
        INCLUDE hardware.inc
        DI
        LD A,0C0H
        OUT (CM_SSTAT),A
        LD A,1
        OUT (002H),A
        XOR A
        OUT (002H),A
; Broadcast only during installation. The low stack stays in bank zero.
        LD A,081H
        OUT (040H),A
        LD HL,GATE
        LD DE,0FD00H
        LD BC,GEND-GATE
        LDIR
        LD A,1
        OUT (040H),A
; Synthetic CALL 5 vector, not a BDOS implementation.
        LD A,0C3H
        LD (5),A
        LD HL,0FD00H
        LD (6),HL
        LD SP,0FD00H
        LD HL,05AA5H
        PUSH HL
        LD D,0
PASSNO: LD E,1
NEXT:   LD A,E
        CALL 5
        OR A
        JR NZ,FAIL
        IN A,(040H)
        CP 1
        JR NZ,FAIL
        SLA E
        JP P,NEXT
        INC D
        LD A,D
        CP 2
        JR NZ,PASSNO
; Copy one patterned record from bank zero to bank six through registers.
        LD HL,07FC0H
        LD B,128
FILL:   LD (HL),B
        INC HL
        DJNZ FILL
        LD D,2
        CALL 5
        OR A
        JR NZ,FAIL
        LD HL,07FC0H
        LD B,128
SOURCE: LD A,(HL)
        CP B
        JR NZ,FAIL
        INC HL
        DJNZ SOURCE
        POP HL
        LD A,H
        CP 05AH
        JR NZ,FAIL
        LD A,L
        CP 0A5H
        JR NZ,FAIL
        LD HL,OK
        JR DONE
FAIL:   LD HL,BAD
DONE:   CALL CM_STRING
        LD A,0AAH
        OUT (0A0H),A
        LD A,080H
        OUT (0A0H),A
        HALT
; Position independent. No stack use until bank zero is restored.
GATE:   LD C,A
        LD A,D
        CP 2
        JR Z,COPY
        LD A,C
        OUT (040H),A
        IN A,(040H)
        CP E
        JR NZ,ERROR
        LD A,D
        OR A
        JR NZ,VERIFY
        LD A,E
        LD (07FFFH),A
        CPL
        LD (08000H),A
        LD (0C000H),A
        LD (0FFFFH),A
        JR GOOD
VERIFY: LD A,(07FFFH)
        CP E
        JR NZ,ERROR
        LD A,E
        CPL
        LD HL,08000H
        CP (HL)
        JR NZ,ERROR
        LD HL,0C000H
        CP (HL)
        JR NZ,ERROR
        LD HL,0FFFFH
        CP (HL)
        JR NZ,ERROR
        JR GOOD
COPY:   LD HL,07FC0H
        LD B,128
MOVE:   LD C,(HL)
        LD A,040H
        OUT (040H),A
        LD (HL),C
        LD A,1
        OUT (040H),A
        INC HL
        DJNZ MOVE
        LD A,040H
        OUT (040H),A
        LD HL,07FC0H
        LD B,128
DEST:   LD A,(HL)
        CP B
        JR NZ,ERROR
        LD (HL),0
        INC HL
        DJNZ DEST
GOOD:   LD B,0
        JR BACK
ERROR:  LD B,1
BACK:   LD A,1
        OUT (040H),A
        LD A,B
        RET
GEND:
OK:     DB 'CROMEMCO SEVEN BANKS AND RECORD PASS',13,10,0
BAD:    DB 'CROMEMCO BANK FAIL',13,10,0
        INCLUDE console.inc
        END
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assembler', type=Path, default=Path.home() / 'bin/z80asm')
    parser.add_argument('--simulator', type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        asm = args.assembler.resolve()
        boot = assemble(asm, (SOURCE / 'boot.mac').read_text(), work / 'boot.bin', 0x80)
        probe = assemble(asm, PROBE, work / 'probe.bin', 0x1000)
        if len(boot) != 128 or len(probe) > 1024:
            raise ValueError('RDOS loader size mismatch')
        disks = work / 'disks'
        disks.mkdir()
        (disks / 'disk.map').write_text(''.join(f'drive{x}.dsk\n' for x in 'abcd'))
        for letter in 'abcd':
            data = boot + probe.ljust(1024, b'\0') if letter == 'a' else b''
            (disks / f'drive{letter}.dsk').write_bytes(data.ljust(IMAGE_BYTES, b'\xe5'))
        (work / 'system.conf').write_text(
            'fp_port 10\n[MEMORY 1]\nram 0,256\nrom 0xc0,32,rdos252.hex\nboot 0xc000\n')
        code, transcript, _ = run(args.simulator.resolve(), work)
        print(transcript)
        if code or 'CROMEMCO SEVEN BANKS AND RECORD PASS' not in transcript or 'BANK FAIL' in transcript:
            raise RuntimeError('bank diagnostic failed')


if __name__ == '__main__':
    main()
