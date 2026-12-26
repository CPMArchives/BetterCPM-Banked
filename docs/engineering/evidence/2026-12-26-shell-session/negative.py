"""Generate a second runner for disposable missing-command controls."""
from pathlib import Path
s=Path('run.py').read_text().replace("w=P/f'{platform}-{k}'","w=P/f'negative-{platform}-{k}'")
s=s.replace("install(w/'boot.img')","""install(w/'boot.img')
assert k==63
early_file='MRECOVER.COM' if rom else 'MMSINIT.COM'
subprocess.run(['cpmrm','-T','raw','-f','bettercpm-romwbw','boot.img','0:'+early_file],cwd=w,check=True)""")
s=s.replace('    t.expect(PROMPT,90 if rom else 6)',"""    t.expect(early_file+' missing or invalid',90)
    t.expect(PROMPT,90)""")
s=s[:s.index('    suite=[ver]')]+"""    suite=[ver,('mmsfree',['MMS unavailable']),(big,[bigmark])]
"""+s[s.index('    for cmd,markers'):]
s=s[:s.index('    assert t.data.count')]+"""    assert t.data.count(b'missing or invalid')==1
"""+s[s.index("    print('PASS'"):]
Path('missing.py').write_text(s)
