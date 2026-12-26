"""Generate the hybrid tests from the prior independent command trial."""
from pathlib import Path
s=Path('trial.py').read_text()
s=s.replace("for key,lines in [","""for key,lines in [('mix',['LEGACY TWO']),('rev',['SUBMIT TWO']),('same',['LEGACY R3','ECHO OLD']),""")
s=s.replace("cpm('0:submit.com','old.com')","""from banked_mms import module
rc=platform=='romwbw'
fixed=module(w,'mms' if rc else 'fixed',0x5600,rc=rc)[0]
assert len(fixed)==(506 if rc else 512)
image=(w/'boot.img').read_bytes()
assert image[0xd580:0xd780]==fixed.ljust(512,b'Z')
print('Fixed bytes',len(fixed),flush=True)
sdk=P/'source/sdk/banked/mms'
src=P/'source/src/banked/mms'
display=(sdk/'mms.inc').read_text()+(sdk/'calls.inc').read_text()
display+=(src/'report.inc').read_text().replace('; @detail@',(src/'detail.inc').read_text())
(w/'display.inc').write_text(display)
phase=P/'source/tools/studies/mmsphasef'
shutil.copyfile(phase/'client.mac',w/'client.mac')
subprocess.run(['z80asm','-fb','-ofprobe.com','client.mac'],cwd=w,check=True)
cpm('fprobe.com','0:fprobe.com')
cpm('0:submit.com','old.com')""")
s=s.replace("    test('on','CONTROL OK')","""    if rc:
        test('fprobe','F UNAVAILABLE')
        test('assign m:=md0:')
        test('mmsinit','MD0 assigned')
        test('assign m:=')
        test('mmsinit','MMS active')
    summary='Managed bytes 253952   Free bytes 244992' if rc else 'Managed bytes 131072   Free bytes 122240'
    test('stat mem','Maximum loadable COM: 64512 bytes',summary)
    test('fprobe','F REPORT ')
    test('on','CONTROL OK')""")
s=s.replace("    test('legacy many'","""    test('submit mix','E1RESOLVER>PING','E0RESOLVER>PING','DONE',count=2)
    test('legacy rev','E1RESOLVER>PING','E0RESOLVER>PING','DONE',count=2)
    test('submit same','D2RESOLVER>PING',count=1)
    test('legacy many'""")
s=s.replace("'C3RESOLVER>PING','C0RESOLVER>PING','ECP budget',count=4","'D2RESOLVER>PING','D0RESOLVER>PING','ECP budget',count=3")
s=s.replace("'legacy l1','LEGACYEND'","'legacy l1;echo AFTER','Observer depth'").replace("'submit r1','Script depth'","'submit r1;echo AFTER','Script depth'")
s=s.replace("    assert b'ECHO OLD' not in t.data","""    assert b'ECHO OLD' not in t.data and b'LEGACYEND' not in t.data
    assert b'> AFTER' not in t.data
    test('fprobe','F REPORT ')
    test('stat mem',summary)
    packets=re.findall(rb'F REPORT ([0-9A-F]+)',t.data)
    assert len(packets)==2
    import runpy
    check=runpy.run_path(str(phase/'run.py'))['check_report']
    for packet in packets: print('Ledger',check(b'F REPORT '+packet,rc))
""")
s=s.replace("from shell.patch import install\ninstall(w/'boot.img')","")
s=s[:s.index('for n in [\'ONE.RSX')]+s[s.index("(w/'join.sub')"):]
s=s[:s.index("    test('rsx load")]+s[s.index("    test('wide'"):]
Path('test.py').write_text(s)
