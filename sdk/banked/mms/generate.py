"""The MMS 1.0 ABI, in selector order. Emit identical byte offsets for both bindings."""
from pathlib import Path
import sys

ops = [
    ('ALLOC', 10, 'size:4 handle:4'),
    ('FREE', 6, 'handle:4'),
    ('READ', 192, 'handle:4 offset:4 count:2 buffer:2 reserved:50 scratch:128'),
    ('WRITE', 192, 'handle:4 offset:4 count:2 buffer:2 reserved:50 scratch:128'),
    ('FILL', 15, 'handle:4 offset:4 count:4 value:1'),
    ('COPY', 22, 'source:4 destination:4 srcpos:4 dstpos:4 count:4'),
    ('QUERY', 15, 'handle:4 logical:4 rounded:4 reserved:1'),
    ('RESIZE', 10, 'handle:4 size:4'),
    ('RESERVE', 10, 'size:4 handle:4'),
    ('TRANSFER', 11, 'handle:4 recipient:1 newhandle:4'),
    ('INFO', 34, 'version:2 flags:2 objects:2 backend:1 unit:1 managed:4 free:4 metadata:4 pinned:4 reserved:4 payload:4'),
    ('FREEALL', 2, ''),
    ('MAXALLOC', 6, 'maximum:4'),
    ('MAP', 14, 'handle:4 offset:4 count:2 address:2'),
    ('UNMAP', 0, ''),
]
status = 'OK BADOP BADLEN ADDRESS RANGE HANDLE DENIED STATE BUSY SPACE SERIAL FRAGMENT IO FAULT'.split()


def constants():
    yield from [('VERSION',256),('BDOS',190),('GATE',0xfd00),('MIN',0x9000),
                ('OWNERS_LEN',4),('OWNERS_BUFFER',2),('ROW_LEN',12),('TABLE_LEN',1536),
                ('ROW_COUNT',0),('ROW_PAYLOAD',2),('ROW_HOLDS',6),('ROW_RESERVED',8)]
    for n, label in enumerate(status):
        yield label,n
    for selector,(name,length,fields) in enumerate(ops):
        yield name,selector
        yield name+'_LEN',length
        offset=2
        for field in fields.split():
            key,width=field.split(':')
            yield name+'_'+key.upper(),offset
            offset+=int(width)
        assert offset==length or name=='UNMAP'


def short(key):
    # z80asm has eight significant characters. Keep the operation mnemonic.
    explicit = dict(OWNERS_LEN='OWNLEN',OWNERS_BUFFER='OWNBUF',TABLE_LEN='TABLEN',
                    ROW_LEN='ROWLEN',ROW_COUNT='ROWCNT',ROW_PAYLOAD='ROWPAY',
                    ROW_HOLDS='ROWHLD',ROW_RESERVED='ROWRES',MAXALLOC='MAXAL',
                    TRANSFER='XFER',RESERVE='RSV',FREEALL='FRALL',FRAGMENT='FRAG',
                    VERSION='VER',ADDRESS='ADDR')
    if key in explicit:
        return 'MS'+explicit[key]
    if '_' not in key:
        return 'MS'+key
    op,field=key.split('_')
    mnemonic={'ALLOC':'AL','FREE':'FR','READ':'RD','WRITE':'WR','FILL':'FI',
              'COPY':'CP','QUERY':'QU','RESIZE':'RZ','RESERVE':'RS','TRANSFER':'XF',
              'INFO':'IN','FREEALL':'FA','MAXALLOC':'MA','MAP':'MP','UNMAP':'UM'}
    return 'MS'+mnemonic[op]+field[:4]


def write(name, result):
    path=Path(__file__).with_name(name)
    if '--check' in sys.argv:
        if path.read_text()!=result:
            raise SystemExit('Regenerate '+name)
    else:
        path.write_text(result)


if __name__=='__main__':
    names=[short(k) for k,v in constants()]
    assert max(map(len,names))<=8 and len(names)==len(set(names))
    inc=''.join(f'{short(key)} EQU {value}\n' for key,value in constants())
    write('mms.inc', inc)
    write('mmsdef.h',''.join(f'#define MMS_{key} {value}\n' for key,value in constants()))
    root=Path(__file__).parent
    calls=(root/'calls.inc').read_text().replace('DB ','defb ').replace('DW ','defw ')
    stub=(root/'htmms.in').read_text()
    write('htmms.as',stub.replace('; @mms.inc@',inc).replace('; @calls.inc@',calls.rstrip()))
