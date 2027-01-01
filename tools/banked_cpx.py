"""Bind the shared Standard CPX loader and API to the Banked command profile."""
from binascii import crc_hqx
from pathlib import Path
import struct
import os

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'src'
ID = b'BCPB-CPX-ABI-1.0'
OFFSET = 0x9e00


def stage(tree):
    if os.getenv('BCPM_CCP15') != '1' or os.getenv('BCPM_DIRECT') != '1':
        raise ValueError('Banked input buffer requires the matched released CCP composition')
    from build_banked_floppies import change
    bank = tree/'src/banked'
    # Public input survives association file calls and return cleanup.
    # The split CCP reserves an independent 257-byte Bank 0 buffer.
    change(bank/'application-input.inc', 'LINEBUF EQU 05000H-257', 'LINEBUF EQU 0245CH')
    change(bank/'session.inc', '        JP 02490H', '        JP 02560H')
    # SHLL returns queued lines through the same relocated continuation.
    change(tree/'tools/banked_shells.py', "PENDING=c['MP07']", 'PENDING=0x255d')
    gate = 0x40eb if (tree/'src/banked/linear-directory.mac').exists() else 0x4200
    change(bank/'prompt-cpx.inc', 'DW 0,P_COMMAND,0,0', f'DW {gate},P_COMMAND,0,0')
    change(tree/'src/ccp/ccp.mac', '        CALL    CCP_MINVOKE', '        CALL    016F5H')
    # MMS installs at 13E8h and replaces the warm stub at 12D8h.
    # Keep both hooks intact, including when activated after boot.
    builder = tree/'tools/build_banked.py'
    if "self.place('qdispatch'" in builder.read_text():
        change(builder, "route + jump(adapter['PUBTAIL']+5)",
               "route + bytes.fromhex('fe b0 ca f4 4b') + jump(adapter['PUBTAIL']+5)")
    else:
        change(bank/'public-bdos.mac', '        CP 41\n        JP C,FSBDOS',
               '        JP 05E8H\n        NOP\n        NOP')
        change(builder, "            links.update(select(public, 'PUBLICBIOS'))",
               """            route = bytes.fromhex('fe 29 da') + struct.pack('<H', ub['FSBDOS'])
            route += bytes.fromhex('fe b0 ca f4 4b') + jump(adapter['PUBTAIL']+5)
            self.place('qdispatch', 0x5e8, 0x600, route)
            links.update(select(public, 'PUBLICBIOS'))""")
    change(tree/'tools/build_banked.py', '        ccp, checksum = self.ccp()',
           '        ccp, checksum = self.ccp()\n        import banked_cpx\n'
           '        banked_cpx.link(self, g, reader, ccp)')


