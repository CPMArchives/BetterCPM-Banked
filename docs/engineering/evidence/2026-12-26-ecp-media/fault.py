from pathlib import Path
import subprocess
Path('waitio.mac').write_text("""        ASEG
        ORG 100H
        LD DE,MSG
        LD C,9
        CALL 5
        LD C,1
        CALL 5
        JP 0
MSG:    DB 'FAULT WINDOW$'
        END
""")
subprocess.run(['z80asm','-fb','-owaitio.com','waitio.mac'],check=True)
s=Path('run.py').read_text().replace('pause.com\x27.split()', "pause.com waitio.com'.split()")
assert 'waitio.com' in s
i=s.index("    test('lost'")
j=s.index("    pushes=",i)
s=s[:i]+"""    from binascii import crc_hqx
    from contextlib import contextmanager
    @contextmanager
    def damaged():
        path=w/('session.ide' if rc else 'disks/drivea.dsk')
        off=0x9b80+(1024 if rc else 0)
        with path.open('r+b',buffering=0) as media:
            media.seek(off)
            data=media.read(512)
            assert len(data)==512 and crc_hqx(data,65535)==0
            try:
                media.seek(off+511)
                media.write(bytes([data[-1]^1]))
                yield
            finally:
                media.seek(off)
                media.write(data)
                media.seek(off)
                assert media.read(512)==data
    test('pause','Push 1')
    with damaged():
        test('ver /v','SH IO')
    test('wake','Shell request refused')
    test('ping','03RESOLVER>ping',count=1)
    print('Pending failure',flush=True)
    t.type_command('jnest;waitio;ping;echo STRAY')
    t.expect('03RESOLVER>jnest',120)
    t.expect('Push 1',120)
    t.expect('FAULT WINDOW',120)
    start=len(t.data)
    with damaged():
        os.write(t.master,b'x')
        t.expect('SH IO',100)
        t.expect(PROMPT,100)
    test('ver /v',ver)
    assert b'RESOLVER>' not in t.data[start:]
    assert b'> STRAY' not in t.data and b'Push 2' not in t.data[start:]
    assert t.data.count(b'TPA available:')==2
    test('rsx unload shll','RSX updated')
    test('rsx load shell','RSX updated')
"""+s[j:]
s=s.replace("    assert t.data.count(b'Shell cancelled')==5 and b'Unexpected return' not in t.data","    assert b'Shell cancelled' not in t.data and t.data.count(b'SH IO')>=2")
Path('media.py').write_text(s)
