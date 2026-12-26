from pathlib import Path as P
import sys
assert __debug__
v,variant=sys.argv[1:]
base='boot-study-'+v+'63'
log=P(base+'.log').read_bytes()
assert log.count(b'PASS 64512 through FCFFh')==4
assert log.count(b'MMS PASS')==6 and b'MMS FAIL' not in log
asm=P(base+'.lst').read_text()
assert any(s.startswith('57f0' if v=='cp' else '57dc') and 'LIMIT:' in s for s in asm.splitlines())
assert '21 00 15' in asm
lib=P(base+'.resident.lst').read_text()
assert ('BULKSWEEP:' in lib)==(variant=='bulk')
rows=[list(map(int,s.split()[:2])) for s in P(base+'.trace').read_text().splitlines() if int(s.split()[0])>=230]
assert [i for i,t in rows]==list(range(230,247))*2
times=[t for i,t in rows if i in (232,234,236,240,241,243,245)]
assert times[:7]==times[7:]
print(v,variant,'two cycles verified, build/write, query/read, owner release, first 1024, rest, mixed release, final release T-states',*times[:7])
