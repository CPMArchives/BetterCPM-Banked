"""Check the history and display experiment logs and emit compact evidence."""
import json
from pathlib import Path
import sys

from split_results import digest, media, transcript


def collect(root, lab, sim):
    if not __debug__:
        raise ValueError('Assertions required')
    ref = json.loads(Path('docs/engineering/evidence/editor-monitor.json').read_text())
    result = {'tools': {k:digest(lab/k) for k in ref['tools']}}
    assert result['tools'] == ref['tools']
    result['observer'] = digest(sim)
    result['guards'] = (root/'guard.log').read_text().splitlines()
    assert result['guards'] == [f'PASS {addr} detected' for addr in ('23A8','243E','248C','2565','3C80','2687','2AB2','3ACF')]
    for m in ('cp','cm','cl','rp','rm','rl'):
        row = result[m] = {}
        row['out'] = digest(media(root/'out',m))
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
        def read(name):
            path = root/name
            transcript(path.with_suffix('.log'))
            logs = json.loads(path.with_suffix('.json').read_text())
            assert logs['disk']==row['out']
            rows = logs['rows']
            assert [z['reply'] for z in rows if z['command']=='b2stat']==['+','-']
            return rows
        row['keys'] = read('raw/'+m)
        if m in ('cp','rp'):
            probe=json.loads((root/'lf'/(m+'-byte.json')).read_text())
            assert probe['source']==row['out'] and probe['sent']==10
            row['bdos6']=probe['received']
        if m=='rp':
            control=json.loads((root/'lf/rp.json').read_text())
            assert control['disk']==ref[m]['opt']
            row['old_lf']=control['rows'][1:5]
        assert [z['reply'] for z in row['keys'][-7:-1]] == [
            'priorONE','priorTWO','priorONE','priorONE','live','Works']
        if m.startswith('c'):
            row['limit'] = read('limit/'+m)
            row['cold'] = {}
            for choice,size in enumerate((0,128,192)):
                samples = read('cold2'+m+str(choice))
                assert samples[-2]['reply']=='Retained'
                row['cold'][size]=samples[-4:]
            opt = row['narrow'] = dict(disk=digest(media(root/'opt',m)))
            for suite in ('round','nstate','narrow'):
                path=root/suite/(m+'.log')
                transcript(path)
                opt[suite]=digest(path)
            assert (root/'nstate'/(m+'.log')).read_text().splitlines()[0] == m+' '+opt['disk']
            timed=json.loads((root/'narrow'/(m+'.json')).read_text())
            assert timed['disk']==opt['disk']
            assert [(z['command'], z['reply']) for z in timed['rows']] == [
                (z['command'], z['reply']) for z in row['keys']]
            opt['cycles'] = {z['command']:[z[k] for k in ('edit','enter','changes')]
                             for z in timed['rows']}
            row['cycles'] = {}
            for z in read('clock/'+m):
                line=z['command']
                assert z['keys']==len(line)+3, z
                if line.startswith(('peek ','poke ')):
                    assert z['monitors']==1
                row['cycles'][line]=[z[f] for f in ('edit','enter','changes')]
    return result


if __name__=='__main__':
    print(json.dumps(collect(*map(Path,sys.argv[1:])),indent=1))
