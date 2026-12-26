import sys,os,time,shutil,re,hashlib,subprocess,json,tempfile
from pathlib import Path
P=Path.cwd()
root=Path(os.environ['ECP_PLATFORM']).resolve()
sys.path.insert(0,str(P/'source/tools'))
from test_romwbw_system import Terminal
from check_banked_hbios_62k import ide_header,SIZE
from banked_mms import module
platform,k=sys.argv[1:3]
fault=sys.argv[3] if len(sys.argv)>3 else ''
rc=platform=='romwbw'
assert fault in ('','1A','1R','2A','2R','3A','3R')
b=P/f'{platform}-{k}-build'
w=Path(tempfile.mkdtemp(dir=P))
print(w,flush=True)
(w/'disks/images').mkdir(parents=True)
(w/'diskdefs').write_text((b/'diskdefs').read_text()+"""
diskdef doc
 seclen 512
 tracks 160
 sectrk 10
 blocksize 2048
 maxdir 128
 skewtab 0,2,4,6,8,1,3,5,7,9
 boottrk 0
 os 2.2
end
""")
def cpm(*args,vol='boot.img'):
    fmt='bettercpm-romwbw' if rc or vol=='boot.img' else 'doc'
    subprocess.run(['cpmcp','-T','raw','-f',fmt,vol,*args],cwd=w,check=True)
shutil.copyfile(b/'disk.img',w/'boot.img')
(w/'doc.img').write_bytes(bytes([229])*(SIZE if rc else 819200))
a=json.loads((b/'full-map.json').read_text())['components']
ctrl=P/'control'/b.name
ref=json.loads((ctrl/'full-map.json').read_text())['components']
for n in ['common']+(['mms-fixed'] if k=='63' else []):
    assert a[n]==ref[n]
    start=32768+a[n]['offset']
    x,y=[(p/'disk.img').read_bytes()[start:start+a[n]['size']] for p in [b,ctrl]]
    assert x==y and hashlib.sha256(x).hexdigest()==a[n]['sha256']
    print(n,len(x),a[n]['sha256'])
    if n=='mms-fixed':
        code=module(w,'mms' if rc else 'fixed',0x5600,rc=rc)[0]
        assert x==code.ljust(512,b'Z')
        print('kernel',len(code))
print('delta',[(n,a[n]['size']-ref.get(n,dict(size=0))['size']) for n in a if n not in ref or a[n]['size']!=ref[n]['size']])
for name in ['guest','abort']:
    subprocess.run(['z80asm','-fb','-o'+name+'.com',str(P/(name+'.mac'))],cwd=w,check=True)
cpm('0:big.com','edge.bin')
assert (w/'edge.bin').stat().st_size==int(k)*1024
assert hashlib.sha256((P/'dri.com').read_bytes()).hexdigest()=='58c1bffcd07a52e37939de20ce4799be92018a28846351928f4631ecebd27a5c'
cpm('guest.com','0:whoami.com')
for prefix in ('lb','lc'):
    for tag,file in [('view','guest.com'),('stop','abort.com'),('sub',str(P/'dri.com')),('big','edge.bin')]:
        cpm(file,'0:'+prefix+tag+'.com')
    cpm('0:'+prefix+'sub.com','subcheck')
    assert (w/'subcheck').read_bytes()==(P/'dri.com').read_bytes()
for vol in ['boot.img','doc.img']:
    for user in (0,4,7):
        tag='TARGET' if user==7 and vol=='doc.img' else ('LOCAL' if user==4 and vol=='boot.img' else 'DECOY')
        for n,data in [('note.ws',' '+tag+'$'),('job.sub','ECHO '+tag+'-$1\r\nA0:WHOAMI\r\nECHO QUEUEDONE')]:
            (w/n).write_bytes((data+'\r\n\x1a').encode())
            cpm(n,str(user)+':'+n,vol=vol)
cpm('0:submit.com','native.com')
cpm('native.com','0:lbnat.com')
def script(user,n,lines):
    (w/n).write_bytes((lines.replace('|','\r\n')+'\r\n\x1a').encode())
    cpm(n,str(user)+':'+n)
script(7,'child.sub','ECHO CHILDBEGIN-$1|A0:WHOAMI|ECHO CHILDEND')
script(4,'child.sub','ECHO DECOY')
for name,handler in [('outer','lbsub'),('second','lbnat')]:
    script(4,name+'.sub','ECHO PARENTBEGIN|A0:'+handler+' CHILD NEST|ECHO PARENTEND')
