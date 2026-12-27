import sys
from pathlib import Path
tools,kit,out=map(Path,sys.argv[1:])
sys.path.insert(0,str(tools))
import check_banked_hbios_62k as target
stage=target.stage
def prepare(tree):
    stage(tree)
    script=tree/'tools/build_banked.py'
    mark="        self.store(name, start - 128, data, limit - start)"
    text=script.read_text()
    assert text.count(mark)==1
    script.write_text(text.replace(mark,(out/'changes').read_text()+mark))
target.stage=prepare
import json
report=target.link(out,kit,usb=True,linear='cpmsim' in out.name)
(out/'new.json').write_text(json.dumps(report))
(out/'complete.img').write_bytes(target.build_disk(out,kit,usb=True,linear='cpmsim' in out.name))
