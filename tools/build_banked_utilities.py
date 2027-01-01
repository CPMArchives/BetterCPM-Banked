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

    edit('utilities/stat.mac','        CALL    CHECKSLASH              ; reject unknown slash options first\n        CALL    FOLDTAIL                ; CCP preserves original command-tail case',
         '        CALL    FOLDTAIL\n        CALL    PGPARSE\n        CALL    CHECKSLASH')
    edit('utilities/stat.mac','PRINT:  LD      C,9                     ; print $-terminated string',
         (tree/'src/banked/stat-pause.inc').read_text()+
         'PRINT:  LD A,(PGEN)\n        OR A\n        JP NZ,PGTEXT\n        LD C,9')
    edit('utilities/stat.mac','        LD      E,A\n        LD      C,2\n        CALL    BDOS\n        POP     BC',
         '        LD E,A\n        LD A,(PGEN)\n        OR A\n        LD A,E\n        JR Z,PGRAW\n        CALL PGCHAR\n        JR PGPOP\nPGRAW:  LD C,2\n        CALL BDOS\nPGPOP:  POP BC')
    # Standard utility menus and terminal routines, with Banked persistence.
    from banked_disk_ui import config
    edit('banked/config-save.inc','        CALL SPACES\n        JP Z,SHOW\n        LD DE,OPTION',
         '        CALL SPACES\n        JP Z,CFMENU\n        LD DE,OPTION')
    edit('banked/config-save.inc','        JP NZ,USAGE\n        LD (TAILPTR),HL',
         '        JP NZ,CFOPTIONS\n        LD (TAILPTR),HL')
    edit('banked/config-save.inc','        LD (TAILPTR),HL','MAPSAVE: LD (TAILPTR),HL')
    edit('banked/config-save.inc','        JR NZ,VOLUME\n        JP 0','        JR NZ,VOLUME\n        JP CFRETURN')
    edit('banked/config-show.mac','        JR NZ,NEXT\n        JP 0','        JR NZ,NEXT\n        JP CFRETURN')
    edit('banked/config-show.mac','        END\n',config()+'\n        END\n')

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
         "('MEM | LOG', 'Memory or startup. Add /PAUSE for paging.')")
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
    info = tree/'src/banked/info-variables.mac'
    info.write_text(info.read_text().split('TEXT:')[0]+"""TEXT:   DB 'Banked 1.0.3   B: utilities   C: documentation   D: examples',13,10
        DB 'Try HELP, STAT MEM /PAUSE or CONFIG. EXIT halts cpmsim.',13,10,0
        END
""")
    module = tree/'tools/build_banked.py'
    text = module.read_text().replace('BetterCP/M Banked 1.0   Memory map (cpmsim trial)', 'BetterCP/M Banked 1.0.3 Memory map (cpmsim)').replace(
        "f'MMU split {split:04X}", """f'3 private banks x {split//1024} KiB + {(65536-split)//1024} KiB shared'
              f' = {(65536+2*split)//1024} KiB physical RAM\\r\\n'
              f'MMU split {split:04X}""")
    text = text.replace('    return header.encode(), body.encode()',
                        r"    body += f'Maximum loadable COM: {gate-256} bytes\r\n'"+'\n    return header.encode(), body.encode()')
    module.write_text(text)
    edit('utilities/common/noahresident-data.inc','NR_DEFPATH: DB 1,0','NR_DEFPATH: DB 2,0')
    edit('utilities/common/noahresident.inc','NR_OPEN:\n LD A,(NR_DRIVE)', 'NR_OPEN:\n JR NR_DEFAULT\n LD A,(NR_DRIVE)')
    from banked_support import adapt_fdb
    adapt_fdb(tree, edit)
    topics = tree/'src/help'
    for file in topics.glob('*.HLP'):
        body = re.sub(r'C0:(?=COMPARE|PATCH|NOAH)', 'B0:', file.read_text())
        if file.stem == 'NOAH':
            body = body.replace('A0:HELP','B0:HELP').replace(
                'On the experimental\nset, enter C0: before running the following commands.',
                'Banked loads the\noverlay from B0. Run NOAH from your work area.')
        file.write_text(body)
    index = topics/'_INDEX.HLP'
    index.write_text(index.read_text().replace('Manage command processor extensions.',
        'Inspect the fixed command processor.').replace('Mount a host image in cpmsim.',
        'List backing images.').replace('Read or set the clock.', 'Read the host clock.').replace(
        'Install or export a boot system.', 'Back up or install disks offline.') + """
## Banked session

- [INFO](INFO.HLP) Find utilities, documentation and examples.
- [ENV](ENV.HLP) Inspect session variables.
- [DEV](DEV.HLP) Inspect and change list routing.
- [MONITOR](MONITOR.HLP) Choose the console.
- [COLD](COLD.HLP) Restart Banked.
- [EXIT](EXIT.HLP) Stop cpmsim.
""")
    for part in (tree/'src/banked/utility-help.txt').read_text().split('# ')[1:]:
        (topics/(part.split()[0]+'.HLP')).write_text('# '+part)

    edit('banked/session-startup.inc', 'Banked 1.0   cpmsim', 'Banked 1.0.3 cpmsim')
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
    edit('utilities/help.mac', 'default_path: DB 1,1,0', 'default_path: DB 1,3,0')
    edit('utilities/help/help-args.inc', '        LD HL,layout_table', '        JR path_default\n        LD HL,layout_table')


