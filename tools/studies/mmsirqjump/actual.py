from pathlib import Path as P
import subprocess
p=P('wide.mac')
s=p.read_text().replace('        CALL CHECKV','        CALL CHECKV\n        CALL REALV')
t='''
REALV:  LD (REALSP+1),SP
        LD HL,REALPOS
REALLOOP: LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD (REALNEXT+1),HL
        LD A,D
        OR E
        JR Z,EXTRA
        LD (REALSET+1),DE
        EX DE,HL
        LD DE,-4
        ADD HL,DE
        LD (READGUARD+1),HL
        LD (REPAIR+1),HL
        LD DE,HELD4
        LD BC,4
        LDIR
        LD HL,(READGUARD+1)
        LD (HL),5AH
        INC HL
        LD (HL),0A5H
REALSET:LD SP,0
        LD BC,01234H
        LD DE,0
        LD A,0D5H
        CALL 0FD33H
        DI
        LD (REALOUT),SP
REALSP: LD SP,0
        LD DE,01234H
        OR A
        SBC HL,DE
        JP NZ,REALBAD
        LD HL,(REALSET+1)
        LD DE,(REALOUT)
        OR A
        SBC HL,DE
        JP NZ,REALBAD
READGUARD:LD HL,(0)
        LD DE,0A55AH
        OR A
        SBC HL,DE
        LD A,234
        JR Z,REALOK
        LD A,235
REALOK: OUT (115),A
        LD HL,HELD4
REPAIR: LD DE,0
        LD BC,4
        LDIR
REALNEXT:LD HL,0
        JP REALLOOP
EXTRA:  LD BC,1
        LD DE,XLAT
        XOR A
        CALL 0FD33H
        DI
        LD DE,009BH
        OR A
        SBC HL,DE
        JP NZ,REALBAD
'''+''.join(f'''        LD A,93H
        CALL 0{0xfd03+3*n:X}H
        DI
        CP 255
        JP NZ,REALBAD
        LD A,H
        OR L
        JP NZ,REALBAD
''' for n in range(17,25))+'''
        LD A,244
        OUT (115),A
        RET
REALBAD:LD A,249
        OUT (115),A
        RET
XLAT:   DB 44H,09BH
HELD4:  DS 4,0
REALOUT:DW 0
REALPOS:DW 0102H,0103H,07FFFH,08000H,08001H,08002H,08FFFH,09000H,09001H,09002H,0FCFFH,0FD00H,0
'''
p.write_text(s.replace('MARK:   DB',t+'MARK:   DB'))
subprocess.run(['z80asm','-fb','-lactual.lst','-owide.bin','wide.mac'],check=True)
