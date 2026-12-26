"""Compare a completed native upgrade with a known-good final slice.

Use disposable emulated HD1K or HD512 media only. The trace is a sequence
of little-endian signed 64-bit device offsets and lengths followed by each
write payload. Supply the byte offset of the slice in the device with --base.
This tests ordered, complete sectors. It cannot model torn or reordered I/O.
"""
import argparse
from pathlib import Path
import struct


def check_trace(kind, old, expected, stream, base):
    directory, entries = (32, 1024) if kind == 'hd1k' else (256, 512)
    if len(old) != len(expected) or old[1408:1410] != b'\x5a\xa5':
        raise ValueError('need matching sizes and an initially bootable slice')
    live = set(range(directory + entries // 16))
    for offset in range(directory * 512, directory * 512 + entries * 32, 32):
        if old[offset] == 0xe5:
            continue
        for block in struct.unpack_from('<8H', old, offset + 16):
            if block:
                first = directory + block * 8
                live.update(range(first, first + 8))

    image = bytearray(old)
    withdrawn = published = count = 0
    while header := stream.read(16):
        if published or len(header) != 16:
            raise ValueError('unexpected write after publication or short header')
        offset, size = struct.unpack('<qq', header)
        pos = offset - base
        if size != 512 or pos % 512 or not 0 <= pos <= len(old) - 512:
            raise ValueError('write outside target or incomplete sector')
        data = stream.read(size)
        if len(data) != size:
            raise ValueError('short write payload')
        count += 1
        if pos == 1024:
            if not withdrawn and data == bytes(512):
                withdrawn = count
            elif withdrawn and data[384:386] == b'\x5a\xa5':
                published = count
            else:
                raise ValueError('invalid boot label transition')
        elif not withdrawn and pos // 512 in live:
            raise ValueError(f'live sector changed before withdrawal at write {count}')
        image[pos:pos + size] = data
    if not published or image != expected:
        raise ValueError('missing final publication or incorrect completed image')
    return withdrawn, published


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=('hd1k', 'hd512'))
    for name in ('old', 'expected', 'trace'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--base', type=int, required=True)
    args = parser.parse_args()
    with args.trace.open('rb') as stream:
        start, end = check_trace(args.kind, args.old.read_bytes(),
                                 args.expected.read_bytes(), stream, args.base)
    print(f'{args.kind} PASS withdrawn at write {start}, published at {end}')
