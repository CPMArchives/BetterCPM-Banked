import sys,os,shutil,subprocess,re,time
from pathlib import Path
import hashlib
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
expected='0db9054dfc6a7d6a00f845f484ad8ac1354594399c3c1cc52578eac83c41909f' if rom else {
    62:'6ec462b355211e7f0c541871f289435dfb4b2db13a1dfdae800b017ffa714212',
    63:'1d2464c13bc7e60fd7e4533e6c544ee2b6706faa74a5602a70acc6a6d3cb4e44'}[k]
assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
with source.open('rb') as f:
    (w/'boot.img').write_bytes(f.read(SIZE))
from patch import install
install(w/'boot.img')
(w/'JOIN.SUB').write_bytes(b'MENU\r\nECHO BATCHDONE\r\n\x1a')
for name in ['JOIN.SUB','LINE.RSX','FRAME.RSX','MENU.COM','FILES.COM','VIEW.COM','GUARD.COM','EMPTY.COM','BUSY.COM','BYTE.COM','BULK.COM']:
    f=w/name if name=='JOIN.SUB' else P/('VIEW62.COM' if name=='VIEW.COM' and rom and k==62 else name)
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',str(f),'0:'+name],cwd=w,check=True)
probe='MAX62.COM' if rom and k==62 else 'BIG.COM'
subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img','0:'+probe,'edge.bin'],cwd=w,check=True)
assert (w/'edge.bin').stat().st_size==k*1024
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
    ver=('ver /v',[f'TPA available: {k}K'])
    def echo(n):
        return 'Ab7x'*(n//4)+'Z'*(n%4)
    chain=['MENU SAVED 1 LINE 8 BYTE','FILES SAVED 2 LINE 7 COPY','VIEW SAVED 3 LINE 125 BYTE',bigmark,echo(125-len(big)-9),'VIEW VERIFIED 36 POP 2','FILES VERIFIED 36 POP 1','MENU VERIFIED 36 POP 0']
    suite=[
        ver,('rsx load line',['RSX updated']),('rsx load frame',['RSX updated']),
        ('guard',['GUARD PASS']),('empty',['BOTH EMPTY']),
        ('byte;'+big,['BYTE SAVED',bigmark,echo(120),'BYTE VERIFIED']),
        ('bulk;'+big,['BULK SAVED',bigmark,echo(120),'BULK VERIFIED']),
        ('menu',chain),
        ('menu;rsx frame.rsx r',[chain[0],'RSX rejected',*chain[1:]]),
        ('menu;rsx line.rsx r',[chain[0],'RSX rejected',*chain[1:]]),
        ('submit join;'+big,[chain[0],'BATCHDONE',bigmark,*chain[1:]]),
        ('menu;rsx unload xfrm',[chain[0],'RSX rejected',*chain[1:]]),
        ('menu;rsx unload xlin',[chain[0],'RSX rejected',*chain[1:]]),
        ('empty',['BOTH EMPTY']),ver,('rsx unload xfrm',['RSX updated']),
        ('rsx unload xlin',['RSX updated']),(big,[bigmark]),ver]
    controls=len(sys.argv)>3 and sys.argv[3]=='controls'
    if controls:
        suite=[ver,('rsx load line',['RSX updated']),('rsx load frame',['RSX updated']),
               ('rsx frame.rsx r',['RSX updated']),('rsx line.rsx r',['RSX updated']),
               ('busy',['OBSERVED COPY REPLACED BUSY LINE']),('empty',['BOTH EMPTY']),
               ('rsx unload xfrm',['RSX updated']),('rsx unload xlin',['RSX updated']),ver]
    for cmd,markers in suite:
        print(platform,k,cmd,flush=True)
        t.type_command(cmd)
        for marker in markers:
            t.expect(marker,25)
        t.expect(PROMPT,25)
    assert b'PROBE FAILED' not in t.data
    if not controls:
        assert t.data.count(b'VIEW VERIFIED')==6
        assert t.data.count(bigmark.encode())==10
        assert t.data.count(b'RSX rejected')==4
        assert t.data.count(b'VERIFIED 36 POP')==20
    print('PASS',platform,k,flush=True)
finally:
    t.close()
    (w/'console.log').write_bytes(t.data)
