from pathlib import Path
s=Path('run.py').read_text().replace("from shell.patch import install\ninstall(w/'boot.img')","")
Path('run.py').write_text(s)
a=Path('audit.py').read_text()
a=a.replace("    for cmd in ['on'", """    if platform=='romwbw':
        for command in ['assign m:=md0:','assign m:=','mmsinit']:
            t.type_command(command)
            t.expect(PROMPT,150)
    assert b'MMS active' in t.data
    for cmd in ['on'""")
a=a.replace("    assert b'FAILED!' not in t.data","""    assert b'FAILED!' not in t.data and b'SHOULDSTOP' not in t.data
    assert t.data.count(b'SECOND REFUSED')==3
    assert b'LEFT;ECHO RIGHT' in t.data and b'> QUEUED' in t.data
    print('PASS',flush=True)""")
Path('check.py').write_text(a)
