import hashlib,json,base64,zlib,sys,subprocess
from pathlib import Path
from audit import audit
e=Path('evidence')
e.mkdir(exist_ok=True)
def sha(s):return hashlib.sha256(s).hexdigest()
def pack(data):return base64.b64encode(zlib.compress(data,9)).decode()
sessions=[]
def add(name):
    data=(Path('runs')/name/'transcript.txt').read_bytes()
    assert b'/Users/' not in data
    sessions.append(f'{name} {sha(data)} {pack(data)}')
maps=[]
for p in ['cpmsim','romwbw']:
    for label in ['62','63','mms','term']:
        name=p+'-'+label+'-guard'
        f=Path(p+'-'+label+'.guard')
        report=f.read_text()
        assert report.endswith('COMPLETE\n') and '/Users/' not in report
        (e/(name+'.txt')).write_text(report)
        add(name)
        b=Path({'63':'plain','term':'term'}.get(label,'.'))/(p+'-'+('62' if label=='62' else '63')+'-build')
        raw=(b/'disk.img').read_bytes()
        meta=json.loads((b/'full-map.json').read_text())
        assert raw[:131072]==(Path('runs')/name/'boot.img').read_bytes()[:131072]
        maps.append(dict(profile=name,sha256=sha(raw),boot_128k_unchanged=True,common=hex(meta['common']),shell=meta['shell'],
            mms=meta['components'].get('mms-fixed'),vectors={hex(i):raw[32640+i:32643+i].hex() for i in [0x606,0x609,0x4c03,0x4c0f,0x6170,0x6176]},
            installed='5800+128 74A0+96 77B0+80 7EB0+80', added_common=0,added_banks=0))
    add(p+'-63-guard-edges')
    add(p+('-mms-extra' if p=='cpmsim' else '-63-extra'))
    v=p+'-term-guard-view'
    folder=Path('runs')/v
    add(v)
    rows=[f'{f.name} {pack(f.read_bytes())}' for f in sorted(folder.glob('*-*.bin'))]
    (e/(p+'-frames.txt')).write_text('\n'.join(rows)+'\n')
    for label in ['63','63-guard','63-look-boundary','term-preserve-view']:
        folder=Path('runs')/(p+'-'+label)
        if (folder/'filter.lst').exists():
            cost=subprocess.check_output([sys.executable,'-B','cost.py',str(folder)]).decode()
            (e/(p+'-'+label+'-cycles.txt')).write_text(cost)
for name in sys.argv[1:]:add(name)
(e/'maps.txt').write_text(json.dumps(maps,indent=2)+'\n')
(e/'sessions.txt').write_text('\n'.join(sessions)+'\n')
audit()
