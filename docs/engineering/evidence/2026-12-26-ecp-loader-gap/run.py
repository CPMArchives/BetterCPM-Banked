import sys,os,shutil,subprocess,re,time,tempfile
from pathlib import Path
P=Path.cwd()
root=Path(os.environ['ECP_PLATFORM']).resolve()
sys.path.insert(0,str(P/'source/tools'))
from test_romwbw_system import Terminal
from check_banked_hbios_62k import ide_header,SIZE
from check_banked_usb import PROMPT
platform,k=sys.argv[1:3]
extra='history' in sys.argv
slices=16 if extra and platform=='romwbw' else 1
b=P/f'{platform}-{k}-build'
w=Path(tempfile.mkdtemp(dir=P))
print(w,flush=True)
(w/'disks/images').mkdir(parents=True)
shutil.copyfile(b/'diskdefs',w/'diskdefs')
shutil.copyfile(b/'disk.img',w/'boot.img')
def cpm(*args):
    subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw','boot.img',*args],cwd=w,check=True)
for name in ['ecp','on','off','dma']:
    subprocess.run(['z80asm','-fb','-o'+name+'.com',str(P/(name+'.mac'))],cwd=w,check=True)
    cpm(name+'.com','0:'+name+'.com')
for name,data in [('ecpdoc.txt',b'DOCUMENT PASS\r\n\x1a'),('empty.com',b''),('ecptest.sub',b'LISTDOC ECPDOC.TXT\r\nECHO BATCHDONE\r\n\x1a')]:
    (w/name).write_bytes(data)
    cpm(name,'0:'+name)
cpm('off.com','1:ecp.com')
(w/'badsub.sub').write_bytes(b'DECLINE\r\nECHO NOTEXPECTED\r\n\x1a')
cpm('badsub.sub','0:badsub.sub')
(w/'broken.com').write_bytes(b'\xc9'*49152)
cpm('broken.com','0:broken.com')
disk=bytearray((w/'boot.img').read_bytes())
entries=[i for i in range(131072,147456,32) if disk[i:i+12]==b'\x00BROKEN  COM']
print([disk[i+12] for i in entries],flush=True)
assert len(entries)==2
disk[entries[0]+12]=0
disk[entries[0]+15]=1
(w/'boot.img').write_bytes(disk)
cpm('0:big.com','edge.bin')
assert (w/'edge.bin').stat().st_size==int(k)*1024
if platform=='romwbw':
    raw=bytearray((w/'boot.img').read_bytes())
    raw[4096+30]=slices
    with (w/'session.ide').open('wb') as f:
        f.write(ide_header(raw,slices));f.write(raw)
        for _ in range(slices-1):f.write(bytes([229])*SIZE)
    sim=root/'RC2014/rc2014-usb'
    command=[str(sim),'-b','-a','-f','-r',str(root/'RC2014/RCZ80_std.rom'),'-i','session.ide']
else:
    shutil.copyfile(w/'boot.img',w/'disks/drivea.dsk')
    sim=root/'Banked-linear/cpmsim'
    command=[str(sim)]
t=Terminal(sim,w,command=command)
try:
    if platform=='romwbw':
        t.expect(r'Boot \[H=Help\]:',30)
        time.sleep(.6);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
    t.expect(PROMPT,45)
    def test(cmd,*markers,count=0,prompt=PROMPT):
        print(cmd,flush=True)
        i=len(t.data)
        t.type_command(cmd)
        for marker in markers:t.expect(marker,30)
        t.expect(prompt,60 if cmd=="cold" else 20)
        chunk=t.data[i:]
        assert chunk.count(b'RESOLVER>')==count and b'TEST FAIL' not in chunk,chunk[-220:]
    ver=f'TPA available: {k}K'
    big='PASS 64512 through FCFFh' if k=='63' else '62 KiB COM passed'
    test('ver /v',ver)
    test('listdoc ECPDOC.TXT','[?]')
    test('on','CONTROL OK')
    test('listdoc EcpDoc.TxT','RESOLVER>listdoc EcpDoc.TxT','DOCUMENT PASS',count=1)
    if extra:
        os.write(t.master,b'\x0b')
        t.expect('listdoc EcpDoc.TxT_ ')
        os.write(t.master,b'\r')
        t.expect('RESOLVER>listdoc EcpDoc.TxT')
        t.expect('DOCUMENT PASS')
        t.expect(PROMPT)
        test('var doc=EcpDoc.TxT')
        test('listdoc %doc%','RESOLVER>listdoc EcpDoc.TxT','DOCUMENT PASS',count=1)
        if slices==16:
            test('path p0:','PATH: P0:')
            test('nosuch','RESOLVER>nosuch','[?]',count=1)
        print('HISTORY PASS',flush=True)
        sys.exit(0)
    test('runmax','RESOLVER>',big,count=1)
    test('ver /v',ver)
    test('type ecpdoc.txt','DOCUMENT PASS')
    for cmd in ['.listdoc',':listdoc','a0:listdoc','0:listdoc','a32:listdoc','q:fake','bad.name','toolongxx']:
        test(cmd,'[?]')
    test('empty','EMPTY PROGRAM')
    test('over','FILE WILL NOT FIT')
    test('broken','READ ERROR')
    test('trydma','DMA PASS',count=1)
    test('submit badsub','RESOLVER>','[?]',count=1)
    test('decline;echo NOTEXPECTED','RESOLVER>','[?]',count=1)
    assert b'\nNOTEXPECTED' not in t.data
    test('path p0:','PATH: P0:')
    test('nosuch','DRIVE UNAVAILABLE')
    test('a0:path /default')
    for cmd in ['decline','noreply','xlate','malform','invalid','span']:
        test(cmd,'RESOLVER>',*(['REJECTED'] if cmd[0] in 'mis' else []),'[?]',count=1)
    test('handled;echo AFTEROK','RESOLVER>','AFTEROK',count=1)
    test('listdoc ecpdoc.txt;echo QDONE','DOCUMENT PASS','QDONE',count=1)
    test('submit ecptest','DOCUMENT PASS','BATCHDONE',count=1)
    longline='handled '+'Ab'*59+'Z'
    assert len(longline)==127
    test(longline,'RESOLVER>'+longline,count=1)
    test('wide','A'*121+'Z',count=1)
    test('runmax',big,count=1)
    test('a1:',prompt=r'\rA1[^\r]*> _ ')
    test('runmax',big,count=1,prompt=r'\rA1[^\r]*> _ ')
    test('a0:')
    test('off','CONTROL OK')
    test('runmax','[?]')
    test('on','CONTROL OK')
    test('cold')
    test('runmax','[?]')
    test('on','CONTROL OK')
    test('ren saved.com=ecp.com')
    test('runmax','[?]')
    test('ren ecp.com=empty.com')
    test('ecp','EMPTY PROGRAM')
    test('runmax','[?]')
    test('cold')
    test('runmax','[?]')
    print('PASS',flush=True)
finally:
    t.close()
    (P/(f'{platform}{k}'+('.history' if extra else '.txt'))).write_bytes(t.data)
