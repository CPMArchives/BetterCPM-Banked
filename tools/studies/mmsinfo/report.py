"""Run the shared bank assertions and compare paired T-state traces."""
from pathlib import Path as P
import sys,re,os,io,contextlib,hashlib
assert __debug__
home=P(os.environ['LOGS'])
native,grown=sys.argv[1:]
parent=P('mmsshare/report.py').read_text()
base=P('mmscounts/report.py').read_text()
for prefix,pinned in [(native,7424),(grown,8448)]:
    measured={}
    for arm,n in [('B',30),('C',34)]:
        sys.argv[1]=prefix+arm
        os.environ['LOGS']=str(home/(prefix+arm))
        count=pinned//128
        source=parent.replace("P('mmscounts/report.py').read_text()","checks")
        source=source[:source.index('  assert int(label')]+"""  assert int(label[2])==8388608-8192-pinned-256
  assert lines.count('INFO TEST PASS')==1 and b'INFO TEST FAIL' not in raw
  assert lines.index('RECLAIM OK')<lines.index('INFO TEST PASS')
  print('accounting client',hashlib.sha256((root/'acct.bin').read_bytes()).hexdigest())
"""+source[source.index("  for f in ('share.bin'"):]
        env=dict(checks=base.replace('11,29,2,6',f'11,{n},2,6'),pinned=pinned)
        output=io.StringIO()
        with contextlib.redirect_stdout(output):exec(source,env)
        assert output.getvalue().endswith('PASS\n')
        for k in ('cpirq','cpoff','rcirq','rcoff'):
            v=k[:2]
            root=P(f'integrate-{prefix}{arm}{k}-{v}-single-fit')/v
            build=(home/(prefix+arm)/k).read_text()
            section=output.getvalue().split(k+'\n')[1].split(k+' acknowledged')[0]
            minimum,tail=re.search(r'linked minimum (\d+) actual tail (\d+)',build).groups()
            assert (int(tail)+127)//128+57==count
            end=int(re.search(r'end before prep (0x\w+)',build)[1],16)
            margin=(0x15b8 if v=='cp' else 0x1600)-end
            times=[env['measure'][k,phase] for phase in env['phases']]
            info=[next(t for op,t in row if op==10) for row in times]
            other=[[(op,t) for op,t in row if op!=10] for row in times]
            bulk=[line.split()[:9] for line in section.splitlines() if line.startswith(('FILL ','COPY '))]
            assert len(bulk)==27
            print(arm,n,k,'pinned',pinned,'end',hex(end),'margin',margin,'INFO T',info,'8 snapshots + 4 refusals PASS')
            for line in section.splitlines():
                if line.startswith(('log ','trace ','events digest','accounting client','1024-byte snapshot differences','MMS WIDE PASS','size ')): print(line)
            print(next(x for x in output.getvalue().splitlines() if x.startswith(k+' acknowledged')))
            if arm=='B': measured[k]=(end,info,other,bulk)
            else:
                old,t0,rest,control=measured[k]
                assert rest==other and control==bulk
                print('C minus B bytes',end-old,'T',[i-j for i,j in zip(info,t0)],'other 46 calls x 4 and 27 bulk rows through ack count match')
print('PASS')
