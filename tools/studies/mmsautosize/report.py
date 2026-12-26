"""Run all parent assertions. Compare code, geometry and performance across images."""
from pathlib import Path as P
import sys,re,os,io,contextlib,hashlib
assert __debug__
prefix=sys.argv[1]
home=P(os.environ['LOGS'])
source=P('mmsshare/report.py').read_text()
source=source[:source.index('  assert int(label')]+'''  assert int(label[1])==expected_tail[v] and int(label[2])==expected_max
'''+source[source.index("  for f in ('share.bin'"):]
seen={}
for n in (0,127,128,129,1025):
    sys.argv[1]=prefix+str(n)
    os.environ['LOGS']=str(home/str(sys.argv[1]))
    expected_tail={'cp':n or 68,'rc':n or 76}
    count=(8192+(n or 1)+127)//128-7
    expected_max=8388608-(64+count+2)*128
    output=io.StringIO()
    with contextlib.redirect_stdout(output):
        exec(source,dict(expected_tail=expected_tail,expected_max=expected_max))
    assert output.getvalue().endswith('PASS\n')
    for v in ('cp','rc'):
        for arm in ('irq','off'):
            k=v+arm
            root=P(f'integrate-{prefix}{n}{k}-{v}-single-fit')/v
            log=(home/(prefix+str(n))/k).read_text()
            minimum,tail,body=re.search(r'linked minimum (\d+) actual tail (\d+) body hash (\w+)',log).groups()
            length,loader=re.search(r'loader (\d+) loader hash (\w+)',log).groups()
            assert int(tail)==expected_tail[v]
            assert int(minimum)==(68 if v=='cp' else 76)
            assert (root/'noslot.mac').read_text().count('RET NC')==(6 if v=='rc' else 5)
            audit=(root/'audit.mac').read_text()
            assert ('GUARDX:' in audit)==bool(n)
            assert f'LD HL,{(count+7)*128}\nCONT:' in audit
            section=output.getvalue().split(k+'\n')[1].split(k+' acknowledged')[0]
            bulk=[line.split()[:9] for line in section.splitlines() if line.startswith(('FILL ','COPY '))]
            assert len(bulk)==27
            ids=(loader,body,hashlib.sha256((root/'wide.bin').read_bytes()).hexdigest())
            assert seen.setdefault(k,ids)==ids
            before=P('mmsshare/results.txt').read_text().split(k+'\n')[1].split(k+' acknowledged')[0]
            prior=[line.split()[:9] for line in before.splitlines() if line.startswith(('FILL ','COPY '))]
            print(k,'tail',tail,'units',count,'pinned',count*128,'returned',(128 if v=='rc' else 256)*128-count*128,'max',expected_max,'matching bulk rows',sum(a==b for a,b in zip(bulk,prior)))
            if n==0: print('loader bytes',length,'loader/body/wide SHA256',*ids)
            for line in section.splitlines():
                if line.startswith(('log ','trace ','events digest','share.bin','1024-byte snapshot differences','bare MAXALLOC','bare 47','MMS WIDE PASS')): print(line)
            print(next(x for x in output.getvalue().splitlines() if x.startswith(k+' acknowledged')))
print('PASS')
