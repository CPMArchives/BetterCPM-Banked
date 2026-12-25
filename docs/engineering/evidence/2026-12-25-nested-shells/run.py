import sys,os,shutil,subprocess,re,time
from pathlib import Path
from struct import pack
P=Path.cwd()
ROOT=Path(os.environ['SHELL_LAB']).resolve()
sys.path.insert(0,str(ROOT/'repo/tools'))
from test_romwbw_system import Terminal
from check_banked_hbios_62k import ide_header,SIZE
from check_banked_usb import PROMPT
os.environ['PATH']=str(ROOT/'bin')+':'+os.environ['PATH']
platform=sys.argv[1]
k=int(sys.argv[2])
w=P/f'{platform}-{k}'
w.mkdir(exist_ok=False)
(w/'disks/images').mkdir(parents=True,exist_ok=True)
shutil.copyfile(P/'diskdefs',w/'diskdefs')
rom=platform=='romwbw'
source=ROOT/('BetterCPM-Banked-1.1-Standalone/Banked-Boot.img' if rom else f'BetterCPM-Banked-1.1-cpmsim/factory/{k}/drivea.dsk')
with source.open('rb') as f:
    (w/'boot.img').write_bytes(f.read(SIZE))
for name in ('SHSTACK.RSX','MENU.COM','FILES.COM','GUARD.COM'):
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',str(P/('FILE62.COM' if name=='FILES.COM' and rom and k==62 else name)),'0:'+name],cwd=w,check=True)
if rom:
    with (w/'session.ide').open('wb') as f,source.open('rb') as stock:
        f.write(ide_header((w/'boot.img').read_bytes(),16))
        f.write((w/'boot.img').read_bytes())
        stock.seek(SIZE)
        shutil.copyfileobj(stock,f)
    sim=ROOT/'bin/rc2014-usb'
    command=[str(sim),'-b','-a','-f','-r',str(ROOT/'RCZ80_std.rom'),'-i','session.ide']
else:
    shutil.copyfile(w/'boot.img',w/'disks/drivea.dsk')
    sim=ROOT/'bin/cpmsim'
    command=[str(sim)]
t=Terminal(sim,w,command=command)
try:
    if rom:
        t.expect(r'Boot \[H=Help\]:',45)
        time.sleep(.8);os.write(t.master,b'2');time.sleep(.5);os.write(t.master,b'\r')
        t.expect('Enter = auto',45)
        os.write(t.master,b'\r' if k==63 else b'6')
        t.expect('63K / qualified RCZ80' if k==63 else '62K / manual',45)
    t.expect(PROMPT,75)
    big='big' if k==63 or not rom else 'max62'
    bigmark='PASS 64512 through FCFFh' if k==63 else '62 KiB COM passed'
    for cmd,markers in [
        ('ver /v',[f'TPA available: {k}K']), 
        ('rsx load shstack',['RSX updated']),
        ('rsx list',['XSHL 1[.]0']),
        ('guard',['GUARD PASS four frames overflow underflow wrong owner']),
        ('menu',['MENU PUSH depth 1','FILES PUSH depth 2',bigmark,'FILES RESUME state verified; POP depth 1','MENU RESUME state verified; POP depth 0']),
        ('guard',['GUARD PASS four frames overflow underflow wrong owner']),
        ('ver /v',[f'TPA available: {k}K']),
        ('rsx unload xshl',['RSX updated']),
        (big,[bigmark])]:
        print(platform,k,cmd,flush=True)
        t.type_command(cmd)
        for marker in markers:
            t.expect(marker,50)
        t.expect(PROMPT,50)
    assert b'SHELL PROBE FAIL' not in t.data
    print('PASS',platform,k,flush=True)
finally:
    t.close()
    (w/'console.log').write_bytes(t.data)