def link(builder, g, reader, ccp):
    from build_banked import section, select, position
    linear = (ROOT/'linear-profile').exists()
    base, top = (0x9000, 0xf000) if linear else (0x8000, 0xc000)
    symbols = dict(CPTCOUNT=0x4fdf, CPTABLE=0x4fe0, VALID=0x4fde)
    config = (SRC/'bios/config.mac').read_text()
    # The bank adapter already saved DE and has HL pointing at WINDOW.
    profile = section(config[config.index('BF_CPXCTL:'):], '        LD      A,(HL)', 'BCX_DONE:')
    profile = profile.replace('JP      BCX_DONE', 'JR      BCX_DONE')
    builder.component('cpx-control', 0x4f00, symbols['VALID'], includes={'profile.inc': profile},
                      **select(g, 'GET PUT WINDOW'), **symbols)
    builder.component('cpx-request', 0x4bf4, 0x4c00)
    builder.place('cpx-profile', symbols['VALID'], 0x5000, b'\0\1RCP     '+bytes(24))
    gate = 0x40eb if (SRC/'banked/linear-directory.mac').exists() else 0x4200
    gate_symbols = builder.component('cpx-gate', gate, gate+69, GATEBASE=gate, BASE=base, SECTOR=position(OFFSET//128),
                      **select(reader, 'READ CRC16'), **symbols)
    builder.component('cpx-monitor', 0x16f5, 0x1700, STOP=gate_symbols['STOP'])
    carrier = carrier_source()
    commands = (SRC/'ccp/ccp.mac').read_text()
    lifecycle = section(commands, 'CPX_INITIALIZE:', '  ; Patch 2026-09-07: count nonblank')
    code, _ = builder.assemble('cpx-overlay', base, includes={
        'carrier.inc': carrier, 'lifecycle.inc': lifecycle,
        'binding.inc': "LY_CID: DB '"+ID.decode()+"'"},
        BASE=base, TOP=top, **select(ccp, 'CCP_DATA CCP_COUNT'), **symbols)
    block = code.ljust(2046, b'\0')
    builder.store('cpx-overlay', OFFSET, block+struct.pack('>H', crc_hqx(block,65535)),2048)


def carrier_source():
    from build_banked import section
    stage2 = (SRC/'system/command-stage2.mac').read_text()
    carrier = (section(stage2, 'CRLOAD:', '; One actual 128-byte') +
               section(stage2, 'CR9META:', '  ; Restart a module stream') +
               section(stage2, 'CRCCPMAG:', 'CRSECTS:') +
               section(stage2, 'CRMAGPTR:', 'CRFILE:') + 'CRFILE: DB 1\n')
    return carrier


def client(source, linear, *, preflight=None):
    from build_banked import section
    overlay = (SRC/'banked/cpx-overlay.mac').read_text()
    extra = ('BASE EQU '+str(0x9000 if linear else 0x8000)+'\nTOP EQU '+
             str(0xf000 if linear else 0xc000)+'\n'+
             section(overlay, 'STAGE EQU', 'REBUILD:') +
             (preflight or SRC/'banked/cpx-check.inc').read_text() +
             section(overlay, 'USER:', 'CCP_CPXNEW:') +
             section(overlay, 'CRNEXT128:', '        INCLUDE crc.inc') +
             (SRC/'banked/crc.inc').read_text() + '\n' + carrier_source() +
             "LY_CID: DB '"+ID.decode()+"'\n")
    # Unsupported BDOS functions return zero on pre-CPX Banked systems.
    # Require the specified FF response to a bad version before mutation.
    source = source.replace('        CALL    UT_NORMALIZE', '''        LD DE,UNSUPPORTED
        LD C,176
        CALL BDOS
        INC A
        JP NZ,LISTBAD
        CALL    UT_NORMALIZE''')
    source = source.replace('CHANGE:                                 ; perform CPX profile change',
                            'CHANGE: CALL CHECKLOAD')
    return source.replace('        .DEPHASE', 'UNSUPPORTED: DS 12,0\n'+extra+'        .DEPHASE')


def media(tree, files, linear):
    """Build from the A-P adapted sources, never from a Standard private image."""
    from checked_carriers import command_carrier
    import shutil
    import subprocess
    import sys
    path = tree/'src/cpx/rcp.mac'
    source = path.read_text()
    # Bind CLS to Banked MONCALL. Delegate VER options to VER.COM,
    # which owns the Banked banner and the live TPA report.
    source = source.replace('JP      LY_BIOS+66', 'JP      0642H')
    source = source[:source.index('        LD      DE,UV_RVER')] + '''        LD      A,B
        OR      A
        RET     NZ
        LD      DE,BC_VERSION
        CALL    BC_PRINT
        SCF
        RET

''' + source[source.index('BC_TRYCOPY:'):]
    source = source[:source.index('BC_VER:')] + source[source.index('BC_VERBAD:'):source.index('BC_VERCHECK:')] + source[source.index('BC_PRINT:'):]
    from banked_version import PRODUCT
    source = source.replace('; @release-heading@', f"DB '{PRODUCT}',13,10,'$'")
    erase = tree/'src/cpx/era-resident.inc'
    old_erase = erase.read_text()
    confirm = (SRC/'banked/cpx-erase.inc').read_text()
    adapted = old_erase[:old_erase.index('        CALL RE_DVALID')] + confirm + old_erase[old_erase.index('RE_BEGIN:'):]
    source = source.replace("13,10,'ALL (Y/N)? $'", "' - Erase? Y/N $'")
    utility = tree/'src/utilities/cpx.mac'
    client_source = utility.read_text()
    original = path.read_text()
    try:
        erase.write_text(adapted)
        path.write_text(source)
        preflight = tree/'src/banked/cpx-check.inc' if 'SWAPREQ:' in client_source else None
        utility.write_text(client(client_source, linear, preflight=preflight))
        for name in ('rcp_cpx', 'cpx_utility'):
            subprocess.run([sys.executable, '-B', 'tools/build_'+name+'.py',
                            '--assembler', shutil.which('z80asm')], cwd=tree, check=True)
    finally:
        erase.write_text(old_erase)
        path.write_text(original)
        utility.write_text(client_source)
    raw = (tree/'build/cpx/RCP.CPX').read_bytes()
    (files/'rcp.cpx').write_bytes(command_carrier(raw,'RCP','cpx',{'compatibility_id':ID.hex()}))
    shutil.copyfile(tree/'build/utilities/CPX.COM', files/'cpx.com')
