from pathlib import Path
import hashlib,json
for target in ['cpmsim','romwbw']:
    for k in (62,63):
        n=target+str(k)
        folder=f'{target}-{k}-build'
        a,b=[json.loads((p/folder/'full-map.json').read_text()) for p in (Path('.'),Path('policy'))]
        assert a['memory']==b['memory'] and a['common']==b['common']==k*1024+256
        assert a['components']['common']==b['components']['common']
        print(n,'TPA',k*1024)
        pair=[]
        for p,report in zip([Path('.'),Path('policy')],[a,b]):
            disk=(p/folder/'disk.img').read_bytes()
            print(p,'linked disk before shell fixtures',hashlib.sha256(disk).hexdigest(),'console',report['components']['console']['size'])
            log=(p/(n+'.audit')).read_text()
            pair.append(log)
            assert log.count('SECOND REFUSED')==3 and log.count('HIT!')==8
            assert 'LEFT;ECHO RIGHT' in log and 'QUEUED' in log
            assert 'ENDSTREAM' not in log.split('submit stop')[1].split('gogo')[0]
            assert 'BETA\nHIT!' in log and 'ECHO ENDSTREAM\nENDSTREAM' in log
            assert 'FAILED!' not in log
            print(log)
        assert 'HIT!\nSHOULDSTOP\n' in pair[0]
        assert pair[0].replace('\nEXPANDED\n','\n?\n').replace('\nALIASED\n','\n?\n').replace('\nSHOULDSTOP\n','\n')==pair[1]
        assert 'SHOULDSTOP' not in pair[1]
        data=Path('policy',n+'.txt').read_bytes()
        assert Path('policy',n+'.quick').read_text().strip().endswith('PASS')
        assert data.count(b'PASS 64512 through FCFFh' if k==63 else b'62 KiB COM passed')==2
        assert data.count(b'VERIFIED 36 POP')==4
        print('Regression SHA256',hashlib.sha256(data).hexdigest())
        for line in data[data.index(b'BetterCP/M Banked 1.1'):].split(b'\n'):
            line=line.rstrip(b'\r').split(b'\r')[-1].rstrip()
            if line:print(line.decode('ascii',errors='backslashreplace'))
        print('PASS')
