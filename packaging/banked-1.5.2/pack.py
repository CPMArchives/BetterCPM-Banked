"""Assemble six unpublished maintenance candidates from verified 1.5.1 templates.

TEMPLATES COMPOSED ROM OUTPUT SOURCE_REV. No tags, uploads or device writes.
Historical 1.5 packaging remains unchanged. Only matching qualified images are used.
"""
import hashlib,json,re,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from build_banked_candidate import archive,manifest
from build_banked_slices import export
from check_banked_cpx import DISKDEFS,SIZE,ide_header
from ccp15.dual import pair
TYPES=('cpmsim','Slices','Slices-MMS','Standalone','Standalone-MMS','SDK')
TEMPLATE_MANIFEST='f4b74cde24935f013370c33a7062fb4405567e5fe902169490db6647939fd798'
from banked_version import VERSION

def sha(b):return hashlib.sha256(b).hexdigest()

def read_zip(path):
 with ZipFile(path) as z:
  prefix=path.stem+'/'
  assert len(z.namelist())==len(set(z.namelist()))
  assert all(n.startswith(prefix) and '..' not in Path(n).parts for n in z.namelist())
  return {n[len(prefix):]:z.read(n) for n in z.namelist() if not n.endswith('/')}

def _assemble(templates,composed,firmware,dest,revision):
 if not __debug__:raise SystemExit('Enable Python assertions')
 assert re.fullmatch(r'[0-9a-f]{40}',revision)
 assert sha((templates/'SHA256SUMS').read_bytes())==TEMPLATE_MANIFEST
 checks={n:h for h,n in (s.split() for s in (templates/'SHA256SUMS').read_text().splitlines())}
 assert set(checks)=={f'BetterCPM-Banked-1.5.1-{n}.zip' for n in TYPES}
 for n,h in checks.items():assert sha((templates/n).read_bytes())==h,n
 qualified=json.loads((ROOT/f'packaging/banked-{VERSION}/qualified-images.json').read_text())
 images={r['profile']+'/'+r['image']:r['sha256'] for r in qualified}
 assert len(images)==20 and {str(p.relative_to(composed)) for p in composed.glob('*/*/*.img')}==set(images)
 for n,h in images.items():
  data=(composed/n).read_bytes()
  assert sha(data)==h,n
  platform='cpmsim' if 'cpmsim' in n else 'RomWBW'
  assert f'BetterCP/M Banked {VERSION} {platform}'.encode() in data,n
  if n.endswith('/complete.img'):
   assert f'Banked {VERSION}   A0: system'.encode() in data,n
   assert f'Banked {VERSION} Memory map'.encode() in data,n
   assert f'Banked {VERSION} - '.encode() in data,n
  assert not set(re.findall(rb'Banked ([0-9]+(?:\.[0-9]+)+)',data))-{VERSION.encode()},n
 assert not dest.exists(),'Use a fresh output directory'
 dest.mkdir(parents=True)
 provenance={'version':VERSION,'source_revision':revision,'template_manifest':TEMPLATE_MANIFEST,
             'composed_images':images,'stock_rom_sha256':sha(firmware.read_bytes()),'status':'Unpublished candidate'}
 common={'RELEASE.md':(ROOT/f'docs/releases/BANKED-{VERSION}.md').read_bytes(),
         'SOURCE.txt':f'BetterCP/M Banked {VERSION}\nhttps://github.com/CPMArchives/BetterCPM-Banked/commit/{revision}\nBased on released banked-v1.5.1; no 1.6 guest code.\n'.encode(),
         'image-provenance.json':(json.dumps(provenance,indent=2)+'\n').encode()}
 with TemporaryDirectory() as td:
  w=Path(td)
  def profiles(machine):
   files={}
   for mode,k,label in [('base',62,'62-basic'),('plain',63,'63-plain'),('base',63,'63-basic'),('tc',63,'63-tcap')]:
    source=composed/mode/f'{machine}-{k}';folder=f'drivers/{label}/'
    for img in sorted(source.glob('*.img')):
     key=folder+('' if img.name=='complete.img' else 'providers/')+img.name
     data=img.read_bytes();files[key]=data
     if machine=='romwbw' and img.name!='complete.img':files[key[:-4]+'.ide']=ide_header(data)+data
    names=[('drivers.img','DVR.COM'),('drivers.img','PORT.RSX')] if machine=='cpmsim' else [('drivers.img','DVR.COM'),('drivers.img','CTCH.RSX'),('drivers.img','TIME.RSX'),('sio.img','SIOB.RSX')]
    if machine=='cpmsim' and k==63:names.append(('drivers.img','TIME.RSX'))
    with TemporaryDirectory() as local:
     t=Path(local);(t/'diskdefs').write_text(DISKDEFS)
     for origin,name in names:
      subprocess.run(['cpmcp','-T','raw','-f','bettercpm-romwbw',str(source/origin),'0:'+name,name],cwd=t,check=True)
      files[folder+'providers/'+name.lower()]=(t/name).read_bytes()
   return files
  profile_files={m:profiles(m) for m in ('cpmsim','romwbw')}
  romsets={}
  for suffix,mode in [('', 'plain'),('-MMS','tc')]:
   template=templates/f'BetterCPM-Banked-1.5.1-Standalone{suffix}.zip'
   old=read_zip(template)['Banked-Boot.img'];assert len(old)==16*SIZE
   first=bytearray(pair(composed,mode,firmware.read_bytes()))
   assert first[4096+30]==1 and old[4096+30]==16
   first[4096+30]=16
   boot=bytes(first)+old[SIZE:]
   assert boot[SIZE:]==old[SIZE:],'Preserve every non-system standalone slice'
   folder=w/('mms' if suffix else 'ordinary');folder.mkdir();(folder/'Banked-Boot.img').write_bytes(boot)
   export(folder)
   with ZipFile(folder/'BetterCPM-Banked-Slice-Preview.zip') as z:
    slices={n:z.read(n) for n in z.namelist() if n not in ('README.txt','SHA256SUMS')}
   budget={'version':VERSION,'low_profile':'base/romwbw-62/complete.img','high_profile':f'{mode}/romwbw-63/complete.img',
           'low_tpa':62*1024,'high_tpa':63*1024,'resident_mms_high':506 if suffix else 0,
           'bank0_diagnostic_free':35,'largest_diagnostic_span':18,
           'input_buffer':{'start':0x245c,'end_exclusive':0x255d,'bytes':257},
           'active_reader':{'start':0x298a,'bytes':128},'staging_reader':{'start':0x2a0a,'bytes':128},
           'slice_loader':json.loads((folder/'loader-budget.json').read_text())}
   romsets[suffix]=(boot,slices,(json.dumps(budget,indent=2)+'\n').encode())
  for name in TYPES:
   files=read_zip(templates/f'BetterCPM-Banked-1.5.1-{name}.zip')
   if name!='SDK':files={k:v for k,v in files.items() if not k.startswith('drivers/')}
   files.update(common)
   for key in ('CCP.md','CCP-PROGRAMMING.md','README.md','README.txt','INSTALL.txt','DRIVERS.md','drivers/README.md','ccp/README.md'):
    if key in files:
     files[key]=files[key].replace(b'1.5.1',VERSION.encode('ascii'))
   if name=='SDK':
    files['ccp/mini.mac']=(ROOT/'tools/ccp15/mini.mac').read_bytes()
    files['drivers/README.md']=files['drivers/README.md'].replace(b'1.5 distribution templates',b'1.5.1 distribution templates')
   else:
    machine='cpmsim' if name=='cpmsim' else 'romwbw';files.update(profile_files[machine])
    if machine=='cpmsim':
     for label,mode,k in [('62','base',62),('63','plain',63),('mms','tc',63)]:
      files[f'factory/{label}/drivea.dsk']=(composed/mode/f'cpmsim-{k}/complete.img').read_bytes()
    else:
     boot,slices,budget=romsets['-MMS' if name.endswith('-MMS') else ''];files['memory-budget.json']=budget
     if name.startswith('Standalone'):files['Banked-Boot.img']=boot
     else:files.update(slices)
   archive(dest,name,files,VERSION)
 (dest/'SHA256SUMS').write_bytes(manifest({p.name:p.read_bytes() for p in dest.glob('*.zip')}))
 (dest/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')

def package(templates,composed,firmware,dest,revision):
 if not __debug__:raise SystemExit('Enable Python assertions')
 actual=subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip()
 assert actual==revision,'Source revision must equal the checked-out commit'
 assert not subprocess.check_output(['git','-C',str(ROOT),'status','--porcelain']),'Commit source inputs before assembling packages'
 assert not dest.exists(),'Use a fresh output directory'
 dest.parent.mkdir(parents=True,exist_ok=True)
 with TemporaryDirectory(prefix='.banked151-',dir=dest.parent) as td:
  staged=Path(td)/'candidate'
  _assemble(templates,composed,firmware,staged,revision)
  staged.rename(dest)

if __name__=='__main__':package(*(Path(s).resolve() for s in sys.argv[1:5]),sys.argv[5])
