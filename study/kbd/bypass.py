"""Check byte delivery only, without installing KBD."""
import sys,os,time,shutil,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tools'))
from test_romwbw_system import Terminal
from check_banked_hbios_62k import ide_header
lab=Path(os.environ.get('KBD_LAB',root.parent/'PlatformLab')).resolve()
def check(p,w):
    data=(Path('runs')/(p+'-63-guard')/'boot.img').read_bytes()
    if p=='cpmsim':
        (w/'disks/images').mkdir(parents=True)
        (w/'disks/drivea.dsk').write_bytes(data)
        cmd=[str(lab/'Banked-linear/cpmsim')]
    else:
        (w/'test.ide').write_bytes(ide_header(data)+data)
        cmd=[str(lab/'RC2014/rc2014-usb'),'-b','-a','-f','-r',str(lab/'RC2014/RCZ80_std.rom'),'-i','test.ide']
    t=Terminal(Path(cmd[0]),w,command=cmd)
    try:
        if p=='romwbw':
            t.expect(r'Boot \[H=Help\]:',100)
            time.sleep(.5);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
        prompt=r'ROOT\]>  \rA0 \[ROOT\]> '
        t.expect(prompt,120)
        t.type_command('key')
        t.expect('KEY READY',35)
        for n in [30,30,29]:
            os.write(t.master,bytes([n]))
            actual=t.expect(':[0-9A-F]{2}',6)
            print(p,hex(n),actual,flush=True)
            assert actual==':%02X'%n
        os.write(t.master,b'\x1a')
        t.expect(prompt,30)
        os.write(t.master,b'\x1e')
        time.sleep(.3)
        t.type_command('ver')
        t.expect('BetterCP/M Banked',35)
        t.expect(prompt,30)
        print(p,'VER after 1E passed')
    finally:t.close()
for platform in ('cpmsim','romwbw'):
    with tempfile.TemporaryDirectory() as temp:check(platform,Path(temp))
