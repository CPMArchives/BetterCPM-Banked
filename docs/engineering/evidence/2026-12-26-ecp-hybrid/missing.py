"""Verify the Phase F startup guard on independent disposable disk copies."""
from pathlib import Path
s=Path('test.py').read_text()
s=s.replace("cpm('0:submit.com','old.com')","""missing='mrecover.com' if rc else 'mmsinit.com'
subprocess.run(['cpmrm','-T','raw','-f','bettercpm-romwbw','boot.img','0:'+missing],cwd=w,check=True)
cpm('0:submit.com','old.com')""")
s=s[:s.index("    test('ver /v',ver)")]+"""    diagnostic=missing.upper().encode()+b' missing or invalid. MMS unavailable.'
    assert t.data.count(diagnostic)==1,t.data[-540:]
    test('fprobe','F UNAVAILABLE')
    test('on','CONTROL OK')
    test('submit two;ping','D2RESOLVER>PING','D1RESOLVER>PING','DONE','43RESOLVER>ping',count=3)
    test('runmax','03RESOLVER>runmax',big,count=1)
    assert t.data.count(diagnostic)==1
    print('PASS',flush=True)
"""+s[s.index('finally:'):]
exec(compile(s.replace("else '.txt'","else '.missing'"),'missing-test','exec'))
