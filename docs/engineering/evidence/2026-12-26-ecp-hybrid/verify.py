"""Run in the lab root. Discard host paths, simulator headers and editor redraws."""
import json
from pathlib import Path
base = Path('base')
for platform in ('cpmsim', 'romwbw'):
    build = platform+'-63-build'
    maps = [json.loads((root/build/'full-map.json').read_text()) for root in [Path('control'), base]]
    control, trial = maps
    assert control['memory'] == trial['memory']
    assert control['common'] == trial['common'] == 0xfd00
    for component in ('mms-entry','mms-fixed','common'):
        assert control['components'][component] == trial['components'][component]
    for component, size in [('ctx',188), ('observe',88), ('console',721)]:
        assert trial['components'][component]['size'] == size
    for ext in ('.test','.auditlog','.failtest'):
        assert (base/(platform+ext)).read_bytes().rstrip().endswith(b'PASS')
    log=(base/(platform+'.test')).read_text().splitlines()
    print(platform,'63K   map, common, MMS fixed and entry match unmodified build')
    print(*[s for s in log if s.startswith(('Fixed bytes','Ledger'))],sep='\n')
    for extension in ('.txt','.audit','.missing'):
        raw=(base/(platform+'63'+extension)).read_bytes()
        lines=[line.rstrip(b'\r').split(b'\r')[-1].rstrip() for line in
               raw[raw.index(b'BetterCP/M Banked 1.1'):].split(b'\n')]
        text=b'\n'.join(line for line in lines if line)
        if extension=='.txt':
            assert text.count(b'E1RESOLVER>PING') == 2
            assert text.count(b'43RESOLVER>ping') == 5
            assert text.count(b'F REPORT ') == 2
            assert b'> AFTER' not in text and b'Observer depth' in text and b'Script depth' in text
        if extension=='.audit':
            assert lines.count(b'?') == 2 and b'SHOULDSTOP' not in text
            assert b'EXPANDED' not in lines and b'ALIASED' not in lines
        else:
            assert b'PASS 64512 through FCFFh' in text
        print(platform+extension)
        print(text.decode('ascii',errors='backslashreplace'))
