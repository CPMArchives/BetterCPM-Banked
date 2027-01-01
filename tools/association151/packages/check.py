"""Require every completed release-package campaign, binding all results to images.

Argument: qualification workspace. Refuses missing/duplicate/non-passing cases.
This is evidence validation, not independent runtime observation.
"""
from pathlib import Path
import sys,json,hashlib,subprocess,re,zipfile
import target as cfg
if not __debug__:raise SystemExit('Enable Python assertions')
root=Path(sys.argv[1]).resolve();repo=Path(__file__).resolve().parents[3]
def rows(p):return [json.loads(s) for s in p.read_text().splitlines()]
def exact(records,keys,expected,status=False):
 got=[tuple(r[k] for k in keys) for r in records]
 assert len(got)==len(expected) and set(got)==expected,(keys,got,expected)
 if status:assert all(r.get('status')=='PASS' for r in records),records
evidence=repo/f'docs/releases/evidence/banked-{cfg.version}'
sources=evidence/('source-sha256.json' if cfg.current else 'independent/source-sha256.json')
candidate=root/('verified' if cfg.current else 'candidate'+cfg.suffix)
kits=root/('packages' if cfg.current else 'unpacked'+cfg.suffix)
for name,digest in json.loads(sources.read_text()).items():
 assert hashlib.sha256((repo/name).read_bytes()).hexdigest()==digest,name
native=[json.loads(p.read_text()) for p in (root/f'native-parallel{cfg.suffix}').glob('*.json')]
expected={(f'{kind}{suffix}-{host}-'+('upgrade' if up else 'fresh'),) for kind in ('hd512','hd1k') for suffix in ('','-MMS') for host in ('stock','62','63') for up in (False,True)}
exact(native,['case'],expected,status=True)
standalone=rows(root/f'standalone-tests{cfg.suffix}/results.jsonl')
exact(standalone,['case'],{(e+'-'+k,) for e in ('ordinary','mms') for k in ('62','63')},status=True)
assert all(r['non_system_slices']=='unchanged' for r in standalone)
slices=rows(root/f'slice-tests{cfg.suffix}/results.jsonl')
expected={(kind,edition) for kind in ('hd512','hd1k') for edition in ('ordinary','-MMS')}
exact(slices,['format','edition'],expected)
assert all(r['high_low_config_pip_surroundings']=='PASS' for r in slices)
browser=rows(root/f'browser-tests{cfg.suffix}/results.jsonl')
exact(browser,['format','edition'],expected,status=True)
assert all(r['placements']==[6,7] and r['network']=='blocked' for r in browser)
shell=rows(root/'shell-validation.jsonl')
profiles={f'{mode}/{machine}-{k}' for machine in ('cpmsim','romwbw') for mode,k in [('base',62),('base',63),('plain',63),('tc',63)]}
exact(shell,['profile','count'],{(p,n) for p in profiles for n in (0,8,255)})
qualified=json.loads((repo/f'packaging/banked-{cfg.version}/qualified-images.json').read_text())
images={r['profile']+'/'+r['image']:r['sha256'] for r in qualified}
for r in shell:
 assert r['image_sha256']==images[r['profile']+'/drivers.img']
 assert r['input_content']=='checked' and r['application_canary']=='unchanged'
 assert r['return_location']=='A4' and r['queued_command']=='ECHO SHELLCHECK'
launcher=json.loads((root/f'launcher-tests{cfg.suffix}-v4/results.json').read_text())
for field in ('fresh_runtime_build','restart_preserves_working_disk','factories_unchanged','existing_63_default_preserved'):assert launcher[field] is True,field
for field in ('reader_install_transform_default','create_write_ordinary_image','session_lock'):assert launcher[field]=='PASS',field
assert re.search(rb'\r+\nREADERCHECK\r+\n',(root/f'launcher-tests{cfg.suffix}-v4/63-3.terminal').read_bytes())
for machine in ('cpmsim','romwbw'):
 profiles=['factory-mms','factory-63','factory-62' if machine=='cpmsim' else '62-basic','63-tcap']
 expected_groups={
  'native-cpmsim' if machine=='cpmsim' else 'matrix-romwbw':[(p,m,8) for p in profiles for m in ('c','direct')],
  'overlay-'+machine:[('factory-mms','c',0),('factory-mms','c',2)]+([('factory-mms','c',8),('factory-mms','c',255)] if machine=='cpmsim' else [(p,'c',255) for p in profiles])+[('factory-mms','b',8),('factory-mms','s',8),('factory-mms','direct',255)],
  'ansi-'+machine:[('63-tcap','c',255)],
  'neighbors-'+machine:[(p,'c',255) for p in profiles],
  'warm-'+machine:([('factory-mms','c',0)] if machine=='cpmsim' else [])+[(p,'c',255) for p in profiles],
  'repeated-'+machine:[(p,'c',8) for p in profiles],
  'cancel-'+machine:[(p,'c',8) for p in profiles],
  'cross-'+machine:[('factory-mms','c',255),('factory-mms','b',255),(profiles[2],'c',255)]}
 for group,cases in expected_groups.items():
  exact(rows(root/'input-fixed'/(group+'.jsonl')),['profile','mode','size'],{(p+'/'+machine,m,n) for p,m,n in cases})