script(7,'qask.sub','A0:XSUB|A0:ASK|firstanswer|secondanswer')
script(4,'tail.sub','ECHO BEFORETAIL|A0:LBSUB CHILD TAIL')
for n in ['stop','stale']:
    (w/(n+'.mac')).write_text((P/'stop.mac').read_text().replace('$$$     SUB','$$Q     SUB' if n=='stale' else '$$$     SUB'))
    subprocess.run(['z80asm','-fb','-o'+n+'.com',n+'.mac'],cwd=w,check=True)
cpm('stale.com','0:stale.com')
for name in ['config.com','ecp.com','shell.rsx']:
    cpm('0:'+name,name)
    assert (w/name).read_bytes()==(b/'files'/name).read_bytes().ljust((w/name).stat().st_size,b'\x1a') or (w/name).read_bytes().startswith((b/'files'/name).read_bytes())
for n in ['edge.bin','note.txt','zrun.zex','zrun.sub','job.zex','whoami.zex','lost.bad','brk.esc']:
    script(4,n,'test')
for n in ['pathchk.zex','other.ws','zrun.zex']:
    script(7,n,'test')
for n,cmd in [('depth','edge.bin'),('inner','b7:job.sub nest'),('broken','lost.bad')]:
    (w/(n+'.mac')).write_text((P/'nest.mac').read_text().replace("4,'NEST'",f"{len(n)},'{n.upper()}'").replace("3,'BIG'",f"{len(cmd)},'{cmd.upper()}'"))
    subprocess.run(['z80asm','-fb','-o'+str(w/(n+'.com')),str(w/(n+'.mac'))],check=True)
    cpm(n+'.com','0:'+n+'.com')
