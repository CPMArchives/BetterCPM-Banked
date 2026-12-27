"""Check original file contents, newly created records and ordered terminal events."""
import hashlib,json,sys,re
from pathlib import Path
assert __debug__
root,out=map(Path,sys.argv[1:3])
out.mkdir(exist_ok=True)
def digest(data):
    return hashlib.sha256(data).hexdigest()
def entries(data):
    return {i:data[i:i+32] for i in range(131072,147456,32) if data[i]!=229}
def read(data,row):
    addr=131072+4096*int.from_bytes(row[16:18],'little')
    assert row[15]==1 and addr>=147456
    return data[addr:addr+128]
def check(data,original):
    a,b=entries(original),entries(data)
    for i,row in a.items():
        assert b.get(i)==row,(i,row)
        for off in range(16,32,2):
            block=int.from_bytes(row[off:off+2],'little')
            if block:
                n=131072+4096*block
                assert n+4096<=len(data) and data[n:n+4096]==original[n:n+4096]
    new=[row for i,row in b.items() if i not in a]
    extra={r[:12]:read(data,r) for r in new}
    assert len(extra)==len(new)
    return extra
def verify(platform,k):
    key=platform+k
    path,log=(root/(key+'.final')).read_text().split('\n',1)
    assert log.endswith('COMPLETE\n'),key
    w=Path(path)
    raw=(root/(key+'.serial')).read_bytes()
    for s in [b'DECOY',b'WRITER FAILED',b'PARTIAL',b'FAILED',b'TARGET-STALE',b'PDS invalid',b'Shell IO',b'SH IO',b'Association IO']:
        assert s not in raw,(key,s)
    assert raw.count(b'Push 1')==raw.count(b'Pop 1')==3
    assert raw.count(b'QUEUE BUSY')==1
    assert b'NO MATCH' not in raw
    if k=='63':
        free=b'239.25 KiB' if platform=='romwbw' else b'119.375 KiB'
        assert raw.count(b'Free      '+free)==2
    before=(w/'boot.img').read_bytes()
    doc=(w/'doc.img').read_bytes()
    if platform=='romwbw':
        disk=(w/'session.ide').read_bytes()[1024:]
        after,b=disk[:len(before)],disk[len(before):]
        new=check(b,doc)
        assert set(new)=={b'\x07SIDE    TXT'}
        side=new[b'\x07SIDE    TXT']
    else:
        after=(w/'disks/drivea.dsk').read_bytes()
        b=(w/'disks/images/DOC.DSK').read_bytes()
        assert b[192:204]==b'\x07SIDE    TXT' and b[208]==8
        assert b[:192]==doc[:192] and b[224:17408]==doc[224:17408] and b[17536:]==doc[17536:]
        side=b[17408:17536]
    extra=check(after,before)
    assert set(extra)=={b'\x04SIDE    TXT',b'\x07SIDE    TXT',b'\0ASSOC   CFG',b'\0$$Q     SUB'}
    assert extra[b'\x04SIDE    TXT'].startswith(b' LOCAL$')
    assert side.startswith(b' TARGET$') and extra[b'\x07SIDE    TXT']==side
    assert extra[b'\0$$Q     SUB']==b'\x0cECHO PARTIAL'+bytes(115)
    cfg=extra[b'\0ASSOC   CFG']
    x,y=1,179
    for v in cfg[:126]:
        x=(x+v)%256
        y=(y+x)%256
    assert cfg[126:]==bytes([x,y])
    assert [cfg[i:i+13] for i in range(0,126,14) if cfg[i]]==[b'CZEXBIG     1',b'SSUBLBSUB   1',b'CESCLBSTOP  1',b'CBADABSENT  1',b'CBINBIG     1',b'CWS BIG     1']
    (out/(key+'.log')).write_text(log)
    (out/(key+'.serial')).write_bytes(raw)
    if platform=='cpmsim':
        menu=(root/('menu'+k+'.log')).read_text()
        assert menu.endswith('COMPLETE\n')
        name=key+'-menu.serial'
        data=(root/name).read_bytes()
        assert data.count(b'Menu (number')==9 and data.count(b'ABORT NOW')==1
        assert data.count(b'PASS 64512' if k=='63' else b'62 KiB COM passed')==3
        assert b'HERE=A4' in data and b'Shell cancelled' not in data
        (out/name).write_bytes(data)
        (out/(key+'-menu.log')).write_text(menu)
        log2=(root/('cold'+k+'.log')).read_text()
        assert log2.endswith('COMPLETE\n')
        for case in ('cold','config','overlay','new','bak','full'):
            name=key+'-'+case+'.serial'
            content=(root/name).read_bytes()
            assert b'HERE=A4' in content
            if case in ('new','bak'):assert content.count(b'registry error')==1
            if case=='full':assert b'CABCBIG' in content
            if case=='overlay':assert content.count(b'Association IO')==1
            if case=='config':assert content.count(b'registry error')==3
            if case=='cold':assert content.count(b'TAIL TOO LONG')==1
            (out/name).write_bytes(content)
        (out/(key+'-cold.log')).write_text(log2)
    for fault in (('3A',) if platform=='romwbw' else ('1A','1R','2A','2R','3A','3R')):
        name=key+fault
        src,events=(root/(name+'.final')).read_text().split('\n',1)
        assert events.endswith('COMPLETE\n'),name
        serial=(root/(name+'.serial')).read_bytes()
        lines=serial.replace(b'\r',b'').splitlines()
        assert serial.count(b'R/A - Bad Sector')==1 and b'QUEUE BUSY' not in serial
        assert lines.count(b'CHILDBEGIN-FIRST')==int(fault[1]=='R')
        assert lines.count(b'CHILDBEGIN-RETRY')==1 and serial.count(b'HERE=A4')>=3
        wd=Path(src)
        initial=(wd/'boot.img').read_bytes()
        if platform=='romwbw':
            full=(wd/'session.ide').read_bytes()[1024:]
            actual,second=full[:len(initial)],full[len(initial):]
        else:
            actual=(wd/'disks/drivea.dsk').read_bytes()
            second=(wd/'disks/images/DOC.DSK').read_bytes()
        assert second==(wd/'doc.img').read_bytes()
        assert set(check(actual,initial))=={b'\0ASSOC   CFG'}
        (out/(name+'.log')).write_text(events)
        (out/(name+'.serial')).write_bytes(serial)
    build=root/(platform+'-'+k+'-build')
    meta=json.loads((build/'full-map.json').read_text())
    # Check the linked layout and the actual decoder call in the disk image.
    parts = meta['components']
    system = parts['system']
    assert system['address'] + system['size'] <= 0x540, key
    for name, address, end in (('assoc-decode',0x1798,0x17c0), ('qdispatch',0x5e8,0x600),
                               ('ecp-watch',0x580,0x5e8), ('ecp-observe',0x7c4,0x7e2), ('shell-reader',0x11b8,0x1200),
                               ('ecp-deny',0x7e2,0x7f3), ('ecp-charge',0x41eb,0x4200),
                               ('ecp-messages',0x5861,0x5880), ('path-bridge',0x1b00,0x1c00),
                               ('shell-overlay',0x1c00,0x1e00), ('assoc-overlay',0x3700,0x3900)):
        part = parts[name]
        assert part['address'] == address and 0 < part['size'] <= end-address, (key,name)
    # Static gaps in these regions become live after MMS installation.
    for name in ('ecp-observe','ecp-deny','ecp-charge','ecp-messages','assoc-decode','qdispatch'):
        row = parts[name]
        start = row['address']
        for lo, hi in ((0x12d8,0x1300), (0x13e8,0x1400), (0x1718,0x1798)):
            assert start >= hi or start + row['size'] <= lo, (key,name)
    reply = parts['ecp-reply']
    start = 32768 + reply['offset']
    code = (build/'disk.img').read_bytes()[start:start+reply['size']]
    assert digest(code) == reply['sha256'] and code.count(bytes.fromhex('cd9817')) == 1, key
    return dict(profile=key,commands=log.count('RUN '),tpa=meta['common']-256,
        boot=digest((build/'disk.img').read_bytes()),initial=digest(before),final=digest(after),
        second=digest(b),serial=digest(raw),registry=digest(cfg),config=digest((w/'config.com').read_bytes()),
        resolver=digest((w/'ecp.com').read_bytes()),components={n:r for n,r in meta['components'].items()
        if n in ('mms-fixed','common','shell-reader','shell-overlay','assoc-overlay','assoc-decode','astub','qdispatch','ecp-watch','ecp-observe','ecp-charge',
                 'ecp-deny','ecp-messages','system','launch','path-bridge')})
if __name__=='__main__':
    results=[]
    for p in ('cpmsim','romwbw'):
        for k in ('63','62'):
            results.append(verify(p,k))
            print('Verified',p,k)
    (out/'profiles.json').write_text(json.dumps(results,indent=2)+'\n')
