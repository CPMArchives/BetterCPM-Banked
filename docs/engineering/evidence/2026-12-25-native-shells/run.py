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
for sub,lines in [('SOLO',['ECHO SOLODONE']),('JOIN',['MENU','ECHO BATCHDONE'])]:
    (P/(sub+'.SUB')).write_bytes(('\r\n'.join(lines)+'\r\n\x1a').encode())
for name in ('SOLO.SUB','JOIN.SUB','ERROR.COM','DROP.COM','RESET.COM','LOST.COM','SHSTACK.RSX','MENU.COM','FILES.COM','GUARD.COM'):
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',str(P/('FILE62.COM' if name=='FILES.COM' and rom and k==62 else name)),'0:'+name],cwd=w,check=True)
for name in ('MENU.COM','FILES.COM'):
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',str(P/'DECOY.COM'),'1:'+name],cwd=w,check=True)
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
    guard=('guard',['GUARD PASS four frames overflow underflow wrong owner'])
    chain=['MENU PUSH depth 1','FILES PUSH depth 2',bigmark,'FILES RESUME state verified; POP depth 1','MENU RESUME state verified; POP depth 0']
    ver=('ver /v',[f'TPA available: {k}K'])
    load=('rsx load shstack',['RSX updated'])
    for cmd,markers in [
        ver, ('var tag=MiXeD;echo %tag%',[r'> MiXeD\r']),
        ('submit solo',[r'\nSOLODONE\r']), (big,[bigmark]),
        load, ('rsx list',['XNSH 1[.]0']),guard,
        ('menu',chain),('menu',chain),
        ('menu;ver /v',[chain[0],ver[1][0],*chain[1:]]),
        ('submit join',[chain[0],r'\nBATCHDONE\r',*chain[1:]]),
        ('submit join;ver /v',[chain[0],r'\nBATCHDONE\r',ver[1][0],*chain[1:]]),
        ('a1:;a0:menu',chain), ('a0:',[]),
        ('error',[chain[0],'[?]',chain[-1]]),
        ('lost',[chain[0],'[?]']),guard,
        ('drop',[chain[0],'RSX updated']),ver,
        load,guard,('menu',chain),('rsx unload xnsh',['RSX updated']),
        (big,[bigmark]),load,('reset',[chain[0]]),ver,load,guard,
        ('rsx unload xnsh',['RSX updated']),ver]:
        print(platform,k,cmd,flush=True)
        t.type_command(cmd)
        for marker in markers:
            t.expect(marker,25)
        t.expect(r'\rA1[^\r]*> _ ' if cmd=='a1:;a0:menu' else PROMPT,30)
    assert b'DECOY HIT' not in t.data
    assert b'SHELL PROBE FAIL' not in t.data
    assert t.data.count(b'FILES PUSH depth 2')==7
    print('PASS',platform,k,flush=True)
finally:
    t.close()
    (w/'console.log').write_bytes(t.data)
