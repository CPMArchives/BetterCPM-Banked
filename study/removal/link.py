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
    replace(src/'verify.mac','        END\n',(src/'tcap/names.inc').read_text())
    replace(src/'rsx-leaf.mac','CHECKFILE:\n        LD HL,IMAGE\n        LD DE,MAGIC\n        LD B,6','CHECKFILE:\n        CALL 061B0H\n        RET NZ\n        LD DE,MAGIC\n        NOP')
    (src/'register.mac').write_text((P.parent/'binding/register.mac').read_text())
    replace(src/'rsx-leaf.mac','CONFIRMED:\n        LD A,(IX+0)\n        CALL PAGECRC','CONFIRMED:\n        CALL 061E8H\n        JP NZ,ERROR')
    replace(src/'rsx-package.inc','        CALL ADDSIZE','        CALL 061EBH')
    for name in ('policy','printer','gateway','names'):
        (src/(name+'.mac')).write_text((P.parent/'binding'/(name+'.mac')).read_text())
    (src/'guard.mac').write_text((P/'guard.mac').read_text())
    replace(src/'names.mac','        END\n',"""FLAGPTR:
        PUSH BC
        CALL ORDINAL
        LD H,026H
        ADD A,0F0H
        LD L,A
        POP BC
        RET
        END
""")
    replace(src/'policy.mac','        END\n','FLAGS:  DS 7,0\n        END\n')
    for prefix in ['REMOVE: ', '        ']:
        replace(src/'rsx-leaf.mac', '\n'+prefix+'CALL IDLE','\n'+prefix+'CALL 02484H')
    replace(src/'policy.mac','        CP 10','        CP 16\n        JP NC,INJECT\n        CP 10')
    replace(src/'rsx-leaf.mac','DIRECT: LD A,(SERIAL)','DIRECT: JP 02660H')
    replace(src/'character-devices.mac','BIND:   LD A,E','BIND:   LD A,D\n        CP 090H\n        JP Z,0523H\n        LD A,E')
    replace(src/'device-list.inc','        JP Z,MH_OUT','        JP Z,MH_OUT\n        CP 080H\n        JP Z,0518H')
    script=tree/'tools/build_banked_modules.py'
    replace(script, "            self.leaf.update(base.select(labels, 'OPENED GRANT XGRANT RESTART'))", "            self.leaf.update(base.select(labels, 'OPENED GRANT XGRANT RESTART'))\n            self.component('gateway',0x510,0x540,ROUTEX=labels['ROUTEX'],GET=links['GET'])")
    line="        self.place('leaf-engine', 0x2000, 0x2800, image)"
    replace(script,line,line+"""
        reg,sym=self.assemble('register',0x61e8,RTCBASE=192,SIOBASE=160,CTCBASE=136,
                    **base.select(labels,'OP MATCH SERIAL SLOTS PAGECRC ENTER ADDSIZE'))
        self.place('driver-register',0x35e8,0x3700,reg)
        self.map['driver-register']['symbols']=sym
        _,tmp=self.assemble('names',0x6060,WINDOW=g['WINDOW'],ORDINAL=1,ERROR=1,MATCH=1,FIND=1,RESULT=1,SELECT=1,ALIAS=1)
        _,trial=self.assemble('guard',0x2484,IDLE=1,MARK=1,PRINTER=1,ALIAS=1,FIND=1,QUERY=1,FLAGPTR=1,ERROR=1,SCAN=1,ADVANCE=1,RESULT=1)
        policy,pl=self.assemble('policy',0x2660,INJECT=trial['INJECT'],ROWS=tmp['ROWS'],**base.select(labels,'DIRECT SCAN ADVANCE SERIAL ERROR'))
        self.place('policy',0x3360,0x3400,policy)
        self.map['policy']['printer']=pl['PRINTER']
        pr,pp=self.assemble('printer',0x6980,UNIT=tmp['UNIT'],**base.select(pl,'MARK PRINTER RESULT ALIAS'),**base.select(labels,'DIRECT SCAN ADVANCE ERROR ORDINAL'))
        self.place('printer',0x3d80,0x3e00,pr)
        names,nn=self.assemble('names',0x6060,WINDOW=g['WINDOW'],**base.select(labels,'ERROR MATCH ORDINAL'),**base.select(pl,'RESULT ALIAS'),**base.select(pp,'FIND SELECT'))
        assert nn['ROWS']==tmp['ROWS'] and pl['FLAGS']==0x26f1
        self.place('aliases',0x3460,0x3500,names)
        guard,gs=self.assemble('guard',0x2484,FIND=pp['FIND'],FLAGPTR=nn['FLAGPTR'],**base.select(labels,'IDLE ERROR SCAN ADVANCE'),**base.select(pl,'MARK PRINTER ALIAS QUERY RESULT'))
        assert gs['INJECT']==trial['INJECT']
        self.place('guard',0x3184,0x3200,guard)
        self.map['guard']['core_size']=gs['INJECT']-0x2484
        self.map['policy']['unit']=nn['UNIT']
""")
target.stage=prepare
report=target.link(out,kit,usb=True,linear=linear)
(out/'new.json').write_text(json.dumps(report))
(out/'complete.img').write_bytes(target.build_disk(out,kit,usb=True,linear=linear))
