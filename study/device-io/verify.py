"""Audit the saved provider transcripts and compare the prior system disks."""
from pathlib import Path
import sys
if not __debug__:raise SystemExit('Assertions required')
base=Path(__file__).resolve().parent
root=Path(sys.argv[1]) if len(sys.argv)>1 else base/'evidence'
reference_dir=Path(sys.argv[2]) if len(sys.argv)>2 else base.parent/'coexistence/evidence'
for platform in ('cpmsim','romwbw'):
    rc=platform=='romwbw'
    for size in ('62','mms'):
        tag=platform+'-'+size
        reference=(reference_dir/(tag+'-core.txt')).read_text().split()[1]
        for mode in (('irq','noirq','sio') if rc else ('port',)):
            name=tag+'-'+mode
            log=(root/(name+'.txt')).read_text()
            assert log.startswith('system '+reference+'\n')
            assert log.endswith('DRIVERS VERIFIED\n') and 'Traceback' not in log
            assert log.count('LOADED')==2
            assert log.count('62 KiB COM passed' if size=='62' else 'PASS 64512 through FCFFh')==2
            if size=='mms':
                assert ('resident 506 slot 512' if rc else 'resident 512 slot 512') in log
                assert log.count('244,992 bytes' if rc else '122,240 bytes')==2
            else:assert 'resident ' not in log
            if rc:
                n=3 if mode=='sio' else 2
                assert f'CTC RESULT {mode} {5*n} requests' in log
                assert log.count("RUN 'ticks'")==n+1 and log.count("' PASS")==n
                assert log.index("RUN 'rsx unload ctch'")<log.index("' FAIL")
            if mode in ('port','sio'):
                assert 'EXACT OUTPUT VERIFIED' in log and 'RSX rejected' in log
                if mode=='sio':
                    assert 'LIST route refused' in log
                    assert "RUN 'ticks'" in log.split("RUN 'dvr b'")[1].split("RUN 'dvr x'")[0]
            print(name,'verified')
