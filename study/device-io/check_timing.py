"""Require the actual returned keys, explicit command count and printer bytes."""
from pathlib import Path
import ast
import sys

if not __debug__:
    raise SystemExit('Enable assertions')
root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'prefix'
if (root/'build.sha256').exists():
    hashes = {name:digest for digest,name in
              (row.split() for row in (root/'build.sha256').read_text().splitlines())}
    assert len(hashes)==14
    for path in (root/'providers').glob('*.txt'):
        machine, size, mode = path.stem.split('-')
        folder = machine+'-'+('63' if size=='mms' else '62')
        disk = 'sio.img' if mode=='sio' else 'drivers.img'
        lines = path.read_text().splitlines()
        assert lines[0]=='system '+hashes[folder+'/complete.img']
        assert lines[1].split()[1]==hashes[folder+'/providers/'+disk]
    for size in ('62','mms'):
        for name,code in [('wire','53'),('earlyR','52')]:
            old = (root/'before'/f'{size}-{name}-before.log').read_text()
            assert f'TX 4C\nRX {code}\nTX 49' in old
            assert '@X' in old
            if name=='wire':
                assert 'BEFORE ANY REPLY' in old
            else:
                assert 'SECOND PROMPT BEFORE REPLY' in old and "RUN 'count'" in old
for size in ('62','mms'):
    for machine in ('cpmsim','romwbw'):
        stem = machine+'-'+size
        log = (root/'timing'/(stem+'-boundary.txt')).read_text()
        baseline = (root/'coexistence'/(stem+'-pending.txt')).read_text()
        assert log.splitlines()[0] == baseline.splitlines()[0], stem
        assert log.endswith('RAW BOUNDARIES VERIFIED\n'), stem
        expected = [k+b'\x03' for k in (b'R',b'r',b'S',b's')]
        expected += [b'XRrSs12', b'X\x1d?S', b'XABCDEFGH']
        if machine=='romwbw':
            expected[:0] = [b'XS',b'XR']
            for code in ('53','52'):
                assert f"PROMPT ORDER ['TX 4C', 'RX {code}', 'TX 49']" in log
        lines = [s for s in log.splitlines() if s.startswith('RAW b')]
        assert len(lines)==len(expected), stem
        assert log.count("RUN 'four'")==len(expected)-1 and log.count("RUN 'zero'")==1
        assert 'Traceback' not in log
        for k,line in zip(expected,lines):
            marker = 'RAW '+repr(k)+' bytearray('
            assert line.startswith(marker) and line.endswith(')')
            data = ast.literal_eval(line[len(marker):-1])
            full = len(k)==9
            assert b'@'+k+b'\r' in data
            assert (b'LIST skipped' in data)==full
            assert data.count(b'LIST Ctrl-] R retry/S skip')==(1 if full else 4)
        print(stem, len(lines), 'raw cases verified')
    cancel = (root/'timing'/(size+'-cancel.txt')).read_text()
    reference = (root/'providers'/('romwbw-'+size+'-sio.txt')).read_text()
    assert cancel.splitlines()[:2]==reference.splitlines()[:2]
    assert "AFTER THREE RETRIES S b'Aa'" in cancel
    assert "AFTER THREE RETRIES R b'AaZ'" in cancel
    assert cancel.count("RUN 'ver /v'")==2 and cancel.endswith('CANCELLATION VERIFIED\n')
    print(size,'Skip and Retry output verified')
