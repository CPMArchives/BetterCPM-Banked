"""Verify the recovery campaign, including the profile and output oracles."""
import subprocess
import sys
from pathlib import Path

if not __debug__:
    raise SystemExit('Enable assertions')
here = Path(__file__).resolve().parent
root = Path(sys.argv[1]) if len(sys.argv) > 1 else here / 'recovery'
# Keep the original, commit-pinned transcripts auditable under their original oracle.
legacy = root.resolve() == (here/'recovery').resolve()
core = root / 'coexistence'
providers = root / 'providers'
subprocess.run([sys.executable, '-B', here.parent/'coexistence/verify.py', core], check=True)
subprocess.run([sys.executable, '-B', here/'verify.py', providers, core], check=True)

firmware=(root/'faults/firmware.txt').read_text()
assert 'SIO 03' in firmware and 'BAD INT @054B' in firmware
for size in ('62', 'mms'):
    for machine in ('cpmsim', 'romwbw'):
        stem = machine + '-' + size
        pending = (core/(stem+'-pending.txt')).read_text()
        for expected in ('RAW RETRY SKIP AND TYPEAHEAD VERIFIED', 'PENDING RESOLVED',
                         'PERMANENT PENDING OWNERSHIP VERIFIED', 'MEDIA VERIFIED'):
            assert expected in pending, (stem, expected)
        if not legacy:
            assert 'SEVEN ADMISSIONS VERIFIED' in (core/(stem+'-core.txt')).read_text()
            queue = (root/'faults'/(stem+'-queue.txt')).read_text()
            assert queue.splitlines()[0] == pending.splitlines()[0]
            assert 'BUSY VERIFIED, 16 attempts, no accepted byte' in queue
            assert 'QUEUE FULL SKIP VERIFIED' in queue and queue.endswith('MEDIA VERIFIED\n')
        normal = (core/(stem+'-recovery.txt')).read_text()
        assert 'Wire receipts 214 credits 200' in normal and 'ORDER OK 200 bytes' in normal
    traced = (root/'faults'/(size+'-recovery.txt')).read_text()
    assert traced.splitlines()[0] == normal.splitlines()[0]
    assert 'Wire receipts 214 credits 200' in traced and 'ORDER OK 200 bytes' in traced
    assert traced.endswith('MEDIA VERIFIED\n')
    if not legacy:
        single=(root/'faults'/(size+'-single.txt')).read_text()
        assert single.splitlines()[0]==normal.splitlines()[0]
        assert 'Wire receipts 214 credits 200' in single and 'ORDER OK 200 bytes' in single
        assert single.endswith('MEDIA VERIFIED\n')
    reference = (providers/('romwbw-'+size+'-sio.txt')).read_text().splitlines()[:2]
    for case in ('wrong', 'stall', 'burst'):
        log = (root/'faults'/(size+'-'+case+'.txt')).read_text()
        assert log.splitlines()[:2] == reference, (size,case)
        assert 'FAULT CHECK PASS' in log and 'Traceback' not in log
        assert "RUN 'ver /v'" in log and 'BetterCP/M Banked' in log
        if case == 'wrong':
            if not legacy:
                assert 'UNBOUND IOBYTE UNCHANGED' in log
            assert 'RSX rejected' in log and 'LIST route refused' in log
        elif case == 'stall':
            assert "STALL VERIFIED b'' output b'AaZ'" in log
            assert "STALL VERIFIED b'R' output b'AaZZ'" in log
        else:
            ack=(root/'faults'/(size+'-ack.txt')).read_text()
            assert 'mask=04 before=06 after=02' in ack
            if legacy:
                assert 'SIO 03' in log and "output b'Aa'" in log
            else:
                combined=(root/'faults'/(size+'-burst-ctc.txt')).read_text()
                assert combined.count("RUN 'ticks'")==2
                for result in (log,combined):
                    assert result.splitlines()[:2] == reference
                    assert 'SIO 03' in result and "output b'AaZ'" in result
                    assert 'PREPROMPT RS PRESERVED' in result
                    assert 'POST-BIND REFUSAL AND RETRY VERIFIED' in result
                    assert result.endswith('FAULT CHECK PASS burst\n')
    print('Recovery and wrong media verified',size)
