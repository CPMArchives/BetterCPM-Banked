"""Extract compact evidence from completed developer runs. Require matching input hashes."""
import json,sys
from pathlib import Path
from hashlib import sha256

def collect(root):
    def read(name):
        return (root/name).read_text().splitlines()
    result=[]
    for profile in ('plain-cpmsim-63','plain-romwbw-63','base-cpmsim-62','base-cpmsim-63','tc-cpmsim-63',
                    'base-romwbw-62','base-romwbw-63','tc-romwbw-63'):
        mode,machine,k=profile.split('-')
        full,limits,drivers=[read(f'{stage}/{profile}.log') for stage in ('full','limits','drivers')]
        image=next(s for s in drivers if s.startswith('image ')).split()[1]
        assert full[0]==limits[0]=='source '+image
        assert full[1]=='fallback crc' and limits[1]=='fallback missing'
        assert full[-1]=='PASS '+profile.replace('-',' ')
        assert limits[-1]=='LIMIT '+full[-1]
        for name in ('ccp mini','ccp default','ccp missing','ccp bad','ccp other','show test'):
            assert name+" '?'" in full, (profile,name)
        assert drivers[-1]=='DRIVERS VERIFIED'
        assert drivers.count("RUN 'b2stat'")==2
        assert "history 'priorTWO'" in full
        resident=next((int(s.split()[1]) for s in drivers if s.startswith('resident ')),None)
        assert resident==({'cpmsim':512,'romwbw':506}[machine] if k=='63' and mode!='plain' else None)
        assert image==sha256((root/'composed'/mode/(machine+'-'+k)/'drivers.img').read_bytes()).hexdigest()
        regression=read(f'regress/{profile}.log')
        assert regression[-1]=='PASS drivers.img '+k+' '+('RomWBW' if machine=='romwbw' else machine)
        assert any('124ba' in line for line in regression)
        stacks=read(f'stacks/{profile}.log')
        assert stacks[-1]=='STACK PASS '+profile.replace('-',' ')
        assert stacks[0]=='source '+image
        rollback=read(f'rollback/{profile}.log')
        integration=read(f'integration/{profile}.log')
        for label,log in [('ROLLBACK',rollback),('INTEGRATION',integration)]:
            assert log[0]==full[0] and log[-1]==label+' '+full[-1]
        startup=read(f'startup/{profile}.log')
        assert startup[0]==full[0] and startup[-1]=='STARTUP '+full[-1]
        assert '7g' in startup[1] and 'CPX?' not in startup[1]
        probes=[drivers[i+1][1:2] for i,line in enumerate(drivers) if line=="RUN 'b2stat'"]
        assert probes==['+','-']
        examples=[line[:100] for line in regression if line.startswith(('get 1d81','get 00ff','observe ', 'poke ')) or '124ba' in line]
        for expected in ['FILE WILL NOT FIT','PROTECTED MEMORY','Application bytes OK','124ba','cba']:
            assert any(expected in line for line in examples), (profile,expected)
        tests=dict(startup=startup,bank0_probe=probes,monitor_and_cleanup=examples,
                   driver_commands=[line[4:] for line in drivers if line.startswith('RUN ')])
        for test in ('swap','session','interrupted'):
            log=read(f'{test}/{profile}.log')
            assert log[0]==full[0] and log[-1]==test.upper()+' '+full[-1]
            tests[test]=log
        if machine=='romwbw':
            ticks=[drivers[i+1].split()[1].split('\\')[0] for i,line in enumerate(drivers) if line=="RUN 'ticks'"]
            assert ticks==['PASS','PASS','FAIL'], (profile,ticks)
            tests['ticks_before_after_monitor_after_unload']=ticks
        if k=='63' and mode=='base':
            log=read(f'history/{profile}.log')
            assert log[0]==full[0] and log[-1]=='HISTORY '+full[-1]
            tests['function176']=log
        if resident is not None:
            log=read(f'boundary/{profile}.log')
            assert log[0]==full[0] and log[-1]=='BOUNDARY '+full[-1]
            assert log.count("blocks 'QC PASS'")==2 and "limits 'QC PASS'" in log
            tests['boundary']=log
        result.append(dict(**tests,rollback=rollback,integration=integration,stacks=stacks,profile=profile,source_sha256=image,resident_mms_bytes=resident,
            checks=[full[-1],limits[-1],drivers[-1],regression[-1]],combined=full[1:-1],limits=limits[1:-1]))
    faults=[line for line in read('descriptor.log') if line.startswith('descriptor recovery')]
    assert len(faults)==5 and read('retry.log')[-1]=='RETRY PASS base cpmsim 63'
    dual=[read(f'dual/base-{k}.log') for k in (62,63)]
    assert dual[0][0]==dual[1][0]
    for lines,k in zip(dual,(62,63)):
        assert lines[-1]==f'DUAL PASS base romwbw {k}'
        assert lines[0]=='source '+sha256((root/'dual/base'/f'romwbw-{k}'/'drivers.img').read_bytes()).hexdigest()
    return dict(dual=dual,baseline='banked-v1.5',profiles=result,descriptor_probes=faults,
        both_missing=read('retry.log')[-1])

if __name__=='__main__':
    if not __debug__: raise SystemExit('Assertions required')
    root=Path(sys.argv[1])
    print(json.dumps(collect(root),indent=2))
