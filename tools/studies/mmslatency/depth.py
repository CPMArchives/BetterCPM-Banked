from pathlib import Path
import sys
assert __debug__
for v in ('cp','rc'):
    def base(tag):
        return Path(f'integrate-{tag}-{v}-single-fit')/v/f'boot-study-{v}63'
    old=base(sys.argv[1]+v)
    assert b'PRES FAILA' in old.with_suffix('.log').read_bytes()
    assert 'LD B,2' in old.with_suffix('.presbody.lst').read_text()
    print(v,'old control: FD80h pair comparison failed')
    for f in ('irq','off'):
        path=base(sys.argv[2]+v+f)
        log=path.with_suffix('.log').read_bytes()
        assert b'PRES OK' in log and b'MMS WIDE PASS' in log
        rows=[list(map(int,x.split()[:2])) for x in path.with_suffix('.trace').read_text().splitlines()]
        for marker,size in ((246,16),(247,48)):
            series=[j-201 for (i,_),(j,t) in zip(rows,rows[1:]) if i==marker and t==22]
            assert series==sorted(set(series)) and 0<max(series)<size
            print(v,f,size,'byte area, observed depths',*series)
