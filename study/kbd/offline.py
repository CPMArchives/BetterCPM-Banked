"""Validate against the IDs from an independently downloaded family index."""
import io,sys,os,json,runpy,urllib.request
from unittest.mock import patch
from pathlib import Path
records=json.loads(Path(sys.argv[1]).read_text())
assert len(records)>860 and any(r['id']=='EDR-0785' for r in records)
def public(url,timeout):
    assert url=='https://raw.githubusercontent.com/CPMArchives/BetterCPM/main/docs/engineering/decisions/register.json'
    return io.BytesIO(json.dumps(records).encode())
os.chdir(Path(__file__).resolve().parents[2])
sys.argv=['tools/decisions.py','check']
with patch.object(urllib.request,'urlopen',public):
    runpy.run_path(sys.argv[0],run_name='__main__')
