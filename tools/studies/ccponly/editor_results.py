"""Check the editor and monitor experiment logs and emit compact evidence."""
import json
from pathlib import Path
import sys

from split_results import digest, media, transcript


def collect(root, lab, sim):
    if not __debug__:
        raise ValueError('Assertions required')
    ref = json.loads(Path('docs/engineering/evidence/split-ccp.json').read_text())
    result = {'tools': {k:digest(lab/k) for k in ref['tools']}}
    assert result['tools'] == ref['tools']
    result['observer'] = digest(sim)
    result['guards'] = (root/'guard.log').read_text().splitlines()
    assert result['guards'] == [f'PASS {addr} detected' for addr in ('2306','236D','2687','2AB2','3ACF')]
    for m in ('cp','cm','cl','rp','rm','rl'):
        row = result[m] = {}
        for k in ('out','opt','life','profile'):
            row[k] = digest(media(root/k,m))
        assert row['life'] == ref[m]['life']
        for suite in ('legacy','v2','mixed','txn','bounds'):
            path = root/suite/(m+'.log')
            commands = transcript(path)
            lines = path.read_text().splitlines()
            assert 'Traceback' not in path.read_text()
            data = row[suite] = dict(result=lines[-1],log=digest(path))
            if suite=='v2':
                assert lines[0]==m+' '+row['out']
                assert sum(line.startswith('nest ') for line in lines)==3
                data['queries']=[s for s in lines if s.startswith(('qtest ','utest ','cvread '))]
            if suite=='legacy':
                assert 'Resident RCP' in path.read_text()
                data['monitor']=[s[:94] for s in lines if s.startswith(('get ','poke ','peek ','save '))]
            if suite=='mixed':
                assert [v for k,v in commands if k=='b2stat']==['+','-']
                assert [v for k,v in commands if k=='seven']==['1111111','2222222']
                assert ['echo %TEST%','BankTwo'] in commands
            if suite=='txn':
                assert ['txn','+'] in commands
            if suite=='bounds':
                assert all([cmd,'!'] in commands for cmd in ('retmax','jpmax','bdmax','biomax'))
                assert ['fits','@'] in commands
            if commands:
                data['commands']=commands
        for test,kind in [('raw','out'),('optkeys','opt')]:
            logs = json.loads((root/test/(m+'.json')).read_text())
            assert logs['disk']==row[kind]
            assert (root/test/(m+'.log')).read_text().splitlines()[-1].startswith('PASS ')
            assert [z['reply'] for z in logs['rows'] if z['command']=='b2stat']==['+','-']
            if test=='raw':
                row['keys']=logs['rows']
            else:
                assert row['keys']==logs['rows']
                row['append_matches']=True
        if m.startswith('c'):
            row['roundtrip']=transcript(root/'round'/(m+'.log'))
            for build in ('out','opt'):
                limit = root/'limit'/(build+'-'+m)
                assert json.loads(limit.with_suffix('.json').read_text())['disk']==row[build]
                row[build+'_limit']=limit.with_suffix('.log').read_text().splitlines()[-1]
                assert row[build+'_limit'].startswith('PASS ')
            clocks = row['cycles']={}
            for kind in ('stock','profile','life','move','opt'):
                logs=json.loads((root/'clock'/(m+'-'+kind+'.json')).read_text())
                if kind=='stock':
                    row['stock']=logs['disk']
                assert logs['disk']==row['out' if kind=='move' else kind]
                samples = {}
                for z in logs['rows']:
                    line=z['command']
                    if kind in ('move','opt'):
                        assert z['keys']==len(line)+1
                        if line.startswith(('peek ','poke ')):
                            assert z['monitors']==1
                    samples[line]=[z[f] for f in ('edit','enter','changes')]
                clocks[kind]=samples
    return result


if __name__=='__main__':
    print(json.dumps(collect(*map(Path,sys.argv[1:])),indent=1))
