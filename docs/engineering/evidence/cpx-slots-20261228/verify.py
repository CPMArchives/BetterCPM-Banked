from pathlib import Path
import re, hashlib, json
rows={}
for m in 'flat rom cp cm cl rp rm rl'.split():
    assert ('PASS '+m) in Path(m+'.run').read_text()
    data=Path(m+'.txt').read_bytes().replace(b'\r',b'\n').decode('latin1')
    marks=re.findall(r'(?m)^(?:[QUVW][0-9]|CPX profile error|LOADED|PASS 64512 through FCFFh.*|62 KiB COM passed)$',data)
    large='LOADED' if m in ('flat','rom') else ('62 KiB COM passed' if m.endswith('l') else 'PASS 64512 through FCFFh')
    marks=[x.strip() for x in marks]
    assert marks==['Q1','Q2','U1','V1','V2','V3','CPX profile error','Q3','U2','V4','V5','U1','Q4','V6',large,'Q5','V7','Q1','V8'],(m,marks)
    if m in ('cm','rm'):assert 'MMS active' in data
    base=Path('media')/('plain' if m.endswith('p') else 'enabled')
    disk=next(Path('flat').glob('*Distribution*.dsk')) if m=='flat' else Path('work/profiles/romwbw-hbios/romwbw/build/romwbw/system.img') if m=='rom' else base/('Banked-Boot.img' if m.startswith('r') else '62/disks/drivea.dsk' if m=='cl' else 'disks/drivea.dsk')
    rows[m]=dict(source=str(disk),sha256=hashlib.sha256(disk.read_bytes()).hexdigest(),observed=marks)
print(json.dumps(rows,indent=2))
