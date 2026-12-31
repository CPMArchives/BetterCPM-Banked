"""Ordinary candidate-package qualification. Argument: qualification workspace."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys,shutil,json
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'tools'))
from check_banked_slices import exercise
from check_banked_combo import original_os
out=root/'slice-tests-15025239';out.mkdir(exist_ok=True)
for suffix in ('','-MMS'):
 kit=root/'unpacked-15025239'/f'BetterCPM-Banked-1.5.1-Slices{suffix}'
 lab=out/('lab'+suffix);lab.mkdir(exist_ok=True)
 for n in ('rc2014-usb','RCZ80_std.rom','diskdefs'):(lab/n).symlink_to(root/'package-lab'/n)
 for kind in ('hd512','hd1k'):
  (lab/(kind+'_banked.img')).symlink_to(kit/(kind+'_banked.img'))
  installed=root/'browser-tests-15025239'/(kind+suffix)/(kind+'-installed.img')
  print('START',kind,suffix,flush=True)
  with TemporaryDirectory(dir=out) as td:
   w=Path(td)
   try:exercise(w,lab,kind,6,lab/'diskdefs',installed)
   finally:
    if (w/'transcript.txt').exists():shutil.copyfile(w/'transcript.txt',out/(kind+suffix+'.terminal'))
  with (out/'results.jsonl').open('a') as f:f.write(json.dumps(dict(format=kind,edition=suffix or 'ordinary',high_low_config_pip_surroundings='PASS'))+'\n')
print('ALL SLICES PASSED',flush=True)
