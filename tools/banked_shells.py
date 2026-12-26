"""Link the optional sequential shell profile before calculating core CRCs."""
from binascii import crc_hqx
import importlib.util
from pathlib import Path
import struct
import subprocess

SRC = Path(__file__).resolve().parents[1]/'src/banked/shell'


def manager(source):
    """Fit the SHLL lifetime check in the existing 2 KiB leaf manager."""
    start = source.index('        CP 10\n        JR Z,HOLD')
    stop = source.index('        CALL SEAL', start)
    source = source[:start] + (SRC/'manager.inc').read_text() + source[stop:]

    # Short branches save the space needed for an exact ID match. Move only
    # the two status exits, keeping the original error values and flags.
    for label, first, last, anchor in [('BROKEN', 'INVOKE:', 'BUFFER:', 'BUFFER:'),
                                       ('ERROR', 'CHECKFILE:', 'MATCH:', 'NAME:')]:
        start = source.index(label+':')
        end = source.index('        RET\n', start) + len('        RET\n')
        block = source[start:end]
        source = source[:start] + source[end:]
        start = source.index(first)
        end = source.index(last, start)
        part = source[start:end]
        for flag in ('NZ', 'Z', 'C', 'NC'):
            if flag == 'NC' and label == 'ERROR':
                continue  # The first check cannot reach the local exit.
            part = part.replace(f'JP {flag},{label}', f'JR {flag},{label}')
        source = source[:start] + part + source[end:]
        source = source.replace('\n'+anchor, '\n'+block+anchor, 1)

    # These local JP instructions test exactly the same condition again.
    for begin, end in [('ONLY:', 'NOTOK:'), ('DIRECT:', 'D_WIDE:')]:
        a, b = source.index(begin), source.index(end)
        part = source[a:b].replace('JP Z,ERROR', 'JR Z,EMPTYX')
        if begin == 'ONLY:':
            part = part.replace('JP NZ,ERROR', 'JR NZ,NOTOK')
        source = source[:a] + part + source[b:]
    old = '        XOR 1\n        RET\nREMOVE:'
    if source.count(old) != 1:
        raise ValueError('RSX idle check moved')
    return source.replace(old, (SRC/'idle.inc').read_text().rstrip())


def ccp(includes):
    hooks = [('commands.inc', 'CR_INTER:', 'CALL    CCP_HINIT', 'CALL    011B8H'),
             ('shell.inc', 'CCP_LEOF:', 'LD      A,(CCP_CMDLEN)', 'CALL    011BBH')]
    for name, anchor, old, new in hooks:
        before, after = includes[name].split(anchor)
        if not after.splitlines()[1].strip().startswith(old):
            raise ValueError(f'CCP hook moved at {anchor}')
        includes[name] = before + anchor + after.replace(old, new, 1)


def link(builder, kernel, gates, reader):
    c = builder.shell_labels

    def assemble(name, address, **symbols):
        source = (SRC/(name+'.mac')).read_text()
        return builder.assemble('sh'+name, address, source, **symbols)[0]

    stub = assemble('reader', 0x11b8, HINIT=c['CCP_HINIT'], RESTORE=c['CCP_LURST'],
                    CHECK=reader['CRC16'])
    builder.place('shell-reader', 0x11b8, 0x1200, stub)
    code = assemble('overlay', 0x1c00, SLOT0=gates['S0'], STRIDE=gates['S1']-gates['S0'],
                    ROUTE=kernel['ROUTEX'], HINIT=c['CCP_HINIT'], FCB=c['CCP_FCB'], CMDLEN=c['CCP_CMDLEN'],
                    LOADCOM=c['CCP_LOAD'], COUNT=c['CCP_COUNT'], DATA=c['CCP_DATA'],
                    DATALOW=c['CCP_DATA'] % 256, PENDING=c['MP07'])
    if len(code) > 510:
        raise ValueError('Shell overlay overflow')
    block = code.ljust(510, b'\0')
    builder.place('shell-overlay', 0x1c00, 0x1e00,
                  block + struct.pack('>H', crc_hqx(block, 65535)))


def payload(work, files):
    """Package the optional service and build the two SDK examples."""
    sdk = SRC.parents[2]/'sdk/banked'
    spec = importlib.util.spec_from_file_location('leaf', sdk/'leaf.py')
    leaf = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(leaf)
    examples = sdk/'shell'
    (work/'shell.inc').write_bytes((examples/'shell.inc').read_bytes())

    def assemble(name, path, prefix=''):
        source = work/(name+'.mac')
        source.write_text(prefix+path.read_text())
        output = work/(name+'.bin')
        subprocess.run(['z80asm', '-fb', '-o'+output.name, source.name], cwd=work, check=True)
        return output.read_bytes()

    def emit(name, data):
        with (files/name).open('xb') as f:
            f.write(data)

    code = assemble('shservice', SRC/'service.mac')
    emit('shell.rsx', leaf.package('SHELL', 'SHLL', code, 1, large=True))
    for name in ('menu', 'files'):
        emit(name+'.com', assemble('sh'+name, examples/(name+'.mac')))
    for name, action in [('wake', 133), ('shclear', 134)]:
        emit(name+'.com', assemble('sh'+name, examples/'control.mac', f'OPCODE EQU {action}\n'))
    emit('menu.cfg', b'FILES\r\nVER /V\r\nSTAT MEM\r\n\x1a')
