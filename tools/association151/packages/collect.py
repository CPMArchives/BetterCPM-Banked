"""Collect completed qualification evidence. WORKSPACE EVIDENCE_DEST.

Requires check.py success first. Omits disk images, local paths and build trees.
"""
from pathlib import Path
import sys,json,subprocess,hashlib,io,tarfile,gzip,shutil,re
from tempfile import TemporaryDirectory
import target as cfg
if not __debug__:raise SystemExit('Enable Python assertions')
def collect(root,dest):
 summary=subprocess.check_output([sys.executable,'-B',str(Path(__file__).with_name('check.py')),str(root)])
 json.loads(summary)
 dest.mkdir(parents=True,exist_ok=True)
 (dest/'qualification-summary.json').write_bytes(summary)
 for src,name in [('regression-fixed/invocations.json','regression-invocations.json'),('shell-validation.jsonl','shell.jsonl'),(f'browser-tests{cfg.suffix}/results.jsonl','browser.jsonl'),(f'standalone-tests{cfg.suffix}/results.jsonl','standalone.jsonl'),(f'slice-tests{cfg.suffix}/results.jsonl','slices.jsonl'),(f'launcher-tests{cfg.suffix}-v4/results.json','launcher-sdk.json')]:
  shutil.copyfile(root/src,dest/name)
 if cfg.current:
  for src in ('preview/media.json','preview/browser.json','live.log'):
   shutil.copyfile(root/src,dest/('live-'+Path(src).name if src.startswith('preview/') else src))
 input_dir=dest/'corrected-input';input_dir.mkdir(exist_ok=True)
 for p in (root/'input-fixed').glob('*.jsonl'):shutil.copyfile(p,input_dir/p.name)
 records=[json.loads(p.read_text()) for p in (root/f'native-parallel{cfg.suffix}').glob('*.json')]
 (dest/'native.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in sorted(records,key=lambda r:r['case'])))
 logs={}
 for folder in (f'native-parallel{cfg.suffix}',f'standalone-tests{cfg.suffix}',f'slice-tests{cfg.suffix}',f'launcher-tests{cfg.suffix}-v4','shell-validation','input-fixed','regression-fixed'):
  for pattern in ('*.log','*.terminal'):
   for p in (root/folder).rglob(pattern):
    name=str(p.relative_to(root));raw=p.read_bytes()
    safe=raw.replace(str(root).encode(),b'<qualification>').replace(str(root.parent).encode(),b'<workspace>')
    safe=re.sub(rb'/(?:private/)?tmp/[^\s\"\']+',b'<temporary-path>',safe)
    safe=re.sub(rb'/(?:private/)?var/folders/[^\s\"\']+',b'<temporary-path>',safe)
    assert not re.search(rb'/(?:Users|home|Volumes|tmp|(?:private/)?var/folders|private/tmp)/',safe),name
    logs[name]=(raw,safe)
 index=[dict(path=n,original_sha256=hashlib.sha256(raw).hexdigest(),retained_sha256=hashlib.sha256(safe).hexdigest(),bytes=len(safe),paths_redacted=raw!=safe) for n,(raw,safe) in sorted(logs.items())]
 (dest/'log-index.json').write_text(json.dumps(index,indent=2)+'\n')
 buffer=io.BytesIO()
 with tarfile.open(fileobj=buffer,mode='w') as tar:
  for name,(_,data) in sorted(logs.items()):
   info=tarfile.TarInfo(name);info.size=len(data);info.mtime=0;info.mode=0o644;tar.addfile(info,io.BytesIO(data))
 with (dest/'runtime-logs.tar.gz').open('wb') as f:
  with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0) as out:out.write(buffer.getvalue())
 for p in dest.rglob('*'):
  if p.is_file() and p.name!='runtime-logs.tar.gz':
   assert not re.search(rb'/(?:Users|home|Volumes|tmp|(?:private/)?var/folders|private/tmp)/',p.read_bytes()),p.name
 print('Collected',len(records),'native cases and',len(logs),'logs')

root=Path(sys.argv[1]).resolve();target=Path(sys.argv[2]).resolve()
assert not target.exists(),'Use a fresh evidence output directory'
target.parent.mkdir(parents=True,exist_ok=True)
with TemporaryDirectory(prefix='.qualification-',dir=target.parent) as td:
 staged=Path(td)/'evidence'
 collect(root,staged)
 staged.rename(target)
