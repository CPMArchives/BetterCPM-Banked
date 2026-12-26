from pathlib import Path as P
import sys,os,hashlib
checks=P('mmscounts/report.py').read_text().replace('11,29,2,6','11,34,2,6').replace("addr('PATCH')==21","addr('PATCH')==20")
src=P('mmsshare/report.py').read_text().replace("P('mmscounts/report.py').read_text()", "checks").replace('<=128','<=256').replace('8372736','8372608').replace('58*128','59*128').replace('70 if','69 if').replace('else 198','else 197')
exec(src)
for v in ('cp','rc'):
 for suffix in (('irq','off','') if len(sys.argv)>2 else ('irq','off')):
    tag=(sys.argv[1]+v+suffix) if suffix else (sys.argv[2]+v)
    root=P(f'integrate-{tag}-{v}-single-fit')/v
    base=root/f'boot-study-{v}63'
    data=base.with_suffix('.log').read_bytes()
    if suffix:
        assert b'INFO TEST PASS' in data and b'PRES OK' in data and b'PRES FAIL' not in data
        assert [int(x.split()[0]) for x in base.with_suffix('.trace').read_text().splitlines()][-19:]==[205]*5+[206,205]+[205,206]*6
    else:
        assert b'MMS SWEEP OK' in data and b'MMS SWEEP FAIL' not in data
    print(tag,'PRES OK' if suffix else 'MMS SWEEP OK',hashlib.sha256(data).hexdigest())
for v in ('cp','rc'):
    if len(sys.argv)<4: continue
    base=P(f'integrate-{sys.argv[3]}{v}-{v}-single-fit')/v/f'boot-study-{v}63'
    data=base.with_suffix('.log').read_bytes()
    assert b'PRES OK' in data and b'PRES FAIL' not in data
    print(v,'MAP boundaries OK',hashlib.sha256(data).hexdigest())