if not rc:
    # Map logical 128-byte records per the FDF. Do not infer cpmtools sector skew.
    from check_banked_large_usb import select_fdf
    fmt=select_fdf(P/'source/metadata/DISK.FDF','MMI008')
    data=bytearray([229])*fmt.image_bytes
    def place(record,block):
        start=(record//40*40+fmt.raw_record_map()[record%40])*128
        data[start:start+128]=block.ljust(128,b'\x1a')
    directory=bytearray([229])*4096
    for j,u in enumerate((0,4,7)):
        tag='TARGET' if u==7 else 'DECOY'
        for h,(nm,txt) in enumerate([('NOTE    WS ',' '+tag+'$'),('JOB     SUB','ECHO '+tag+'-$1\r\nA0:WHOAMI\r\nECHO QUEUEDONE')]):
            i=j*2+h
            directory[i*32:i*32+32]=bytes([u])+nm.encode()+bytes([0,0,0,1,i+2])+bytes(15)
            place((i+2)*16,(txt+'\r\n\x1a').encode())
    for i in range(32):place(i,directory[128*i:128*i+128])
    (w/'doc.img').write_bytes(data)
if fault:
    from fault import instrument
    instrument(w/'boot.img',int(fault[0]))
if rc:
    raw=bytearray((w/'boot.img').read_bytes());raw[4096+30]=2
    (w/'session.ide').write_bytes(ide_header(raw,2)+raw+(w/'doc.img').read_bytes())
    sim=root/'RC2014/rc2014-usb'
    command=[str(sim),'-b','-a','-f','-r',str(root/'RC2014/RCZ80_std.rom'),'-i','session.ide']
else:
    shutil.copyfile(w/'boot.img',w/'disks/drivea.dsk')
    shutil.copyfile(w/'doc.img',w/'disks/images/DOC.DSK')
    os.environ['CPMSIM_WRITABLE']='DOC.DSK'
    sim=root/'Banked-linear/cpmsim'
    command=[str(sim)]
t=Terminal(sim,w,command=command)
prompt=r'\r[A-P][0-9]+[^\r\n]*> _ \r[A-P][0-9]+[^\r\n]*> '
def test(cmd,expect='',du='A4',abort=False):
    i=len(t.data)
    print('RUN',cmd,flush=True)
    t.type_command(cmd)
    if abort:
        t.expect('ABORT NOW',180);os.write(t.master,b'\x03')
    r=t.expect(prompt,320 if rc else 8)
    chunk=t.data[i:].decode('latin1').split('\r\n',1)[-1]
    print(repr(chunk[-420:]),flush=True)
    if 'PARTIAL' in chunk or 'FAILED' in chunk:raise AssertionError(chunk)
    assert r.startswith('\r'+du) and expect in chunk and 'DECOY' not in chunk
    if cmd in ('depth','inner','broken','nest'):
        assert re.findall(r'(?:Push|Pop) [123]',chunk)==['Push 1','Push 2','Push 3','Pop 3','Pop 2','Pop 1']
        assert 'FAILED' not in chunk
    return chunk.replace('\r','')
try:
    if rc:
        t.expect(r'Boot \[H=Help\]:',100)
        time.sleep(.6);os.write(t.master,b'2');time.sleep(.3);os.write(t.master,b'\r')
    t.expect(prompt,240)
    if rc and k=='63':
        test('assign m:=md0:','MD0','A0')
        test('assign m:=','','A0')
        test('mmsinit','MMS active','A0')
    if k=='63':test('mmsfree','Free bytes','A0')
    if not rc and not fault:
        test('config /set b host mmi008','Drive changed','A0')
        test('mount b: doc.dsk','read/write','A0')
    test('config /assoc','End associations','A0')
    test('rsx load shell',du='A0')
    test('rsx list',du='A0')
    test('config /assoc ws c lbview','Association saved','A0')
    test('config /assoc sub s lbsub','Association saved','A0')
    if fault:
        test('a4:')
        i=len(t.data)
        t.type_command('a7:child.sub first')
        t.expect('R/A - Bad Sector',240 if rc else 18)
        os.write(t.master,fault[1].encode())
        result=t.expect(prompt,240 if rc else 18)
        text=t.data[i:].decode('latin1').replace('\r','')
        print(repr(text[-400:]),flush=True)
        assert result.startswith('\rA4') and text.splitlines().count('CHILDBEGIN-FIRST')==int(fault[1]=='R')
        test('a0:whoami','HERE=A4')
        test('a7:child.sub retry','CHILDBEGIN-RETRY')
        test('a0:whoami','HERE=A4')
        print('COMPLETE',flush=True)
        sys.exit(0)
    test('config /assoc','CWS LBVIEW  1','A0')
    test('config /assoc ws 0','Association saved','A0')
    test('config /assoc','CWS LBVIEW  0','A0')
    test('config /assoc ws 1','Association saved','A0')
    test('config /assoc com c lbview','CONFIG /ASSOC','A0')
    test('a4:')
    test('note.ws','HERE=A4 LOCAL SAVED')
    test('b7:note.ws','HERE=B7 TARGET SAVED')
    test('b7:job.sub hello','TARGET-HELLO')
    test('config /assoc ws b lbview','Association saved')
    test('b7:note.ws','HERE=A7 TARGET SAVED')
    test('config /assoc bin c big','Association saved')
    part=test('depth','Pop 1')
    assert ('PASS 64512 through FCFFh' if k=='63' else '62 KiB COM passed') in part
    part=test('inner','Pop 1')
    assert 'TARGET-NEST' in part and 'HERE=A4' in part and part.index('QUEUEDONE')<part.index('Pop 3')
    test('config /assoc sub s submit','Association saved')
    test('b7:job.sub native','TARGET-NATIVE')
    test('config /assoc sub s lbsub','Association saved')
    test('config /assoc txt c big','Association saved')
    test('note','AMBIGUOUS')
    test('config /assoc txt -','Association saved')
    test('config /assoc ws c big','Association saved')
    test('note','PASS' if k=='63' else 'passed')
    test('7:other.ws','PASS' if k=='63' else 'passed')
    test('config /assoc bad c absent','Association saved')
    assert '?' in test('broken','Pop 1')
    test('config /assoc esc c lbstop','Association saved')
    test('brk.esc',abort=True)
    test('config /assoc zex c big','Association saved')
    test('zrun','PASS' if k=='63' else 'passed')
    test('whoami','HERE=A4')
    test('path a7: a0:')
    test('a4:pathchk','?')
    test('pathchk','PASS' if k=='63' else 'passed')
    test('other','?')
    test('a0:stale save')
    test('b7:job.sub stale','QUEUE BUSY')
    test('a0:whoami','HERE=A4')
    test('a0:',du='A0')
    test('rsx unload shll','RSX updated','A0')
    if k=='63':test('mmsfree','Free bytes','A0')
    print('COMPLETE',flush=True)
finally:
    t.close()
    (P/(platform+k+fault+'.serial')).write_bytes(t.data)
