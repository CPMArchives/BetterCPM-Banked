"""In a separate four-level copy, queue maximum COM between publication and consumption."""
from pathlib import Path
p=Path('build.py')
s=p.read_text().replace("('VIEW','VIEW',3,'A0:TOOLS'),","('VIEW','VIEW',3,'A0:TOOLS;A0:BIG'),('VIEW62','VIEW',3,'A0:TOOLS;A0:MAX62'),")
p.write_text(s)
p=Path('run.py')
s=p.read_text().replace("else name)","else 'VIEW62.COM' if name=='VIEW.COM' and rom and k==62 else name)")
s=s[:s.index('    chain=')]+"""    chain=['MENU SAVED 1','FILES SAVED 2','VIEW SAVED 3','COPY REFUSED','TOOLS SAVED 4 LINE 125',bigmark,bigmark,echo(125-len(big)-9),'TOOLS VERIFIED 36 POP 3','VIEW VERIFIED 36 POP 2','FILES VERIFIED 36 POP 1','MENU VERIFIED 36 POP 0']
    suite=[ver,('rsx load one',['RSX updated']),('menu',chain),('empty',['EMPTY PASS']),('rsx unload xone',['RSX updated']),ver]
"""+s[s.index('    for cmd,markers'):]
s=s[:s.index("    assert t.data.count(b'TOOLS")]+"""    assert t.data.count(bigmark.encode())==2
    assert t.data.count(b'VERIFIED 36 POP')==4
"""+s[s.index("    print('PASS'"):]
p.write_text(s)
