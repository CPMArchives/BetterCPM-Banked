"""Check control maps, guest outcomes and final console lines."""
from pathlib import Path
import hashlib,json,sys

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def console(path):
    data=path.read_bytes()
    print(path,'raw SHA256',digest(path))
    assert not any(s in data for s in (b'PROBE FAILED',b'TEST FAIL',b'MMS FAIL'))
    for line in data[data.index(b'BetterCP/M Banked 1.1'):].split(b'\n'):
        line=line.rstrip(b'\r').split(b'\r')[-1].rstrip()
        if line: print(line.decode('ascii',errors='backslashreplace'))
    return data

if 'mms' in sys.argv:
    for v in ['cp','rc']:
        base=Path('mms/tools/studies')
        log=(base/(v+'.verify')).read_text()
        assert log.strip().endswith('PASS '+v+' single')
        print(log)
        data=console(Path(v+'63.done'))
        assert data.count(b'PASS 64512 through FCFFh')==4
        assert data.count(b'VERIFIED 36 POP')==8
        assert data.count(b'Both lines returned')==4
        print('PASS')
    sys.exit()

for platform in ['cpmsim','romwbw']:
    for k in [62,63]:
        name=platform+str(k)
        folder=Path(f'{platform}-{k}-build')
        control=Path('control')/folder
        a,b=[json.loads((path/'full-map.json').read_text()) for path in (control,folder)]
        assert a['memory']==b['memory'] and a['common']==b['common']==256+k*1024
        old,new=a['components'],b['components']
        assert old['common']==new['common']
        assert new['public-bdos']['size']==old['public-bdos']['size']+5
        assert new['files']['size']==old['files']['size']-199
        assert new['ccp']['size']==old['ccp']['size']==8704
        print(name,'TPA',b['common']-256,'control',digest(control/'disk.img'),'trial before shell hook',digest(folder/'disk.img'))
        for label in ['common','files','shell-line','ecp-test-core','file-workspace','ecp-test-reply']:
            part=new[label]
            print(label,hex(part['address']),part['size'],part['sha256'])
        big=b'PASS 64512 through FCFFh' if k==63 else b'62 KiB COM passed'
        for suffix,log in [('txt','test'),('history','extra'),('spans','spanlog')]:
            assert Path(name+'.'+log).read_text().strip().endswith('PASS')
            data=console(Path(name+'.'+suffix))
            if suffix=='txt':
                assert data.count(big)==6 and data.count(b'VERIFIED 36 POP')==8
                assert b'READ ERROR' in data and b'DRIVE UNAVAILABLE' in data
            if suffix=='spans':
                assert b'165 reads passed' in data and data.count(big)==1
            print('PASS')
