"""Run with the same three paths as catalog.py against the archived inputs."""
import sys
from pathlib import Path
from collections import Counter
from hashlib import sha256
from catalog import decode, survey

if not __debug__ or len(sys.argv)!=4:
    raise SystemExit('verify.py Z3TCAPX.TCP Z3TCAP.TCP Z3TCAP_directory')
extended, classic, directory = map(Path,sys.argv[1:])
assert sha256(extended.read_bytes()).hexdigest()=='5c3fbf3c610895dce291b1c327996d846142787f33c0b2277452f89e967725fc'
assert sha256(classic.read_bytes()).hexdigest()=='78a31bc77265daf415e84d1dd9175f061a5c10223bcf3a76d8b716d8e77fdd35'
rows = survey(extended,classic,directory)
assert len(rows)==168 and len({r['sha256'] for r in rows})==96
assert Counter(r['layout'] for r in rows)==dict(strings=9,indexed=10,standard=149)
assert not any('unparsed tail' in r['notes'] for r in rows)
records = {r['source']:r for r in rows}
assert len(records)==168
assert records['CYBER87M.Z3T']['gap']=='00'
assert records['CYBER87D.Z3T']['fields']['GHB']=='00'
assert 'extended flag absent' in records['ADAM.Z3T']['notes']
assert 'empty graphics table' in records['NULLTCAP.Z3T']['notes']
assert 'ASCII straight borders' in rows[4]['notes']
dec = records['NZDEC23D.Z3T']['fields']
codes = ''.join(dec[key] for key in 'GHL GVL GULC GURC GLLC GLRC GUI GLTI'.split())
assert bytes.fromhex(codes)==b'qxlkmjwt'
assert (dec['GS'],dec['GE'])==('1b2830','1b2842')
assert rows[0]['fields']['GS']!=dec['GS']
for offset in (12,127):
    broken = bytearray((directory/'NZDEC23D.Z3T').read_bytes())
    broken[13] = offset
    try:
        decode(bytes(broken),'invalid','indexed')
    except ValueError:
        continue
    raise AssertionError('accepted invalid table offset')
print('PASS 168 records, 96 unique payloads, 19 extended layouts, eight DEC strokes')
