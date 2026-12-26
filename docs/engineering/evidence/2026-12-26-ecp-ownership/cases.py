from pathlib import Path
import sys
auto=sys.argv[1]=='auto'
p=Path('trial.py')
s=p.read_text().replace("for key,lines in [","""for key,lines in [('r1',['SUBMIT R2','ECHO OLD','ECHO OLD']),('r2',['SUBMIT R3','ECHO OLD']),('r3',['PING']),('l1',['LEGACY L2']),('l2',['LEGACY L3']),('l3',['ECHO LEGACYEND']),""")
s=s[:s.index("    test('ping;ping'")]+"""    test('ping;ping;ping;ping;ping','03RESOLVER>ping',*(['43RESOLVER>ping']*4),count=5)
    test('alpha','03RESOLVER>alpha','D1RESOLVER>BRAVO','ECP budget',count=2)
    test('submit d1','D2RESOLVER>BRAVO','E0RESOLVER>CHARLIE','Script depth',count=2)
    test('flood','03RESOLVER>flood','D1RESOLVER>PING','D0RESOLVER>PING','ECP budget',count=3)
    test('submit two;ping','D2RESOLVER>PING','D1RESOLVER>PING','DONE','43RESOLVER>ping',count=3)
    test('legacy many','C3RESOLVER>PING','C0RESOLVER>PING','ECP budget',count=4)
    test('legacy l1','LEGACYEND')
    test('submit r1','Script depth')
    test('ping','03RESOLVER>ping',count=1)
"""+s[s.index("    test('rsx load"):]
if auto:
    s=s.replace("'ECP budget'","'Limit'").replace("'Script depth'","'Limit'").replace("'C3RESOLVER>PING','C0RESOLVER>PING','Limit',count=4","'D2RESOLVER>PING','D0RESOLVER>PING','Limit',count=3").replace("'legacy l1','LEGACYEND'","'legacy l1','Limit'").replace("'submit r1','Limit'","'submit r1','D2RESOLVER>PING',count=1")
s=s.replace("    print('PASS',flush=True)","""    assert b'ECHO OLD' not in t.data
    print('PASS',flush=True)""")
p.write_text(s)
