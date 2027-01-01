"""Verify full profiles, control identity, console results and settlement paths."""
import json
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit('Assertions required')
recorded = Path(sys.argv[1])
warm = Path(__file__).resolve().parents[3]/'docs/engineering/evidence/ccp16-warm'
# Columns are producer F-code, active tag, delete count, result or unsampled,
# remaining A0 queue and whether the private path reached the handoff.
cases = {
    'control':      (16, 1, 1, 256, False, 1),
    'control-last': (19, 1, 1, 256, False, 1),
    'direct':       (0,  0, 0, 256, False, 1),
    'read':         (0,  0, 0, 256, False, 1),
    'tail':         (16, 1, 1,   0, False, 1),
    'last':         (19, 1, 1, 255, False, 0),
    'tagged-last':  (19, 2, 0, 256, False, 1),
    'user':         (16, 1, 1,   0, False, 1),
    'failed':       (16, 1, 0, 255, True,  0),
    'before':       (16, 1, 0, 256, True,  0),
    'after':        (16, 1, 1,   0, False, 0),
}
for machine in ('cpmsim','romwbw'):
    profile = 'base/'+machine+'-63'
    filename = machine+'.jsonl'
    hashes = [r['image'] for r in map(json.loads,(warm/filename).read_text().splitlines())
              if r['profile']==profile]
    assert len(hashes)==1
    expected_cases = dict(cases)
    if machine=='cpmsim':
        for extra in ('user-failed','user-before','user-after','repair-before','repair-after',
                      'repair-repeat'):
            expected_cases[extra] = cases['after' if extra=='repair-repeat' else extra.split('-')[1]]
    seen = set()
    for row in map(json.loads,(recorded/filename).read_text().splitlines()):
        name = row['case']
        assert name in expected_cases and name not in seen, name
        seen.add(name)
        op, active, deletes, result, queue, clean = expected_cases[name]
        read = name=='read'
        repair = name.startswith('repair-')
        user = 7 if repair or name.startswith('user') else 0
        interrupted = name.endswith(('before','after','repeat'))
        end_user = 0 if name in ('user-before','user-after','repair-repeat') else user
        expected = dict(profile=profile,image=hashes[0],case=name,
            reason=ord('F' if read else 'O'),message='READ ERROR' if read else 'FILE WILL NOT FIT',
            file_op=op,active=active,end_active=0 if clean else 128+int(repair),
            deletes=deletes,result=result,queue=queue,user=user,end_user=end_user,
            shell_calls=int(name.startswith('control')),injected=int(read),
            prefixes=3 if name=='repair-repeat' else 1+int(interrupted),changes=0,
            assoc=clean,pds=clean,dma=clean,clean=clean,latch=0 if clean else 4)
        assert row==expected,(profile,name,{k:(v,row.get(k)) for k,v in expected.items()
                                           if row.get(k)!=v})
    assert seen==expected_cases.keys(),(machine,seen)
    print(profile, len(seen), 'expected outcomes')
