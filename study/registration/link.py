from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
tools,kit,out=map(Path,sys.argv[1:])
sys.path.insert(0,str(tools))
import check_banked_hbios_62k as target
stage=target.stage
linear=out.name.startswith('cpmsim')
def replace(path,old,new):
    data=path.read_text()
    assert data.count(old)==1,old
    path.write_text(data.replace(old,new))
def prepare(tree):
    stage(tree)
    src=tree/'src/banked'
    (src/'register.mac').write_text((P/'register.mac').read_text())
    replace(src/'rsx-leaf.mac','CONFIRMED:\n        LD A,(IX+0)\n        CALL PAGECRC','CONFIRMED:\n        CALL 061E8H\n        JP NZ,ERROR')
    replace(src/'rsx-package.inc','        CALL ADDSIZE','        CALL 061EBH')
    script=tree/'tools/build_banked_modules.py'
    line="        self.place('leaf-engine', 0x2000, 0x2800, image)"
    replace(script,line,line+"""
        reg,sym=self.assemble('register',0x61e8,RTCBASE=192,SIOBASE=160,CTCBASE=136,
                    **base.select(labels,'OP MATCH SERIAL SLOTS PAGECRC ENTER ADDSIZE'))
        self.place('driver-register',0x35e8,0x3700,reg)
        self.map['driver-register']['symbols']=sym
""")
target.stage=prepare
report=target.link(out,kit,usb=True,linear=linear)
(out/'new.json').write_text(json.dumps(report))
(out/'complete.img').write_bytes(target.build_disk(out,kit,usb=True,linear=linear))
