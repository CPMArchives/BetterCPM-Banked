#!/usr/bin/env python3
"""Stage separate A-P utility sources. Never change Standard builds."""
import csv
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def adapt(tree):
    from banked_cli import frontend
    for filename, cmd in [('config-show','CONFIG'),('rsx-cli','RSX')]:
        path = tree/'src/banked'/(filename+'.mac')
        path.write_text(frontend(tree, cmd, path.read_text()))

    def edit(name, before, after):
        file = tree/'src'/name
        src = file.read_text()
        if src.count(before) != 1:
            raise ValueError(f'{file}: expected one {before!r}')
        file.write_text(src.replace(before, after))

    # Generate the verbose banner from the Banked source manifest.
    with (tree/'metadata/subsystem-versions.tsv').open() as stream:
        rows = {row['component']: row for row in csv.DictReader(stream,delimiter='\t')}
    lines = []
    for key in ('CCP','BDOS','BIOS','RSX'):
        row = rows[key]
        lines.append(f"        DB '{key}: API {row['interface_version']}; implementation {row['implementation_version']}',13,10")
    edit('banked/ver.mac','; @subsystems@','\n'.join(lines))
    edit('../tools/utility_help.py', "('/SET LL HH HR MN SC', 'Set day bytes and BCD time (hex).')",
         "('', 'Host clock is read-only on Banked.')")
    edit('../tools/utility_help.py', "('CON:=CRT:', 'Assign a logical device (example).')",
         "('MEM | LOG', 'Show bank layout or startup checks.')")
    # DU_PARSE produces exactly 64 bytes (16 drives times 32 users).
    # Standard rejects bytes 16..63. On Banked every bitmap bit is in range.
    for name, end, replacement in [
        ('cpx/era-resident.inc', '        DJNZ RE_DOMAIN', '        XOR A'),
        ('utilities/era.mac', '        DJNZ E_DOMAIN', '        XOR A'),
        ('cpx/copy-select.inc', '        DJNZ CM_DOMAIN', '        XOR A'),
        ('utilities/common/noahselect.inc', '        DJNZ NS_DOMAIN_LOOP', '        XOR A'),
    ]:
        src = (tree/'src'/name).read_text()
        start = src.index('        LD HL,DU_MAP+16')
        edit(name, src[start:src.index(end,start)+len(end)], replacement)
    edit('cpx/copy-select.inc', 'CP 4\n        JR NC,CM_DERROR', 'CP 16\n        JR NC,CM_DERROR')
    for name, label in [('noahselect','NS_BAD'), ('noahpublish','NO_ERROR')]:
        edit('utilities/common/'+name+'.inc', 'CP 4\n        JP NC,'+label, 'CP 16\n        JP NC,'+label)
    edit('cpx/rcp.mac', 'CP      4\n        JP      NC,BC_DUBAD',
         'CP      16\n        JP      NC,BC_DUBAD')
    ted = tree/'src/utilities/ted/frontend.mac'
    code = ted.read_text()
    for start, stop, replacement in [
        (' ld de,TE_MCONREQ', ' call TW_INIT', ''),
        (' ld hl,(1)', ' call TE_RESTORE', ' ld hl,TA_EXIT\n call TA_PRINT\n'),
        ('TE_DISPATCH:', 'TE_PUT:', (tree/'src/banked/ted-ansi.inc').read_text()),
    ]:
        a = code.index(start)
        code = code[:a]+replacement+code[code.index(stop,a):]
    ted.write_text(code)
    clock = tree/'src/utilities/time.mac'
    text = clock.read_text()
    code = (tree/'src/banked/time-cpmsim.inc').read_text()
    text = text[:text.index('        LD      DE,TM_LOOKUP')]+code+text[text.index('TM_GOT:'):]
    # DE must still contain the year when testing February.
    text = text.replace('        EX      DE,HL\n        CALL    TM_DEC4',
                        '        PUSH    DE\n        EX      DE,HL\n        CALL    TM_DEC4\n        POP     DE')
    clock.write_text(text[:text.index('TM_UMSG:')] +
                     "TM_UMSG: DB 'Usage: TIME [/PROVIDER]',13,10,'$'\n"+text[text.index('TM_EPOCH:'):])
    edit('banked/config-show.mac', "FORMAT: DB 'MMF017$'", "FORMAT: DB 'MMF017  360 KiB$'")
    edit('banked/config-show.mac', "NAMEI:  DB 'MMI008$'", "NAMEI:  DB 'MMI008  800 KiB$'")
    edit('banked/config-show.mac', "NAMEF:  DB 'MMF055$'", "NAMEF:  DB 'MMF055  320 KiB$'")
    edit('banked/config-show.mac', "TITLE:  DB 'BetterCP/M Banked  Active drives',13,10,'$'",
         "TITLE:  DB 'Active drives (image sizes). Same unit means shared media.',13,10,'$'")
    edit('banked/info-variables.mac', "TEXT:   DB 'VAR", """TEXT:   DB 'Banked 1.0.2   E: utilities   F: archives and help   G: file tools',13,10
        DB 'Use H0: for work. STAT MEM shows the active bank layout.',13,10
        DB 'VAR""")
    edit('banked/info-variables.mac', 'Try WHO,', 'Try B1:WHO,')
    module = tree/'tools/build_banked.py'
    text = module.read_text().replace('BetterCP/M Banked 1.0   Memory map (cpmsim trial)', 'BetterCP/M Banked 1.0.2 Memory map (cpmsim)').replace(
        "f'MMU split {split:04X}", """f'3 private banks x {split//1024} KiB + {(65536-split)//1024} KiB shared'
              f' = {(65536+2*split)//1024} KiB physical RAM\\r\\n'
              f'MMU split {split:04X}""")
    text = text.replace('    return header.encode(), body.encode()',
                        r"    body += f'Maximum loadable COM: {gate-256} bytes\r\n'"+'\n    return header.encode(), body.encode()')
    module.write_text(text)
    commands = tree/'tools/build_banked_commands.py'
    script = commands.read_text()
    original = r'BIG\r\nWHO\r\n\x1a'
    if script.count(original) != 1:
        raise ValueError('review example job')
    commands.write_text(script.replace(original,r'BIG\r\nB1:WHO\r\n\x1a'))
    topics = tree/'src/help'
    for file in topics.glob('*.HLP'):
        body = re.sub(r'B0:(?=(?:CR|DASM|DDT|DLINK|DSYM|DUMP|LZH|MD5SUM|SEARCH|SQ|UNCR|UNLZH|USQ|ZSM4))',
                      'E0:',file.read_text())
        body = re.sub(r'C0:(?=COMPARE|PATCH|NOAH)', 'F0:', body)
        if file.stem == 'NOAH':
            body = body.replace('C0:', 'F0:').replace('A0:HELP','F0:HELP')
        file.write_text(body)
    for part in (tree/'src/banked/utility-help.txt').read_text().split('# ')[1:]:
        (topics/(part.split()[0]+'.HLP')).write_text('# '+part)

    edit('banked/console.mac', 'Banked 1.0   cpmsim', 'Banked 1.0.2 cpmsim')
    edit('banked/config-save.inc', '        CALL DETECT\n        CALL PRINT', '''        CALL DETECT
        LD B,6
MEDID:  LD A,(DE)
        PUSH DE
        PUSH BC
        CALL CHAR
        POP BC
        POP DE
        INC DE
        DJNZ MEDID''')
    count = 0
    for file in (tree/'src/utilities/common').glob('pip*.inc'):
        src, n = re.subn(r'CP 4(?=\n        JP NC,(?:PS_DRIVE|PT_DRIVEERR|PC_DRIVE)\b)',
                         'CP 16', file.read_text())
        if n:
            file.write_text(src)
            count += n
    if count != 8:
        raise ValueError('PIP drive validation drift')
    edit('utilities/help.mac', 'default_path: DB 1,1,0', 'default_path: DB 1,6,0')
    edit('utilities/help/help-args.inc', '        LD HL,layout_table', '        JR path_default\n        LD HL,layout_table')


