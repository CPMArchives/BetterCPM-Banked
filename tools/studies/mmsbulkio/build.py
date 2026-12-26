from pathlib import Path as P
import sys
variant=sys.argv[1]
assert variant in ('fast','cache','base')
if variant=='base':sys.exit()
p=P('dispatch.mac')
s=p.read_text()
def edit(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
edit('FILL:   LD A,2','''FILL:   LD HL,01D80H
        LD DE,01D81H
        LD BC,127
        LD A,(VALUE)
        LD (HL),A
        LDIR
        LD A,2''')
edit('        CALL FETCHR','        CALL FINDU')
edit('NOHIGH: LD HL,(POS)','''NOHIGH: LD A,C
        CP 128
        JR NZ,SMALLIO
        LD A,(MODE)
        CP 2
        JR C,SMALLIO
        LD BC,(TEMP)
        LD DE,01D80H
        CP 4
        JR Z,READFULL
        CALL WREC
        JR FINISHIO
READFULL: CALL RREC
FINISHIO: RET C
        JP IOLOOP
SMALLIO: PUSH BC
        PUSH DE
        LD BC,(TEMP)
        LD DE,XBUF
        CALL RREC
        POP DE
        POP BC
        RET C
        LD HL,(POS)''')
edit('''REPEATB: LD A,(VALUE)
        LD B,C
MOREB:  LD (DE),A
        INC DE
        DJNZ MOREB''','''REPEATB: LD HL,01D80H
        LDIR''')
s=s[:s.index('FETCHR:')]+s[s.index('FINDU:'):]
p.write_text(s)
if variant=='cache':
 edit('INITIO: CALL CHECKR','''INITIO: XOR A
        LD (BACK),A
        CALL RESETSEQ
        CALL CHECKR''')
 edit('FWD:    LD HL,(LEFT)','''FWD:    CALL RESETSEQ
MORESEQ: LD HL,(LEFT)''')
 edit('        JR FWD','        JR MORESEQ')
 edit('        CALL FINDU\n        RET C\n        LD A,(OFFSET)','        CALL SEQ\n        RET C\n        LD A,(OFFSET)')
 edit('TEMPLATE:', '''RESETSEQ: XOR A
        LD (SRUNS),A
        LD (SRUNS+3),A
        RET
SEQ:    LD A,(BACK)
        OR A
        JP NZ,FINDU
        LD A,(OFFSET)
        AND 127
        JP NZ,FINDU
        LD HL,SRUNS
        LD A,(MODE)
        RRA
        JR NC,EVENSEQ
        LD HL,SRUNS+3
EVENSEQ: LD A,(HL)
        OR A
        JR Z,RESCAN
        DEC (HL)
        INC HL
        INC (HL)
        JR NZ,SEQOK
        INC HL
        INC (HL)
        DEC HL
SEQOK:  LD E,(HL)
        INC HL
        LD D,(HL)
        LD (TEMP),DE
        RET
RESCAN: PUSH HL
        CALL FINDU
        POP DE
        RET C
        LD A,(NEED)
        LD (DE),A
        INC DE
        EX DE,HL
        LD (HL),E
        INC HL
        LD (HL),D
        RET
TEMPLATE:''')
 p.write_text(s)
if variant=='cache':
 a=s.index('RESETSEQ:')
 b=s.index('SEQ:    LD A,(BACK)',a)
 q=P('prefix.mac')
 q.write_text(q.read_text().replace('        DS 0400H',s[a:b]+'        DS 0400H'))
 s=s[:a]+s[b:]
 edit('        JP NC,NOHIGH','        JR NC,NOHIGH')
 edit('FINISHIO: RET C\n        JP IOLOOP','FINISHIO: RET C\n        JR IOLOOP')
 edit('''        INC (HL)
        JR NZ,SEQOK
        INC HL
        INC (HL)
        DEC HL
SEQOK:  LD E,(HL)
        INC HL
        LD D,(HL)''','''        LD E,(HL)
        INC HL
        LD D,(HL)
        INC DE
        LD (HL),D
        DEC HL
        LD (HL),E''')
 p.write_text(s)
if variant=='cache':
 edit('''SEQ:    LD A,(BACK)
        OR A
        JP NZ,FINDU
        LD A,(OFFSET)
        AND 127''','''SEQ:    LD HL,(OFFSET)
        LD A,(BACK)
        OR L
        AND 127''')
 p.write_text(s)
