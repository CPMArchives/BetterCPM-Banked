import sys,json
from pathlib import Path
kind,k,tools,out=sys.argv[1:]
out=Path(out); W=Path(__file__).resolve().parent
sys.path.insert(0,tools)
from check_banked_hbios_62k import link,build_disk
kit=W/'inputs'
report=link(out,kit,usb=True,linear=kind=='cpmsim')
assert report['common']-256==int(k)*1024
(out/'full-map.json').write_text(json.dumps(report,indent=2))
disk=build_disk(out,kit,usb=True,linear=kind=='cpmsim')
(out/'disk.img').write_bytes(disk)
print('BUILD PASS',kind,k,report['common']-256)