mapping={'factory-mms':('base',63),'factory-63':('plain',63),'factory-62':('base',62),'62-basic':('base',62),'63-tcap':('tc',63)}
for p in (root/'input-fixed').glob('*.jsonl'):
 for row in rows(p):
  if p.stem.startswith('queues-'):
   machine='cpmsim' if p.stem=='queues-cp' else 'romwbw'
   assert row['image']==images[f'base/{machine}-63/drivers.img']
  else:
   label,machine=row['profile'].split('/');mode,k=mapping[label]
   assert row['sha256']==images[f'{mode}/{machine}-{k}/drivers.img']
   image=root/'input-fixed/matrix'/row['profile']/'drivers.img'
   assert image.is_file() and hashlib.sha256(image.read_bytes()).hexdigest()==row['sha256']
input_result=json.loads(subprocess.check_output([sys.executable,'-B',str(repo/'tools/association151/check.py'),str(root/'input-fixed')],text=True))
assert input_result['input_runs']==73 and input_result['queue_cases']==8
reg_media=root/'regression-fixed/composed'
assert {str(p.relative_to(reg_media)) for p in reg_media.glob('*/*/*.img')}==set(images)
for name,digest in images.items():assert hashlib.sha256((reg_media/name).read_bytes()).hexdigest()==digest,name
for machine in ('cpmsim','romwbw'):
 for mode,k in [('base',62),('base',63),('plain',63),('tc',63)]:
  tree=root/'regression-fixed/profiles'/(mode+'-out')/f'{machine}-{k}'/'tree'
  assert 'LINEBUF EQU 0245CH' in (tree/'src/banked/console.mac').read_text()
  assert 'PENDING=0x255d' in (tree/'tools/banked_shells.py').read_text()
  assert 'JP 02560H' in (tree/'src/banked/session.inc').read_text()
log=(root/'regression-fixed.log').read_text();assert log.rstrip().endswith('REGRESSION COMPLETE')
reg=[]
for mode,machine,k in [('base',m,k) for m in ('cpmsim','romwbw') for k in (62,63)]+[(p,m,63) for p in ('plain','tc') for m in ('cpmsim','romwbw')]:
 cases=['main','drivers']
 if mode=='base' and k==63:cases+=['startup','session','swap','interrupted','rollback','stacks','boundary','integration','fallback','limits']
 if mode=='tc':cases+=['integration']
 for name in cases:
  p=root/'regression-fixed'/f'{mode}-{machine}-{k}-{name}.log';text=p.read_text();last=text.splitlines()[-1]
  assert 'Traceback' not in text
  bound=re.search(r'^(?:source|image) ([0-9a-f]{64})(?: |$)',text,re.M)
  assert bound and bound.group(1)==images[f'{mode}/{machine}-{k}/drivers.img'],p.name
  assert last=='DRIVERS VERIFIED' if name=='drivers' else 'PASS' in last
  reg.append(dict(case=p.stem,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
assert len(reg)==38
invocations=json.loads((root/'regression-fixed/invocations.json').read_text())
exact(invocations,['case'],{(r['case'],) for r in reg},status=True)
manifest=(candidate/'SHA256SUMS').read_bytes()
assert manifest==(evidence/'package-SHA256SUMS').read_bytes()
checks=dict((n,h) for h,n in (line.split() for line in manifest.decode().splitlines()))
assert set(checks)=={f'BetterCPM-Banked-{cfg.version}-{n}.zip' for n in ('SDK','cpmsim','Slices','Slices-MMS','Standalone','Standalone-MMS')}
if not cfg.current:
 independent={r['archive']:r['sha256'] for r in json.loads((evidence/'independent/package-audit.json').read_text())}
 assert checks==independent
provenance=json.loads((candidate/'provenance.json').read_text())
assert provenance==json.loads((evidence/'package-provenance.json').read_text())
assert provenance['source_revision']==cfg.revision and provenance['composed_images']==images
unpacked=set()
for n,h in checks.items():
 archive=candidate/n
 assert hashlib.sha256(archive.read_bytes()).hexdigest()==h
 with zipfile.ZipFile(archive) as z:
  for name in z.namelist():
   if not name.endswith('/'):
    assert (kits/name).read_bytes()==z.read(name),name
    unpacked.add(name)
assert {str(p.relative_to(kits)) for p in (kits).rglob('*') if p.is_file()}==unpacked
result=dict(source_revision=cfg.revision,native_cases=24,standalone_cases=4,slice_cases=4,browser_cases=4,browser_placements=8,shell_cases=24,input=input_result,retained_regressions=reg,launcher_sdk=launcher,status='PASS')
if cfg.current:
 from identity import audit
 result["identity"]=audit(root,images,cfg.revision)
print(json.dumps(result,indent=2))
