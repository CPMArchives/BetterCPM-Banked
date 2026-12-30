"""Verify extension results against the same pinned boot images as the first campaign."""
import sys
from pathlib import Path
from hashlib import sha256

if not __debug__: raise SystemExit('Enable assertions')
here=Path(__file__).resolve().parent
live=len(sys.argv)>1
root=Path(sys.argv[1]) if live else here/'evidence'
hashes={path:digest for digest,path in (s.split() for s in (here.parent/'results/images.sha256').read_text().splitlines())}
import csv
from collections import Counter

old=Counter()
with (here/'first/overlap.csv').open() as f:
    for row in csv.DictReader(f):
        old[row['profile']]+=int(row['length'])
assert old=={'cpmsim-62':423,'cpmsim-63':425,'romwbw-62':423,'romwbw-63':419}
for label in old:
    assert 'ValueError: ecp-reply overlaps menu' in (here/'first'/('full-'+label+'.log.txt')).read_text()
    if label.endswith('63'):
        assert 'AssertionError: CHECKFILE:' in (here/'first'/('tc-full-'+label+'.log.txt')).read_text()
for row in (here/'layout.txt').read_text().splitlines():
    mode,profile,*rest=row.split()
    if mode!='direct':assert hashes[f'{mode}-out/{profile}/complete.img']==rest[-1]
count=0
for mode,size in [('base',62),('base',63),('tc',63)]:
    for machine in ('cpmsim','romwbw'):
        profile=f'{machine}-{size}'
        k='mms' if size==63 else '62'
        base=f'{mode}-out/{profile}/'
        sha=hashes[base+'complete.img']
        if live: assert sha256((root/base/'complete.img').read_bytes()).hexdigest()==sha
        cases=['clock','delayed','recur','cpx']
        if machine=='romwbw':
            cases+=['timer','absent','noirq','wrong','stall','burst','burstct','traced']
        for c in cases:
            tag=str(size) if c=='cpx' else k
            p=root/mode/'extra'/f'{machine}-{tag}-{c}.txt'
            s=p.read_text()
            assert 'Traceback' not in s and 'AssertionError' not in s,p
            if c=='cpx':
                assert s.rstrip().endswith(f'PASS complete.img {size} '+('RomWBW' if machine=='romwbw' else machine)),p
                for key in ('PROTECTED MEMORY','READ ERROR','FILE WILL NOT FIT','Application bytes OK',"alfa '1@"):
                    assert key in s,(p,key)
            elif c in ('noirq','wrong','stall','burst','burstct'):
                provider='drivers' if c=='noirq' else 'sio'
                assert s.startswith('system '+sha+'\nimage '+hashes[base+'providers/'+provider+'.img']+' '),p
                if c=='noirq':
                    assert 'CTC RESULT noirq' in s and s.endswith('DRIVERS VERIFIED\n'),p
                else:
                    assert s.endswith('FAULT CHECK PASS '+c.removesuffix('ct')+'\n'),p
                    assert "RUN 'ver /v'" in s and 'BetterCP/M Banked' in s
                    if c=='wrong':assert 'UNBOUND IOBYTE UNCHANGED' in s
                    if c=='stall':assert s.count('STALL VERIFIED')==2
                    if c.startswith('burst'):
                        if not live:
                            ack=here/'ack'/mode/f'romwbw-{k}-burst-ea2{c}.txt'
                            assert 'mask=04 before=06 after=02' in ack.read_text()
                        assert s.count("RUN 'ticks'")==(2 if c=='burstct' else 0)
                        for key in ('PREPROMPT RS PRESERVED','SIO 03',"output b'AaZ'",'POST-BIND REFUSAL AND RETRY VERIFIED'):
                            assert key in s,(p,key)
            else:
                assert s.startswith('image '+sha+' common '),p
                if c=='delayed':
                    assert 'DELAYED PREFIX False' in s and 'DELAYED PREFIX True' in s
                    assert s.endswith('DELAYED PREFIX VERIFIED\n')
                if c=='recur':assert s.count('RESOLVER HIT')==2 and s.endswith('ECP ONE REPLACEMENT VERIFIED\n')
                if c=='clock':assert s.endswith('CLOCK VERIFIED\n')
                if c in ('timer','absent'):assert s.endswith('CTC VERIFIED '+c+'\n')
                if c=='traced':
                    assert 'Wire receipts 214 credits 200' in s and 'ORDER OK 200 bytes' in s and s.endswith('MEDIA VERIFIED\n')
            count+=1
        print(mode,profile,len(cases),'verified')
assert count==48
print(count,'supplemental boots verified')
