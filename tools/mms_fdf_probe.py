"""Exercise the existing private MMF055 mapper during a real XSUB queue."""
from check_banked_calls import assemble
from fdf_format import select_fdf


def install(root, work, rc, disk, put, directory):
    source = (root/'src/rsx/fdf.mac').read_text()

    def section(first, last):
        start = source.index('\n'+first)+1
        return source[start:source.index('\n'+last, start)+1]

    mapper = (root/'src/banked/fdf.mac').read_text()
    mapper = mapper.replace('        INCLUDE fdf-map.inc', section('FD_BAD:', 'FD_SUPER:'))
    mapper = mapper.replace('        INCLUDE fdf-size.inc', section('FD_GETSIZE:', '        .DEPHASE'))
    code, _ = assemble(work, 'z80asm', 'mapper', 'FDFBASE EQU 576\nLY_TAB EQU 256\n'+mapper, 576)
    assert len(code) <= 448
    fmt = select_fdf(root/'metadata/DISK.FDF', 'MMF055')
    tables = b''.join(bytes(16)+fmt.binding(i) for i in range(4))
    payload = tables + code.ljust(448, b'\xa5')
    assert len(payload) == 768
    page, app, port = (60, 52, 120) if rc else (3, 1, 21)
    # Copy the private mapper only after cold boot, on a disposable disk.
    # Stage it above the switchable window before replacing the low page.
    probe = (root/'tools/studies/mmsfdf/probe.mac').read_text()
    preamble = """
        DI
        LD HL,PAYLOAD
        LD DE,09000H
        LD BC,768
        LDIR
        LD HL,STAGE
        LD DE,0B000H
        LD BC,ENDSTAGE-STAGE
        LDIR
        CALL 0B000H
        JR CONTINUE
STAGE:  LD A,PAGE
        OUT (PORT),A
        LD HL,09000H
        LD DE,0100H
        LD BC,768
        LDIR
        LD A,APP
        OUT (PORT),A
        RET
ENDSTAGE:
CONTINUE:
"""
    probe = probe.replace('        LD A,201', preamble+'        LD A,201')
    probe = probe.replace('        END\n', 'PAYLOAD: DB 0\n        END\n')
    values = f'PAGE EQU {page}\nAPP EQU {app}\nPORT EQU {port}\n'
    client, symbols = assemble(work, 'z80asm', 'probe', values+probe, 256)
    assert symbols['PAYLOAD'] == len(client)+255
    put(b'FDFCHECKCOM', client[:-1]+payload)
    image = bytearray(fmt.image_bytes)
    order = fmt.raw_record_map()
    for track in range(80):
        for logical, physical in enumerate(order):
            pos = (track*32+physical)*128
            image[pos:pos+2] = bytes([track,logical])
    put(b'FDFTEST IMG', image)
    for track in range(80):
        image[(track*32+order[track%32])*128+2] ^= 1
    row = disk.index(b'\0ASK     SUB', directory, directory+16384)
    start = directory+4096*int.from_bytes(disk[row+16:row+18], 'little')
    original = disk[start:start+128]
    assert original.startswith(b'XSUB\r\nASK\r\n') and original.endswith(bytes([26])*10)
    disk[start:start+128] = original.replace(b'XSUB\r\n', b'XSUB\r\nFDFCHECK\r\n', 1)[:128]
    return image


def pressure(root, work, put, symbols, rc):
    """Scale Phase C probes to actual pool sizes. Keep exhaustion last."""
    folder = root/'tools/studies/mmsphasec'
    header = {key: symbols[key] for key in 'CREATE SELECTX GRANTX REVOKE HISTORY'.split()}
    header.update(PORT=120 if rc else 21, APP=52 if rc else 1, META=49 if rc else 15)
    prefix = ''.join(f'{k} EQU {v}\n' for k,v in header.items())+'        ASEG\n        ORG 0C000H\n'
    for name in ('owners','serial','mapping'):
        body = (folder/(name+'.mac')).read_text()
        if name in ('mapping','owners'):
            # Obtain an OS-issued foreground slot before privileged setup.
            body=body.replace('        LD A,META','        LD DE,STAT\n        CALL OK\n        LD A,META',1)
        if name=='mapping':
            start = body.index('        LD HL,(TOTAL)\n',body.index('DJNZ SUMQ'))
            end = body.index('        CALL ADV',start)
            body = body[:start]+f"""        LD HL,(TOTAL)
        LD DE,{57344 if rc else 0}
        OR A
        SBC HL,DE
        JP NZ,FAILQ
        LD HL,(TOTAL+2)
        LD DE,{3 if rc else 2}
        OR A
        SBC HL,DE
        JP NZ,FAILQ
"""+body[end:]
        if name=='owners':
            body=body.replace('DW 1,1,0,0','DW 1,0,0,0').replace('DW 1,2,0,0','DW 1,0,0,0')
            body=body.replace('DW 1,128,1,1,128,2','DW 1,128,0,1,128,0')
            if not rc:
                body=body.replace('1024','512').replace('LD HL,(0A011H)\n        LD DE,2','LD HL,(0A011H)\n        LD DE,1')
        data,_=assemble(work,'z80asm',name,prefix+body+(folder/'common.mac').read_text(),49152)
        assert len(data)<8192
        put(name.upper().ljust(8).encode()+b'COM',bytes.fromhex('f3210f011100c001')+
            len(data).to_bytes(2,'little')+bytes.fromhex('edb0c300c0')+data)
