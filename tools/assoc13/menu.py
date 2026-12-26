"""Three interactive menus on a private clone. Include a cross-area Ctrl-C."""
from pathlib import Path
import sys,os,subprocess,shutil,tempfile,re
P=Path.cwd()
sys.path.insert(0,str(P/'source/tools'))
from test_romwbw_system import Terminal
k=sys.argv[1]
key='cpmsim'+k
w=Path((P/(key+'.final')).read_text().splitlines()[0])
work=Path(tempfile.mkdtemp(dir=P))
shutil.copytree(w/'disks',work/'disks')
shutil.copyfile(w/'diskdefs',work/'diskdefs')
def copy(name,target):
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','disks/drivea.dsk',name,target],cwd=work,check=True)
(work/'menu.cfg').write_bytes(b'A0:MENU\r\nEDGE.BIN\r\n7:OTHER.WS\r\nLOST.BAD\r\n\x1a')
copy('menu.cfg','4:menu.cfg')
copy('menu.cfg','7:child.zex')
sim=Path(os.environ['ECP_PLATFORM']).resolve()/'Banked-linear/cpmsim'
t=Terminal(sim,work,command=[str(sim)])
prompt=r'\rA[04][^\r\n]*> _ \rA[04][^\r\n]*> '
menu=re.escape('Menu (number, P pause, X exit)')
big='PASS 64512' if k=='63' else '62 KiB COM passed'
def test(cmd,expect):
    i=len(t.data)
    t.type_command(cmd)
    t.expect(prompt,8)
    text=t.data[i:].decode('latin1').split('\r\n',1)[-1]
    print(cmd,repr(text[-130:]),flush=True)
    assert expect in text
def keypress(key,marker):
    os.write(t.master,key)
    t.expect(marker,8)
try:
    t.expect(prompt,8)
    test('config /show','A:')
    test('rsx load shell','RSX updated')
    test('a4:','A4>')
    test('path a7: a0:','A7:')
    test('child','QUEUE BUSY')
    test('child.zex',big)
    test('config /assoc ws c lbstop','Association saved')
    t.type_command('a0:menu')
    t.expect(menu)
    keypress(b'1',menu)
    keypress(b'1',menu)
    keypress(b'2',big)
    t.expect(menu)
    keypress(b'4',r'\?')
    t.expect(menu)
    keypress(b'3','ABORT NOW')
    keypress(b'\x03',menu)
    keypress(b'2',big)
    t.expect(menu)
    keypress(b'X',menu)
    keypress(b'X',menu)
    keypress(b'X',prompt)
    test('a0:whoami','HERE=A4')
    test('a0:','A0')
    test('rsx unload shll','RSX updated')
    assert t.data.count(b'Menu (number')==9
    print('COMPLETE')
finally:
    t.close()
    (P/(key+'-menu.serial')).write_bytes(t.data)
