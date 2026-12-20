"""Reuse the Standard disk UI and DUP parser. Only replace platform operations."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UTIL = ROOT/'src/utilities'


def section(text, first, end):
    pos = text.index(first)
    return text[pos:text.index(end, pos)]


def common():
    text = (UTIL/'disk/common.inc').read_text()
    return (section(text, 'BDOS    EQU', '; A = unsigned byte') +
            section(text, 'WAITMSG:', 'CHMSG:') +
            next(line for line in text.splitlines() if line.startswith('CHMSG:')) + """
HASREV: DB 0
UI_CLEAR:
        LD A,27
        CALL PUTC
        LD HL,CLRSEQ
        JP PUTS
CLRSEQ: DB '[2J',27,'[H',0
""")


def config():
    src = (UTIL/'config.mac').read_text()
    menu = section(src,'MAIN:   LD HL,TITLE','; ====')
    menu = menu.replace('LD HL,TITLE','LD HL,CFHEAD').replace('JP Z,DONE','JP Z,0')
    menu = menu.replace('JR Z,PHYSMENU','JP Z,PHYSMENU')
    labels = section(src,'MAINMSG:DB','PHYHEAD:DB').replace(' (SYSGEN)',' (Banked)')
    loader = (UTIL/'disk/run-fdb.inc').read_text().replace('LDTABLE','LOGMENU')
    # BDOS 2 polls for BREAK during output. Keep an early ^C for KEY.
    console = common().replace('LD C,2\n        CALL BDOS','LD C,6\n        CALL BDOS')
    console = console.replace('INVPLAIN:LD C,2','INVPLAIN:LD C,6')
    return console+menu+labels+(ROOT/'src/banked/config-menu.inc').read_text().replace('; @run-fdb@',loader)


def dup():
    src = (UTIL/'dup.mac').read_text()
    parser = (UTIL/'dup-cli.inc').read_text().replace('CP 4\n','CP 16\n')
    # Logical A lives on the upper slice of P. Protect B by physical unit.
    parser = parser.replace('        JP Z,DCFAIL                    ; COPY destination A is forbidden','')
    dispatch = section(src,'        LD A,(DCMODE)','; ====').replace('CALL DP_MENU','CALL CHOICE')
    getdrive = section(src,'ASKDRV:','; ---').replace('CALL DP_DRIVE','CALL CHOICE').replace('CP 4\n','CP 16\n')
    labels = section(src,'DTITLE: DB','DFASK:')
    labels += ''.join(line+'\n' for line in src.splitlines() if line.startswith(
        ('CHEAD:', 'BHEAD:', 'DFASK:', 'SRCASK:', 'DSTASK:')))
    labels = labels.replace('A - D','A - P').replace('B - D','A - P')
    engine = (ROOT/'src/banked/dup.mac').read_text()
    engine = section(engine,'READY:  LD A,(SRC)','OPTION: LD HL') + engine[engine.index('QUERY:  LD (DE)'):]
    engine = engine.replace('        JP 0\n','        JP RESULT\n')
    return (section(src,'        ASEG','        CALL    UV_CHECK') +
            '        LD SP,4000H\n        CALL DCPARSE\n        JP C,DCBAD\n' +
            section((ROOT/'src/banked/dup.mac').read_text(),'        LD BC,181','        LD A,(80H)') +
            'DMAIN:  LD SP,4000H\n'+dispatch+getdrive+parser+labels+common()+
            (ROOT/'src/banked/dup-menu.inc').read_text()+
            engine)
