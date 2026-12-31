"""Collect checked evidence without host paths or generated disk images.

INPUT_RUNS REGRESSION LAYOUT_JSON VERSION_BINDING OUTPUT.
"""
import sys,json,hashlib,re,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('Enable Python assertions')
inputs,regression,layout,binding,out=map(Path,sys.argv[1:])
subprocess.run([sys.executable,'-B','tools/association151/check.py',inputs],check=True)
logs=sorted(regression.glob('*.log'))
assert len(logs)==38,len(logs)
# Each invocation is separately checked by regress.py. Require its terminal
# success marker too, so incomplete/cut-off artifacts cannot be collected.
for log in logs:
 text=log.read_text()
 assert 'Traceback' not in text,log
 last=text.strip().splitlines()[-1]
 if log.name.endswith('-drivers.log'):assert last=='DRIVERS VERIFIED',(log,last)
 else:assert re.match(r'^(?:[A-Z]+ )?PASS ',last),(log,last)
images=json.loads(layout.read_text());assert len(images)==20
versions=json.loads(binding.read_text());assert len(versions)==20
out.mkdir(parents=True,exist_ok=True)
(out/'regression').mkdir(exist_ok=True)
(out/'.gitattributes').write_text('* -text\nqueues-*/*.terminal binary\n')
def clean(text):
 text=re.sub(r'/Users/[^\r\n\'\"]*?BetterCPM \(Banked\)', 'WORKSPACE',text)
 text=re.sub(r'/(?:private/)?tmp/[^\s\'\"<>]+','TEMP',text)
 assert '/Users/' not in text and '/private/' not in text and '/var/folders/' not in text
 return text
for src in inputs.glob('*.jsonl'):(out/src.name).write_text(clean(src.read_text()))
for src in logs:(out/'regression'/src.name).write_text(clean(src.read_text()))
for folder in ('queues-cp','queues-rc'):
 (out/folder).mkdir(exist_ok=True)
 files=list((inputs/folder).glob('*.terminal'))+list((inputs/folder).glob('*.directory'))
 assert len(files)==8,(folder,len(files))
 for src in files:(out/folder/src.name).write_bytes(clean(src.read_bytes().decode('latin1')).encode('latin1'))
(out/'layout.json').write_text(layout.read_text())
(out/'version-binding.json').write_text(binding.read_text())
manifest={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'}
(out/'SHA256SUMS').write_text(''.join(f'{v}  {k}\n' for k,v in manifest.items()))
print(json.dumps(dict(composed_images=len(images),regression_cases=len(logs),evidence_files=len(manifest)),sort_keys=True))