def build(tree):
    for name in ('src','tools','metadata'):
        shutil.copytree(ROOT/name, tree/name, ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(ROOT/'third_party/ted', tree/'third_party/ted')
    adapt(tree)
    for name in ('pip','era','type','ren','rcp_transients','noah','time'):
        subprocess.run([sys.executable,'-B','tools/build_'+name+'.py','--assembler',shutil.which('z80asm')],
                       cwd=tree,check=True)
    subprocess.run([sys.executable, '-B', 'tools/build_banked_utilities.py', '--local'], cwd=tree, check=True)


def local():
    from banked_cli import frontend
    import build_ted
    import build_help
    from check_banked_calls import assemble
    asm = Path(shutil.which('z80asm'))
    out = ROOT/'build/utilities'
    build_ted._build(asm, out)
    build_help.assemble_reader(asm, out)
    (out/'HELP.LBR').write_bytes(build_help.help_library(ROOT/'src/help'))
    for cmd, name in [('CPX','cpx-profile'), ('DUP','dup'), ('MOUNT','mount-list'), ('VER','ver')]:
        src = (ROOT/'src/banked'/(name+'.mac')).read_text()
        src = src.replace('        INCLUDE tpa.inc',(ROOT/'src/banked/tpa.inc').read_text())
        code, _ = assemble(out, asm, name, frontend(ROOT, cmd, src), 256)
        (out/(cmd+'.COM')).write_bytes(code)
    for cmd, text in {
            'ANSITST': b'\x1b[2J\x1b[HANSI  1,1\x1b[12;20Hcenter\x1b[24;1HANSI  24,1',
            'ADMTST': b'\x1aADM-3A  1,1\x1b=+3center\x1b=7 ADM-3A  24,1',
            'VT52TST': b'\x1bH\x1bJVT52  1,1\x1bY+3center\x1bY7 VT52  24,1',
    }.items():
        # Emit literal bytes through BDOS direct console I/O, including Ctrl-Z.
        # Keep DB lines short. z80asm silently truncated the bottom labels.
        payload = text + b'\r\n\0'
        rows = ['        DB ' + ','.join(map(str,payload[i:i+12]))
                for i in range(0,len(payload),12)]
        src = """        ASEG
        ORG 0100H
        LD HL,TEXT
NEXT:   LD E,(HL)
        LD A,E
        OR A
        JP Z,0
        INC HL
        PUSH HL
        LD C,6
        CALL 5
        POP HL
        JR NEXT
TEXT:
""" + '\n'.join(rows)+'\n        END\n'
        code, _ = assemble(out, asm, cmd.lower(), frontend(ROOT, cmd, src), 256)
        if not code.endswith(payload):
            raise ValueError(cmd + ' literal output truncated')
        (out/(cmd+'.COM')).write_bytes(code)


if __name__ == '__main__':
    if sys.argv[1:] == ['--local']:
        local()
    else:
        build(Path(sys.argv[1]).resolve())
