"""Audit transcripts as a set, including cross-run identity."""
import re,sys
from pathlib import Path
if not __debug__:raise SystemExit('Enable assertions')
root=Path(sys.argv[1])
for platform in ['cpmsim','romwbw']:
    for size in ['mms','62']:
        stem=platform+'-'+size
        hashes=set()
        timers={}
        pending_media=None
        for mode in ['core','recovery','pending','clock']+(['timer','absent'] if platform=='romwbw' else []):
            text=(root/(stem+'-'+mode+'.txt')).read_text()
            assert 'Traceback' not in text
            identity=tuple(re.search('^'+key+' ([a-f0-9]{64})',text,re.M)[1] for key in ['image','media'])
            if mode=='pending' and 'PERMANENT PENDING OWNERSHIP VERIFIED' in text:
                # This disk alone replaces the transient error fixture with a stuck completion.
                pending_media=identity
                assert 'RAW RETRY SKIP AND TYPEAHEAD VERIFIED' in text and 'MEDIA VERIFIED' in text
            else:
                hashes.add(identity)
            if size=='mms':
                assert ('resident '+('512' if platform=='cpmsim' else '506')+' slot 512') in text
                assert text.count('244,992 bytes' if platform=='romwbw' else '122,240 bytes') >= (1 if mode in ('clock','timer','absent') else 2)
            else:
                assert 'resident ' not in text
            assert text.count('PASS 64512 through FCFFh' if size=='mms' else '62 KiB COM passed') >= (3 if mode=='core' else 2)
            if mode in ['core','recovery']:assert 'MEDIA VERIFIED' in text
            if mode=='core':
                for term in ['0000 4C 49 4E 45 2D 4F 4E 45','END OF ASSEMBLY','COPYRIGHT','HELLO']:
                    assert term in text
                assert text.count('RSX rejected')>=7
                assert text.count('|LINE-ONE|')==2 and text.count('LOADED')>=2
                assert 'PROTECTED MEMORY' in text and 'FILE WILL NOT FIT' in text
            if mode in ('timer','absent'):
                timers[mode]=re.search(r'^timer media ([a-f0-9]{64})',text,re.M)[1]
                assert 'CTC VERIFIED '+mode in text
                if mode=='timer':assert 'RSX rejected' in text and "RUN 'stop'" in text
            if mode=='recovery':
                assert 'ORDER OK 200 bytes' in text and 'SKIP serviced' in text
            if mode=='pending':
                assert 'PENDING RESOLVED' in text and 'BOOT COMPLETE' in text
                if platform=='cpmsim':assert 'PORTS VERIFIED' in text
            if mode=='clock':
                assert 'CLOCK VERIFIED' in text
                if stem=='romwbw-mms':assert 'UNSAFE PLACEMENT REFUSED' in text
                samples=re.findall(r'^seconds (\d+) host (\d+) (\d+)',text,re.M)
                assert len(samples)==2 and samples[0][0]!=samples[1][0]
                for v,a,b in samples:
                    assert (int(v)-int(a)+1)%60 <= (int(b)-int(a))%60+2
        if platform=='romwbw':
            proof=(root/(stem+'-comparison.txt')).read_text()
            assert len(set(timers.values()))==2
            for mode,digest in timers.items():assert mode+' '+digest in proof
            assert 'Only START.COM offset 26 differs' in proof
        assert len(hashes)==1
        if pending_media:
            image,media=next(iter(hashes))
            assert pending_media[0]==image and pending_media[1]!=media
            assert 'Wire receipts 214 credits 200' in (root/(stem+'-recovery.txt')).read_text()
        print(stem,'verified',next(iter(hashes))[0])
