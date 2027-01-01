"""Validate fault coverage, including negative controls. No simulator required."""
import json, sys, subprocess
from pathlib import Path

if not __debug__:
    raise SystemExit('Assertions required')
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
def rows(name):
    return list(map(json.loads,(root/(name+'.jsonl')).read_text().splitlines()))
assert json.loads((root/'exhaustive.json').read_text())==[
    '5803 65536 67','5827 65536 3','583f 65536 32','584d 65536 32']
assert json.loads(subprocess.check_output([sys.executable,'-B',str(Path(__file__).with_name('model.py'))]))==json.loads((root/'model.json').read_text())
expected=set()
def pair(p,v,m,a=6,u=7):
    for t in (False,True):
        expected.add((p,v,m,a,u,t))
for p,v in [('4c67','0'),('4c67','4c0f'),('633c','4c03')]:
    for mode in (1,3,4): pair(p,v,mode)
    for n in range(32):
        if n!=7:pair(p,v,2,n)
    for bit in range(8):pair(p,v,5,1<<bit)
for n in range(32):
    if n!=7:pair('633c','4c0f',1,0,n)
for v in ('4c03','4c0f'):
    for tag in (135,231,7,16,19,71,0,192):pair('633c',v,6,tag)
    for i in (1,2,3):pair('5832',v,7,i)
for p in ('4c78','4c7b','4c90'):
    for v in ('0','4c0f'):pair(p,v,2)
assert len(expected)==370
stops=0
for r in rows('marker'):
    key=tuple(r[k] for k in ('point','vector','variant','alt','owner','tail'))
    expected.remove(key)
    p,v,m,a,u,t=key
    e=[s.split() for s in r['events']]
    pcs=[x[0] for x in e]
    i,=[i for i,x in enumerate(e) if x[-1]=='1']
    assert pcs[i]==p and r['queue']==(t or (m==7 and a==1)) and e[0][4:6]==['0','255']
    op=16 if t else 19
    assert int(e[0][1])==op and int(e[0][3])==u
    end,user,tag,hit=r['end'].split()
    assert hit=='1' and end==pcs[-1] and e[-1][3:5]==[user,tag]
    if m in (1,4):
        # Both copies changed together is intentionally a failing control.
        assert int(user)==(u if m==1 else 6)
        assert end==('1fff' if v=='0' else '4c1b')
        assert int(tag)==(op if v=='0' else 192+int(user))
        assert int(tag)^int(e[-1][5])==255
        continue
    stops+=1
    assert end=='4c1b' and pcs[-2]=='580b' and e[-2][2]!=e[-2][4],key
    assert int(tag)^int(e[-1][5])!=255
    assert '4c34' not in pcs[i+1:] and '1977' not in pcs[i+1:]
    assert not any(x[0]=='6000' and x[1] in ('16','19') for x in e[i+1:])
    assert '5836' not in pcs[i+1:]
    if m==7:
        assert int(user)==(0 if a==2 else 7)
        assert pcs.count('5832')==a
    elif p in ('4c78','4c7b','4c90'):
        # 4C78h already has the validated user in E.
        assert int(user)==(0 if p=='4c78' and v!='0' else 7)
    else:
        assert user=='0' and '633c' not in pcs[i+1:] and '6000' not in pcs[i+1:]
assert stops==296 and not expected
print('370 marker boots verified, including 296 mismatch stops and 6 coordinated faults')
print('Four installed entry points each checked against 65,536 pairs')

sweep=rows('sweep')
assert len(sweep)==616
paths={r['tail']:r['events'] for r in sweep if r['variant']==8}
expected=set()
for tail,path in paths.items():
    assert len(path)==(150 if tail else 147)
    expected.add((tail,8,'0','0',0))
    for i,event in enumerate(path,1):
        assert int(event.split()[1])==i
        for vector in ('4c03','4c0f'):
            expected.add((tail,9,'0',vector,i))
    for pc in '1966 1969 196b 196e 196f 1972 1973 1974 1977 1978'.split():
        expected.add((tail,10,pc,'4c03',0))
writes=0
for r in sweep:
    key=tuple(r[k] for k in ('tail','variant','point','vector','alt'))
    expected.remove(key)
    tail,mode,p,v,i=key
    assert r['queue']==tail
    if mode==8:
        op=16 if tail else 19
        assert r['end']==f'1fff 7 {op} {255^op} 0 0'
        continue
    assert r['end']==f'4c1b 7 199 56 1 {int(mode==10)}',key
    events=r['events']
    pcs=[e.split()[0] for e in events]
    assert '6000' not in pcs[1:] and pcs.count('4c1d')==1+(mode==10)
    if mode==9:
        assert events[0]==paths[tail][i-1]
        writes+=pcs.count('1977')
    else:
        assert pcs[0]=='633c'
    assert pcs.count('1977')==int(events[0].split()[2]=='0')
assert not expected
print(f'616 sweep boots verified. Stable claim interval: {writes} repairs, {594-writes} skips.')

# Directed entry after changing 87h to a plausible low tag.
targets=(0x32d,0x4866,0x4875,0x20ca,0x4c34,0x4c4a,0x4c90,0x192b)
expected={(f'{pc:04x}',value,t) for pc in targets for value in (0,16,19) for t in (False,True)}
for r in rows('hooks'):
    expected.remove((r['vector'],r['alt'],r['tail']))
    assert r['point']=='4c67' and r['variant']==6 and r['queue']==r['tail']
    assert r['end']==f"4c1b 0 {r['alt']} 1"
    events=[e.split() for e in r['events']]
    i,=[i for i,e in enumerate(events) if e[-1]=='1']
    assert events[-2][0]=='580b' and events[-2][2]!=events[-2][4]
    assert not {e[0] for e in events[i+1:]} & {'6000','633c','1977','5832','5836','1e03','1fff'}
assert not expected
print('48 directed mismatch entries stopped across eight consumers')
