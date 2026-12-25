from pathlib import Path as P
import subprocess as sp,sys
print('''# ALLOC under extent pressure

Emulator T-states at illustrative 7.372 MHz, in ms. All include markers and guest overhead. The 4,590-call batch allocates single units with no releases. The one-slot 129-byte request fails on base only. Refusal times are for a byte above each method's own maximum and therefore cover different sizes. The guard for the selected backend and public ABI are outside this test.

| Platform | Method | Batch | 129 bytes | Above maximum | MAXALLOC one hole | MAXALLOC 16 holes | Empty MAXALLOC |
|---|---|---:|---:|---:|---:|---:|''')
raw=[]
modes=['base','one','multi','early','roll','quick','stress']
table={}
for v in ('cp','rc'):
 for x in modes:
  d=P('scarce-'+v+'-'+x+'-'+sys.argv[2 if x=='stress' else 1])/v
  out=sp.check_output([sys.executable,str(P('mmsscarce/check.py').resolve()),v,x],text=True,cwd=d)
  trace=(d/('boot-study-'+v+'63.trace')).read_text()
  times={int(l.split()[0]):int(l.split()[1])/7372 for l in trace.splitlines()}
  data=[row.split(' ',3) for row in (d/'cases.txt').read_text().splitlines()]
  if v=='cp': table[x]=data
  else:assert table[x]==data
  if x!='stress':print('|',v,'|',x,'|',' | '.join(f'{times[i]:.3f}' for i in [249,251,253,235,241,211]),'|')
  else:table[v]=times
  raw.append('## '+v+' '+x+'\n\n~~~text\n'+out+trace+'~~~')
print('''
## Predictions verified on each emulator in bytes

| Fixture | Free | base | one | multi | early | roll | quick |
|---|---:|---:|---:|---:|---:|---:|---:|''')
for j,(_,free,_,name) in enumerate(table['base']):
 print('|',name,'|',int(free)*128,'|',' | '.join(str(int(table[x][j][2])*128) for x in modes[:-1]),'|')
print('''
## Additional quick cases

| Fixture | Free bytes | Maximum bytes | cp ms | RC ms |
|---|---:|---:|---:|---:|''')
for i,free,n,name in table['stress']:
 print('|',name,'|',int(free)*128,'|',int(n)*128,'|',' | '.join(f'{table[v][int(i)+1]:.3f}' for v in ['cp','rc']),'|')
print('\n## Traces\n\nEven markers starting at 210 follow case order. The next odd marker reports query T-states in column two. Pairs 248/249, 250/251 and 252/253 measure the batch, 129-byte probe and rejection. Other columns are monitor diagnostics.\n')
print('\n\n'.join(raw))
