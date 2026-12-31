"""Audit two run.py directories and sibling .log files. Success means accounted, not lossless."""
from pathlib import Path
import hashlib
import json
import sys

if not __debug__:
    raise SystemExit("Assertions required")
images = json.loads((Path(__file__).resolve().parents[3] /
    'docs/engineering/evidence/2026-12-30-ccp15-correction/images.json').read_text())


def summarize(rows):
    done = [r for r in rows if 'C' in r]
    result = dict(expiries=len(rows), coalesced=sum(r['busy'] for r in rows),
                  presented=sum('P' in r for r in rows),
                  cleared_without_entry=sum('A' in r and 'I' not in r for r in rows),
                  shutdown=sum(not r['busy'] and 'A' not in r for r in rows),
                  entered=sum('I' in r for r in rows), acknowledged=sum('A' in r for r in rows),
                  completed=len(done), entered_in_dispatch=sum(r['inside'] for r in done),
                  timely=sum('next' in r and r['C'] < r['next'] for r in done),
                  late=sum('next' in r and r['C'] >= r['next'] for r in done),
                  final_unscored=sum('next' not in r for r in done))
    assert len(rows) == sum(result[k] for k in
        ('coalesced', 'cleared_without_entry', 'shutdown', 'completed'))
    result['max_tstates'] = {a+b: max(r[b]-r[a] for r in done)
                             for a,b in ('RP','PI','IC','RC')}
    return result


def audit(path, key):
    console = (path/'console.bin').read_bytes().upper()
    log = Path(str(path)+'.log').read_text()
    assert b'BAD INT' not in console and b'DRIVER OK' in console
    assert b'RECOVERED' in console and log.rstrip().endswith('PROMPT PASS')
    assert log.count('echo %A%') == 40 and 'DRIVER ERROR' not in log
    assert log.splitlines()[2] == 'drivers.img '+images[key]
    assert log.splitlines()[1] == 'RCZ80_std.rom d05ce96c8d36dcf3b599a6c36c2b698c56198a7d54708f2d64e856b4f6bbd5cb'
    out = dict(hashes={name: hashlib.sha256((path/name).read_bytes()).hexdigest()
                       for name in ('ctc.log','console.bin','TIMER.CPX','REPEAT.COM')},
               image=images[key], bad_int=0, prompt=True)
    groups = []
    rows = pending = None
    last = 0
    for line in (path/'ctc.log').read_text().splitlines():
        kind, stamp, *args = line.split()
        t = int(stamp)
        assert last <= t, line
        last = t
        if kind == 'W':
            if args in (['3','199'], ['3','167']):
                assert rows is None
                rows, writes, changes, count = [], [], [], 0
            if rows is None:
                continue
            writes.append(tuple(map(int,args)))
            if args == ['3','3']:
                assert rows and (pending is None or 'I' not in pending)
                if len(groups) < 2:
                    assert writes == [(3,199),(3,2),(2,39),(2,[144,29][len(groups)]),(3,3)]
                    assert changes == [0,1]*41
                else:
                    assert writes == [(3,167),(3,128),(3,3)] and count == 3
                groups.append(rows)
                rows = pending = None
            continue
        assert rows is not None, line
        if kind == 'D':
            changes.append(int(args[0]))
        elif kind == 'R':
            busy, dispatch = map(int,args)
            assert busy == int(pending is not None), line
            if rows:
                rows[-1]['next'] = t
            rows.append(dict(R=t,busy=busy,dispatch=dispatch))
            if not busy:
                pending = rows[-1]
        else:
            assert pending is not None and kind in ('P','I','A','C') and kind not in pending, line
            pending[kind] = t
            if kind == 'I':
                assert 'P' in pending and int(args[3]) == count
                pending['inside'] = int(args[4])
            elif kind == 'A' and 'I' not in pending:
                pending = None
            elif kind == 'C':
                count = (count+1) % 256
                assert 'A' in pending and 'I' in pending and int(args[0]) == count
                pending = None
    assert rows is None and len(groups) == 702
    for label, rows in zip(('div144','div29'),groups):
        assert len(rows) > 2048
        out[label] = dict(full=summarize(rows), first2048=summarize(rows[:2048]),
                          dispatch_expiries=summarize([r for r in rows if r['dispatch']]))
        assert out[label]['full']['entered_in_dispatch'] > 0
    out['ctch'] = summarize([r for burst in groups[2:] for r in burst])
    assert out['ctch']['completed'] == 2100
    return out


control, corrected = map(Path,sys.argv[1:])
results = dict(control=audit(control,'control'), corrected=audit(corrected,'c3'))
for name in ('TIMER.CPX','REPEAT.COM'):
    assert results['control']['hashes'][name] == results['corrected']['hashes'][name]
print(json.dumps(results,indent=2))
