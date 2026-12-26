"""Validate all ten guest runs and retain their trace markers."""
from pathlib import Path
if not __debug__:
    raise RuntimeError("Enable assertions")
details=[]
print("""# Q7.6 serial trials

Guest T-states exclude 18 closing marker T-states. Last QUERY is at each variant's own maximum. Bank counts include padding.

| Mode | Guest | Fixed B | Bank B | ALLOC | First QUERY | Last QUERY |
|---|---|---:|---:|---:|---:|---:|""")
for mode,banks in [('F',(1877,1837)),('G24',(1854,1814)),('G',(1877,1829))]:
    for v,bank in zip(('cp','rc'),banks):
        for edge in ([False] if mode=='F' else [False,True]):
            p=Path('../trial'+mode)/(('edge' if edge else '')+v)
            tag='boot-study-'+v+'63'
            out=(p/'x').read_text()
            assert out.rstrip().endswith('PASS '+tag)
            log=(p/(tag+'.log')).read_bytes()
            assert b'MMS FAIL' not in log and b'TPA 64512 bytes' in log
            assert log.count(b'PASS 64512 through FCFFh')==(1 if edge else 2)
            assert log.count(b'MMS PASS')==(1 if edge else 6)
            fixed=512 if v=='cp' else 492
            assert f'size {fixed}\n' in out and f'bank {bank} ' in out
            trace=(p/(tag+'.trace')).read_text()
            rows=[l.split() for l in trace.splitlines()]
            def ticks(i):
                times=[int(r[1])-18 for r in rows if int(r[0])==i]
                assert len(times)==(1 if edge else 2) and len(set(times))==1
                return times[0]
            if edge:
                ticks(231)
            else:
                for marker in (b'Drive assignments saved',b'Image offline',b'Z80HDB USB test disk'):
                    assert log.count(marker)>=2
                ticks(221)
                ticks(222)
                print(f'| {mode} | {v} | {fixed+(7 if v=="rc" else 0)} | {bank} | {ticks(211)} | {ticks(213)} | {ticks(215)} |')
            details.append(f'\n## {mode} {v} '+('boundary' if edge else 'normal')+'\n\n~~~\n'+out+trace+'~~~\n')
print('\nTrace columns give marker, elapsed T-states, monitored reads, writes, low and high address. Markers 211, 213 and 215 close the timed calls. Markers 221 and 222 close churn and follow-up checks. Marker 231 closes seeded exhaustion.')
print(''.join(details))
