import json,re,hashlib
from pathlib import Path
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
for target in ['cpmsim','romwbw']:
    for k in [62,63]:
        name=target+str(k)
        folder=Path(f'{target}-{k}-build')
        baseline=Path('control')/folder
        a,b=[json.loads((path/'full-map.json').read_text()) for path in (baseline,folder)]
        assert a['memory']==b['memory']
        assert a['common']==b['common']==256+k*1024
        old,new=a['components'],b['components']
        assert old['common']==new['common']
        assert new['public-bdos']['size']==old['public-bdos']['size']+5
        assert new['ccp']['size']==old['ccp']['size']==8704
        print(name,'TPA',b['common']-256,'common unchanged',new['common']['size'],new['common']['sha256'])
        for label in ['ecp-test-core','ecp-test-reply']:
            part=new[label]
            print(label,hex(part['address']),part['size'],part['sha256'])
        print('control',digest(baseline/'disk.img'),'trial',digest(folder/'disk.img'))
        for suffix,log in [('txt','test'),('history','extra')]:
            assert Path(name+'.'+log).read_text().strip().endswith('PASS')
            path=Path(name+'.'+suffix)
            data=path.read_bytes()
            print(suffix,'raw SHA256',digest(path))
            if suffix=='txt':
                assert data.count(b'PASS 64512 through FCFFh' if k==63 else b'62 KiB COM passed')==3
                assert b'READ ERROR' in data and b'DRIVE UNAVAILABLE' in data
            # Keep final lines, dropping incremental editor redraws.
            for line in data[data.index(b'BetterCP/M Banked 1.1'):].split(b'\n'):
                line=line.rstrip(b'\r').split(b'\r')[-1].rstrip()
                if line: print(line.decode('ascii',errors='backslashreplace'))
            print('PASS')
