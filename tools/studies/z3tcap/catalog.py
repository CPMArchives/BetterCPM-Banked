"""Offline survey of the specific Z-System TCAP layouts described in README.md."""
import argparse
import hashlib
import json
from pathlib import Path

BASE = 'CL CM CE SO SE TI TE'
GRAPH = 'GS GE CDO CDE'
STROKES = 'GULC GURC GLLC GLRC GHL GVL GFB GHB GUI GLI GIS GRTI GLTI'


def decode(raw, source, layout, index_name=None):
    if len(raw) != 128:
        raise ValueError(f'{source}: expected one 128-byte record')
    packed = layout == 'indexed'
    length = 13 if packed else 15
    entry = dict(source=source, sha256=hashlib.sha256(raw).hexdigest(),
                 label=index_name, name=raw[:length].decode('ascii').rstrip(),
                 layout=layout, flags=raw[14 if packed else 15:16].hex(),
                 arrows=raw[16:20].hex(), delays=list(raw[20:23]), notes=[])
    fields = entry['fields'] = {}
    pos = 23

    def strings(keys):
        nonlocal pos
        for key in keys.split():
            end = raw.find(b'\0', pos)
            if end < 0:
                raise ValueError(f'{source}: incomplete {key}')
            fields[key] = raw[pos:end].hex()
            pos = end+1

    strings(BASE)
    if layout != 'standard':
        strings('DL IL CD')
        if packed:
            strings('SA AT RC RL')
            if raw[13] < pos or raw[13] >= 128:
                raise ValueError(f'{source}: invalid graphics offset')
            if not raw[14] & 128:
                entry['notes'].append('extended flag absent')
            if pos != raw[13]:
                entry['notes'].append('gap before graphics')
                entry['gap'] = raw[pos:raw[13]].hex()
            pos = raw[13]
        if pos >= 128:
            raise ValueError(f'{source}: missing graphics delay')
        entry['graphics_offset'] = pos
        entry['graphics_delay'] = raw[pos]
        pos += 1
        strings(GRAPH)
        if packed:
            for key in STROKES.split():
                if pos >= 128:
                    raise ValueError(f'{source}: truncated glyph table')
                fields[key] = raw[pos:pos+1].hex()
                pos += 1
        else:
            strings(STROKES)
        if not any(int(fields[k] or '0',16) for k in STROKES.split()):
            entry['notes'].append('empty graphics table')
        elif fields['GHL']=='2d' and fields['GVL']=='7c':
            entry['notes'].append('ASCII straight borders')
    if any(raw[pos:]):
        entry['notes'].append('unparsed tail')
        entry['tail'] = raw[pos:].hex()
    return entry


def database(path):
    data = path.read_bytes()
    if len(data)%128 or data[:16]!=b'(None requested)':
        raise ValueError('unrecognized TCP header')
    version = data[-128:-112]
    layout = {b' 2.8': 'strings', b' 2.7': 'standard'}[version.rstrip()]
    last = data.index(version)
    start = (last//128+1)*128
    if last%16 or start+last//16*128 != len(data)-128:
        raise ValueError('TCP index does not match data length')
    for i in range(1,last//16):
        label = data[i*16:i*16+16].decode('ascii').rstrip()
        off = start+128*i
        yield decode(data[off:off+128], f'{path.name}#{i}', layout, label)


def survey(extended, classic, directory):
    rows = list(database(extended))+list(database(classic))
    for path in sorted(directory.glob('*.Z3T')):
        raw = path.read_bytes()
        # ADAM has a packed table without the flag. Only interpret this
        # observed exception in the pinned collection, and mark it for review.
        if path.stem in ('K10REV','K10DIM'):
            layout = 'strings'
        elif path.stem=='ADAM' or (len(raw)==128 and raw[14]&128):
            layout = 'indexed'
        else:
            layout = 'standard'
        rows.append(decode(raw,path.name,layout))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('extended_tcp','classic_tcp','z3t_directory'):
        parser.add_argument(arg,type=Path)
    args = parser.parse_args()
    print(json.dumps(survey(args.extended_tcp, args.classic_tcp, args.z3t_directory),indent=2))
