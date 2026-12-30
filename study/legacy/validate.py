"""Validate the actual guest disk and application output against its control."""
from pathlib import Path
import ast,hashlib,json,re,subprocess,sys
if not __debug__:raise SystemExit('Assertions required')
P=Path(__file__).resolve().parent
apps={'dripip':'dri-pip/PIP-1.5-reference.COM','dridump':'dri-dump/DUMP.COM',
      'dried':'dri-ed/ED-CPM22-reference.COM','driddt':'dri-ddt/DDT.COM','driasm':'dri-ddt/ASM.COM'}
def sha(data):return hashlib.sha256(data).hexdigest()
def suite(s,tag):
    a=s.split('SUITE '+tag+'\n')[1].splitlines()
    out=[ast.literal_eval(a[i]) for i in (1,3,5,7)]
    out += [ast.literal_eval(a[8].split(' ',1)[1]),ast.literal_eval(a[9].split(' ',2)[2])]
    assert 'LINE-ONE' in out[0] and 'LINE-TWO' in out[0]
    for o,key in zip(out[2:],('0070 1A','END OF ASSEMBLY','COPYRIGHT','HELLO')):
        assert key in o
    return out
for platform in sys.argv[2:] or ['cpmsim','romwbw']:
 for profile in ('62','mms'):
    key=f'{platform}-{profile}'
    k=63 if profile=='mms' else 62
    ref=P.parent/'drivers'/f'{platform}-{k}-build'
    trial=P/'runs/protected'/f'{platform}-{k}'
    originals={}
    for kind in ('stock','trial'):
        case=key+'-'+kind
        log=case+'-'+sys.argv[1]
        w=P/'runs'/log
        s=(P/(log+'.log')).read_text()
        assert s.endswith('COMPLETE\n') and '/Users/' not in s and 'FAIL' not in s,case
        stock=kind=='stock'
        image=ref/'disk.img' if stock else trial/'complete.img'
        assert s.startswith('image '+sha(image.read_bytes()))
        assert s.count('62 KiB COM passed' if k==62 else 'PASS 64512 through FCFFh')==2
        if k==63:
            n,free=(512,'122,240') if platform=='cpmsim' else (506,'244,992')
            assert f'resident {n} slot 512' in s and s.count('('+free+' bytes)')==2
        assert "RUN 'write'\n' done" in s
        if platform=='romwbw':
            (w/'returned.img').write_bytes((w/'session.ide').read_bytes()[1024:])
            disk='returned.img'
        else: disk='disks/drivea.dsk'
        def extract(name):
            dest=w/('read-'+name)
            if dest.exists():dest.unlink()
            subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',disk,'0:'+name,dest.name],cwd=w,check=True)
            return dest.read_bytes()
        for name,path in apps.items():
            assert extract(name+'.com')==(P.parents[1]/'third_party'/path).read_bytes()
        note=b'LINE-ONE\r\nLINE-TWO\r\n'.ljust(128,b'\x1a')
        assert extract('batch.txt')==note
        for tag in (['stock'] if stock else ['free','bound']):
            out=suite(s,tag)
            if stock:reference=out
            assert reference==out,(case,tag,[(a,b) for a,b in zip(reference,out) if a!=b])
            assert extract(tag+'.txt')==note
            doc=extract(tag+'.doc')
            assert doc.split(b'\x1a')[0]==b'HELLO\r\n'
            if stock:originals['doc']=doc
            assert doc==originals['doc']
        for name in ('tiny.hex','tiny.prn','submit.com'):
            data=extract(name)
            if stock:originals[name]=data
            assert data==originals[name]
        if not stock:
            assert all(x in s for x in ["'R/A?R/A?R/A?LINE-ONE","'C/A?ZA0", "'#XRE/A?Y", "'R/A?INTERCEPTED", "'C/A?INTERCEPTED", "'Q PASS", "'RSX rejected", "'RSX updated"])
            assert "RUN 'dripip lst:=note.txt'\n'LINE-ONE" in s.split("RUN 'delay'")[1]
            assert s.count('INTERCEPTED')==2
        # Separate cold boot. SUBMIT + XSUB feed the unmodified ED and PIP.
        w=P/'runs'/(case+'-x-batch')
        stream=(P/(case+'-x.log')).read_text()
        assert stream.endswith('COMPLETE\n') and stream.startswith('image '+sha(image.read_bytes()))
        assert 'R/A?' not in stream and 'C/A?' not in stream
        if platform=='romwbw':
            (w/'returned.img').write_bytes((w/'session.ide').read_bytes()[1024:])
        for name,path in apps.items():
            assert extract(name+'.com')==(P.parents[1]/'third_party'/path).read_bytes()
        assert extract('submit.com')==originals['submit.com']
        for name in ('xb.txt','xbcopy.txt','xsub.com'):
            data=extract(name)
            if stock:originals[name]=data
            assert data==originals[name]
        assert originals['xb.txt']==originals['xbcopy.txt']==originals['doc']
        batch=stream.split("RUN 'submit stream'\n")[1].splitlines()[0]
        if stock:expected=batch
        assert batch==expected
        s+='\nBATCH BOOT\n'+stream
        if not stock:
            nxt=(P/(key+'-next.log')).read_text()
            assert nxt.startswith('image '+sha(image.read_bytes())) and nxt.endswith('COMPLETE\n')
            assert "hook 'C/A?INTERCEPTED" in nxt and "letter.txt 'C/A?QZA0" in nxt
            assert 'FAIL' not in nxt
            s+='\nNEXT CALLER BOOT\n'+nxt
        if not stock and k==63:
            ahead=(P/(platform+'-ahead.log')).read_text()
            assert ahead.startswith('image '+sha(image.read_bytes()))
            assert 'KEY KEPT' in ahead and 'EARLY ABORT' in ahead
            assert ahead.endswith('COUNTEREXAMPLE CONFIRMED\n')
            (P/(platform+'-ahead.txt')).write_text(ahead)
            print(platform,'KNOWN FAILURE: queued application input aborts opt-in recovery')
        s+='Verified file digests (SHA-256)\n'+''.join(name+' '+sha(data)+'\n' for name,data in originals.items())
        (P/(case+'.txt')).write_text(s)
        print(case,'matched application and file checks')