def build(tree):
    for name in ('src','tools','metadata'):
        shutil.copytree(ROOT/name, tree/name, ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(ROOT/'third_party/ted', tree/'third_party/ted')
    # Standalone builds use the 1.4.1 query recognizer. The frozen kernel
    # builder still verifies its original SUBMIT fixture during bootstrap.
    query = tree/'src/utilities/common/version.inc'
    original = query.read_bytes()
    shutil.copyfile(tree/'src/banked/standard141-version.inc',query)
    adapt(tree)
    for name in ('pip','era','type','ren','rcp_transients','noah','time'):
        subprocess.run([sys.executable,'-B','tools/build_'+name+'.py','--assembler',shutil.which('z80asm')],
                       cwd=tree,check=True)
    subprocess.run([sys.executable, '-B', 'tools/build_banked_utilities.py', '--local'], cwd=tree, check=True)
    query.write_bytes(original)


def local():
    from banked_cli import frontend
    import build_ted
    import build_help
    from check_banked_calls import assemble
    asm = Path(shutil.which('z80asm'))
    out = ROOT/'build/utilities'
    import build_fdb
    build_fdb.build(asm, out)
    size = (out/'FDB.COM').stat().st_size
    if size > 0x5f80:
        raise ValueError('FDB exceeds CONFIG staging memory')
    menu = ROOT/'src/banked/config-show.mac'
    menu.write_text(menu.read_text().replace('FDSIZE EQU 21376',f'FDSIZE EQU {(size+127)//128*128}'))
    build_ted._build(asm, out)
    build_help.assemble_reader(asm, out)
    (out/'HELP.LBR').write_bytes(build_help.help_library(ROOT/'src/help'))
    for cmd, name in [('CPX','cpx-profile'), ('DUP','dup'), ('MOUNT','mount-list'), ('VER','ver')]:
        from banked_disk_ui import dup
        src = dup() if cmd=='DUP' else (ROOT/'src/banked'/(name+'.mac')).read_text()
        src = src.replace('        INCLUDE tpa.inc',(ROOT/'src/banked/tpa.inc').read_text())
        code, _ = assemble(out, asm, name, frontend(ROOT, cmd, src), 256)
        (out/(cmd+'.COM')).write_bytes(code)
    from utility_versions import expand_versions
    # Standard interactive exercises. There is no RSX 1 MCON service to
    # reset a partial sequence, report cursor state or queue a VT52 ID.
    for cmd, clear in [('ANSITST',"27,'[2J',27,'[H'"),('ADMTST','26'),('VT52TST',"27,'H',27,'J'")]:
        path = ROOT/'src/utilities'/(cmd.lower()+'.mac')
        src = path.read_text()
        src = src[:src.index('ARG_OK:')]+'ARG_OK:\n'+src[src.index('        LD A,4\n        CALL INVOKE'):]
        src = src[:src.index('        LD DE,PARTIAL')]+src[src.index('        LD DE,RESET'):]
        src = src.replace('        LD HL,(SERVICE)\n        JP (HL)',
                          "        LD DE,CLEARSCREEN\n        JP PRINT\nCLEARSCREEN: DB "+clear+",0")
        src = src.replace('Parser reset: readable text after incomplete address.',
                          'MCON parser reset unavailable on Banked.')
        src = src.replace('VT52 test -- identification reply ESC / K passed.',
                          'VT52 test -- MCON identification unavailable.')
        if cmd=='ADMTST':
            src = src[:src.index('        LD A,3\n        LD C,0')]+"""        LD DE,SHOW_CURSOR
        CALL PRINT
        LD DE,CURSOR_OK
"""+src[src.index('        LD DE,CURSOR_OK\n')+len('        LD DE,CURSOR_OK\n'):]
            src = src.replace('Cursor OFF/ON query passed.', 'MCON cursor query unavailable.')
            src = src.replace('Parser reset: this text should remain readable.', 'MCON parser reset unavailable on Banked.')
            src = src.replace('requires ADM3A.RSX.', 'use an ADM-3A terminal.')
        path.write_text(src)
        src = expand_versions(src).replace('        CSEG\n        .PHASE 0100H',
              '        ASEG\n        ORG 0100H').replace('        .DEPHASE\n','')
        code, _ = assemble(out, asm, cmd.lower(), src, 256)
        (out/(cmd+'.COM')).write_bytes(code)


if __name__ == '__main__':
    if sys.argv[1:] == ['--local']:
        local()
    else:
        build(Path(sys.argv[1]).resolve())
