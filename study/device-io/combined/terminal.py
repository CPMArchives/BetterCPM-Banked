"""Check driver admission and routing across terminal replacement on TCAP media."""
from pathlib import Path
s=(Path(__file__).parent/'rawcheck.py').read_text()
start=s.index("        test('arm','PASS')")
end=s.index("\nfinally:",start)
s=s[:start]+"""        def confirm(cmd,want):
            print('RUN',cmd,flush=True)
            t.type_command(cmd)
            t.expect(re.escape(want),240 if rc else 15)
            t.expect(r'ROOT\\]>  (?: |\\r)?A0 \\[ROOT\\]> ',60)
            print('OBSERVED',want)
        for kind,report in [('ansi','ANSI'),('vt52','VT52'),('dec','DEC'),('basic','Basic')]:
            want=report+' console'+(', TCAP 2.0' if kind!='basic' else '')
            confirm('monitor '+kind,want)
            confirm('monitor',want)
            confirm('write',' done')
            confirm('seconds','PASS')
        test('screen')
        big()
        test('stat mem','MMS 1.0 active')
        print('TERMINAL VERIFIED')
        sys.exit(0)
"""+s[end:]
exec(compile(s,'driver-terminal','exec'))
