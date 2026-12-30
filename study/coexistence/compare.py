"""Verify matched RC2014 CTC boots. Only the test oracle may differ."""
from pathlib import Path
import sys,hashlib
if not __debug__:raise SystemExit('Enable assertions')
for size in ('62','mms'):
    stem='romwbw-'+size
    def folder(kind):return Path('runs',stem+'-'+kind+'-'+sys.argv[1])
    def read(kind,name):return (folder(kind)/name).read_bytes()
    def sha(data):return hashlib.sha256(data).hexdigest()
    chip=read('timer','ctch.rsx')
    assert chip==read('absent','ctch.rsx')
    expected=read('timer','start.com')
    assert expected[25:28]==bytes.fromhex('fe 01 c2')
    assert expected[:26]+bytes([255])+expected[27:]==read('absent','start.com')
    disk=bytearray(read('timer','boot.img'))
    assert disk.count(expected)==disk.count(chip)==1
    at=disk.index(expected)+26
    before=sha(disk)
    disk[at]=255
    assert disk==read('absent','boot.img')
    proof=f'provider {sha(chip)}\ntimer {before}\nabsent {sha(disk)}\nOnly START.COM offset 26 differs at disk byte {at}, 01 to FF.\n'
    Path('runs',sys.argv[1],stem+'-comparison.txt').write_text(proof)
