"""Source linker for the optional 63 KiB MMS profiles."""
from pathlib import Path
import re
import struct

from check_banked_calls import assemble, check

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'src/banked/mms'


def stage_sources(tree, *, rc):
    """Work only on the private 63K source tree after layout selection."""
    bank = tree/'src/banked'
    builder = tree/'tools/build_banked.py'
    driver = tree/'tools/check_banked_hbios_62k.py'

    def edit(path, old, new, count=1):
        text = path.read_text()
        check(text.count(old) == count, f'MMS layout changed in {path.name}: {old}')
        path.write_text(text.replace(old, new))

    adapter = bank/'ndr-adapter.inc'
    for number in (1, 2, 3):
        edit(adapter, f'        CP {number}\n', '        DEC A\n')
    edit(adapter, '        LD A,3\n        JP LEAF', '        LD A,3\nINVOKE: JP LEAF')
    edit(adapter, '        JP LEAF\n\nREVERSE:', '        JR INVOKE\n\nREVERSE:')
    # OR A above cleared carry. Only the last chunk has H=1, so DEC
    # returns zero with carry clear and leaves HL intact on earlier chunks.
    edit(adapter, '        LD A,H\n        OR A\n        JR NZ,COMPLETE',
         '        LD A,H\n        DEC A\n        RET Z')
    edit(adapter, 'COMPLETE:\n        XOR A\n        RET\n', '')
    edit(builder, "self.component('ndr-adapter', 0x1203, 0x1300", "self.component('ndr-adapter', 0x1203, 0x12d8")
    edit(builder, "batch = self.component('batchinput', 0x5600, batch_limit, BASE=0x5600,",
         """self.component('mms-entry', 0x12d8, 0x1300,
                       source=(BANK/'mms/early.mac').read_text(), RC=%d)
        kernel, _ = self.assemble('mms-fixed', 0x5600,
                                  source=(BANK/'mms/%s.mac').read_text())
        if len(kernel) != %d:
            raise ValueError('MMS fixed slot size changed')
        self.place('mms-fixed', 0x5600, 0x5800, kernel.ljust(512, b'Z'))
        batch = self.component('batchinput', 0xc00, 0xe00, BASE=0xc00,""" %
         (int(rc), 'rc/mms' if rc else 'fixed', 506 if rc else 512))
    edit(bank/'console.mac', '        JP CCP_ENTRY', '        JP 012D8H')
    edit(bank/'recovery.mac', '        LD HL,MAPIMAGE', '        CALL 05600H', 2)
    edit(driver, '    payload = [(f.name, f.read_bytes()) for f in sorted(files.iterdir())]',
         """    from banked_mms import system_commands
    for name, data in system_commands(work, rc=not linear).items():
        with (files/name).open('xb') as output:
            output.write(data)
    payload = [(f.name, f.read_bytes()) for f in sorted(files.iterdir())]""")
    if rc:
        # These three sources are selected only for the high layout.
        for name in ('app.mac', 'landing.mac', 'switch.mac'):
            (bank/'romwbw'/name).write_text((SRC/'rc'/name).read_text())
    else:
        edit(bank/'cpmsim/linear-boot.mac','LD A,12                 ; system, TPA, services, loader, eight RAM banks',
             'LD A,16                 ; request four extra MMS banks, tolerate twelve')
        edit(builder, "self.place('common', 0x2800, 0x3000, common)",
             """self.place('common', 0x2800, 0x2af8, common)
        self.place('mms-signature', 0x2af8, 0x2afc, b'BCPB')""")
        edit(builder, "GATELEN=g['BOUND']-COMMON", "GATELEN=0x2fc")
        edit(builder, 'Unassigned common RAM', 'MMS gateway and BCPB')
        edit(builder, '{free} bytes free in common RAM', 'common tail reserved by MMS')


def module(work, name, origin, *, rc=False, transform=None, **values):
    folder = SRC/'rc' if rc else SRC
    source = (folder/(name+'.mac')).read_text()
    if '        INCLUDE profile.inc' in source:
        guard = (SRC/'profile.inc').read_text()
        guard = guard.replace('DECLINE', 'DENY' if name == 'recover' else 'BAD')
        guard = guard.replace('PLATFORM', '0FD9AH' if rc else '0FE90H')
        source = source.replace('        INCLUDE profile.inc', guard)
    if '; CLAIM-SOURCE' in source:
        source = source.replace('; CLAIM-SOURCE', (folder/'claim.inc').read_text())
    if transform:
        source = transform(name, source)
    source = ''.join(f'{key} EQU {value}\n' for key,value in values.items()) + source
    data, labels = assemble(work, 'z80asm', name, source, origin)
    for value, label in re.findall(r'^([a-f0-9]{4}) .{27}(\w+):', (work/(name+'.lst')).read_text(), re.M):
        labels[label] = int(value, 16)
    return data, labels


def system_commands(work, *, rc, transform=None):
    """Link the payload before filesystem creation. Only tests supply a transform."""
    def link(name, address, **values):
        return module(work, name, address, rc=rc, transform=transform, **values)

    commands = {'mmsfree.com': module(work, 'free', 256)[0]}
    code, _ = link('overlay', 0xfe31 if rc else 0xff65)
    raw, symbols = link('resident', 924)
    irq = raw[0x1e07-924:symbols['IRQLIMIT']-924]
    tail = raw[8192-924:-1]
    body = raw[:100] + bytes(163) + raw[263:symbols['TEMPLATE']-924] + code
    check(len(tail) == (1385 if rc else 1320), 'MMS tail budget changed')
    sizes = (len(code), len(irq))
    check(sizes == ((94, 109) if rc else (106, 217)), 'MMS gateway size')
    loader = dict(METACT=symbols['METACT']+1, FREEU=symbols['FREEU'],
                  EMPTYCT=symbols['EMPTYCT']+1, TAILSIZE=len(tail))
    setup = dict(RETIRE=symbols['RETIRE'])
    if rc:
        check(len(body) <= 4708 and symbols['PRESAVE'] == 0x1e36 and
              symbols['DISPATCH'] == 1187 and symbols['MASKS'] % 256 <= 248, 'RC service layout')
        offset = symbols['SMALLIO']-924+9
        check(raw[offset:offset+3] == struct.pack('<BH',205,symbols['RREC']), 'RC record link')
        loader['BODYLEN'] = len(body)
        commands['mrecover.com'] = link('recover', 256)[0]
    else:
        prep, _ = link('prep', 5560)
        check(len(body) <= 5560-924 and len(prep) <= 72, 'linear service layout')
        body = (body.ljust(5560-924, b'\0') + prep).ljust(4708,b'\0')
        setup['PUBLIC'] = symbols['API']
    load, labels = link('load', 49152, **loader)
    image = load[:labels['IRQT']-49152] + irq + body + tail
    installer, labels = link('install', 256, IMGSIZE=len(image), **setup)
    if rc:
        check(labels['PUBEND']-labels['WSTUB'] <= 40, 'RC warm stub size')
    commands['mmsinit.com'] = installer[:labels['IMAGE']-256] + image
    return commands
