"""Collect normalized evidence from control, p2, auto and bounds run directories."""
import json,re,sys
from pathlib import Path
src,dest=map(Path,sys.argv[1:])
for group in ['control','p2','auto','bounds']:
    records={}
    for mode in ('cp','cm','cl','rp','rm','rl'):
        path=src/group/mode
        if group!='control':path=path.with_suffix('.log')
        text=path.read_text()
        assert text.strip().splitlines()[-1].startswith('PASS '),path
        assert '/Users/' not in text and '/private/tmp/' not in text
        if group=='p2':
            for i in '123': assert i+'-YDIR' in text
        if group=='auto':
            guest=path.with_suffix('.txt').read_bytes()
            for i in '2345':assert (i+'-NDIR').encode() in guest
            assert guest.count(b'62 KiB COM passed' if mode.endswith('l') else b'PASS 64512 through FCFFh')==3
        records[mode]=text.splitlines()
    (dest/(group+'.json')).write_text(json.dumps(records,indent=2)+'\n')
