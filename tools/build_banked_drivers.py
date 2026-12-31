from pathlib import Path
import sys,json,os
if not __debug__:raise SystemExit("Driver image builds require assertions")
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'src/banked/drivers'
if len(sys.argv)!=4 or sys.argv[1] not in ('cpmsim-62','cpmsim-63','romwbw-62','romwbw-63'):
    raise SystemExit('usage: build_banked_drivers.py {cpmsim,romwbw}-{62,63} KIT OUTPUT')
profile=sys.argv[1]
experiment=os.environ.get('BCPM_CCP15')=='1'
plain=experiment and os.environ.get('BCPM_CCP15_PLAIN')=='1'
if plain and not profile.endswith('-63'):
    raise ValueError('Plain trial requires 63K')
kit,out=map(lambda x:Path(x).resolve(),sys.argv[2:])
if ROOT in out.parents or out==ROOT:raise SystemExit("Use a fresh output directory outside the checkout")
if not (ROOT/'src/banked/monitor-get.inc').is_file():
    raise SystemExit("Corrected monitor required. Use study/device-io/build.sh on the earlier branch.")
out.mkdir(parents=True)
tools=ROOT/'tools'
if profile.endswith('-63'):
    import build_banked_tpa
    tools=build_banked_tpa.stage(out,'linear' if profile.startswith('cpmsim') else 'rc2014',mms=not plain)
    # The target imports the staged modules. Drop the original builder imports.
    for name,mod in list(sys.modules.items()):
        if getattr(mod,'__file__',None) and ROOT/'tools' in Path(mod.__file__).resolve().parents:
            if name!='__main__':sys.modules.pop(name,None)
sys.path.insert(0,str(tools))
import check_banked_hbios_62k as target
stage=target.stage
linear=profile.startswith('cpmsim')
def replace(path,old,new):
    data=path.read_text()
    assert data.count(old)==1,old
    path.write_text(data.replace(old,new))
def prepare(tree):
    stage(tree)
    src=tree/'src/banked'
    # TCAP already installs both the validator and its call site.
    if 'CALL 061B0H' in (src/'rsx-leaf.mac').read_text():
        verify=(src/'verify.mac').read_text()
        assert verify.endswith((src/'tcap/names.inc').read_text())
        assert verify.count('DS 061B0H-$,0') == 1
        assert (src/'rsx-leaf.mac').read_text().count(
            'CHECKFILE:\n        CALL 061B0H\n        RET NZ\n        LD DE,MAGIC\n        CALL MATCH') == 1
    else:
        replace(src/'verify.mac','        END\n',(src/'tcap/names.inc').read_text())
        replace(src/'rsx-leaf.mac','CHECKFILE:\n        LD HL,IMAGE\n        LD DE,MAGIC\n        LD B,6','CHECKFILE:\n        CALL 061B0H\n        RET NZ\n        LD DE,MAGIC\n        NOP')
    # USB profiles use 512-byte physical sectors. Share the raw record
    # reader's scratch. No buffered write survives a synchronous operation.
    replace(src.parent/'platform/z80pack/recordio.inc','LD      HL,LY_BUF+512','LD      HL,07C00H')
    (src/'register.mac').write_text((P/'register.mac').read_text())
    replace(src/'rsx-leaf.mac','CONFIRMED:\n        LD A,(IX+0)\n        CALL PAGECRC','CONFIRMED:\n        CALL 061E8H\n        JP NZ,ERROR')
    replace(src/'rsx-package.inc','        CALL ADDSIZE','        CALL 061EBH')
    for name in ('policy','printer','gateway','names'):
        (src/(name+'.mac')).write_text((P/(name+'.mac')).read_text())
    (src/'guard.mac').write_text((P/'guard.mac').read_text())
    replace(src/'names.mac','        END\n',"""FLAGPTR:
        PUSH BC
        CALL ORDINAL
        LD H,026H
        ADD A,0F5H
        LD L,A
        POP BC
        RET
        END
""")
    replace(src/'policy.mac','        CP 081H','        CP 080H\n        JP Z,06983H\n        CP 081H')
    replace(src/'printer.mac','PRINT:  LD A,(PRINTER)','PRINT:  LD A,D\n        LD (KINDIO),A\n        LD A,(PRINTER)')
    replace(src/'printer.mac','        END\n','KINDIO: DB 0\n        END\n')
    replace(src/'policy.mac','        END\n','FLAGS:  DS 7,0\n        END\n')
    for prefix in ['REMOVE: ', '        ']:
        replace(src/'rsx-leaf.mac', '\n'+prefix+'CALL IDLE','\n'+prefix+'CALL 02484H')
    replace(src/'policy.mac','        CP 10','        CP 16\n        JP NC,INJECT\n        CP 10')
    replace(src/'rsx-leaf.mac','DIRECT: LD A,(SERIAL)','DIRECT: JP 02660H')
    replace(src/'character-devices.mac','BIND:   LD A,E','BIND:   LD A,D\n        CP 090H\n        JP Z,01898H\n        CP 091H\n        JP Z,01898H\n        LD A,E')
    replace(src/'device-list.inc','        JP Z,MH_OUT','        JP Z,MH_OUT\n        CP 080H\n        JP Z,0FD7H')
    for name in ('transport','control','waiter','budget','legacy','menu','preflight','replay','fifo','rawread','rawkey','question','full','queued','queuekey'):
        (src/(name+'.mac')).write_text((P/(name+'.mac')).read_text())
    replace(tree/'tools/build_banked_integration.py','        LD A,(0003H)\n        AND 0C0H\n        CP 080H\n        LD A,0\n        RET Z\n        DEC A\n        RET','        JP 018F3H')
    replace(src/'warm-return.inc','        LD A,(UB_STACK)','        CALL REPLAY_INPUT')
    replace(src/'warm-return.inc','; Owner: recovery', 'REPLAY_INPUT EQU 00F84H\n; Owner: recovery')
    bios=src.parent/'bios/bios.mac'
    assert bios.read_text().count('        CALL MC_CALL')==2
    bios.write_text(bios.read_text().replace('        CALL MC_CALL','        CALL 0F64H'))
    replace(bios,'        LD (BIO_LAST),A\n        XOR A\n        JR MC_CALL','        LD (BIO_LAST),A\n        JP 0F6FH')
    target_script=tree/'tools/build_banked.py'
    mark="        self.place('files', 0x4600, 0x4900, code[:ub['FILEEND']-0x4600])"
    replace(target_script,mark,mark+"""
        self.component('transport',0xf64,0xf84)
        self.component('preflight',0xfd7,0xfe3)
        self.component('replay',0xf84,0xfa3,STACK=ub['UB_STACK'])
        self.component('fifo',0x1077,0x1080)
        menu=self.component('menu',0xe00,0xe70)
        question=self.component('question',0xf24,0xf64,DRAIN=menu['DRAIN'])
        self.component('rawread',0xfc2,0xfd7,TAKE=menu['TAKE'])
        self.component('rawkey',0xfa3,0xfc2,SUFFIX=question['SUFFIX'])
        self.component('queuekey',0x5f34,0x5f40,DRAIN=menu['DRAIN'])
        self.component('queued',0xfe3,0xfed)
        assert question['NEXT']==0xf30
        self.component('full',0x5ff3,0x6000)
        self.component('legacy',0xeca,0xf24,ACTIVE=0x18f1,MODE=0x18ed,WRITE=0xe70,BEGIN=0xe7c,MENU=0x18b8,UB_LISTE=ub['UB_LISTE'],ABORT=g.get('ABORT',0x7d8))
""")
    script=tree/'tools/build_banked_modules.py'
    replace(script, "            self.leaf.update(base.select(labels, 'OPENED GRANT XGRANT RESTART'))", "            self.leaf.update(base.select(labels, 'OPENED GRANT XGRANT RESTART'))\n            self.component('gateway',0x17c0,0x17f4,ROUTEX=labels['ROUTEX'],GET=links['GET'])")
    line="        self.place('leaf-engine', 0x2000, 0x2800, image)"
    replace(script,line,line+"""
        _,tmpc=self.assemble('control',0x1898,BEGIN=1,WRITE=1)
        budget,bs=self.assemble('budget',0xfed,MODE=tmpc['MODE'],COUNT=tmpc['COUNT'])
        self.place('budget',0xfed,0xfff,budget)
        waiter,ws=self.assemble('waiter',0xe70,**base.select(bs,'LIMIT'),**base.select(tmpc,'MODE LAST COUNT ACTIVE BYTE TICK'))
        ctrl,cs=self.assemble('control',0x1898,**base.select(ws,'BEGIN WRITE'))
        assert (cs['MODE'],cs['ACTIVE'],ws['BEGIN'])==(0x18ed,0x18f1,0xe7c),(cs,ws)
        self.place('waiter',0xe70,0xec9,waiter)
        self.place('control',0x1898,0x1900,ctrl)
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
        assert nn['ROWS']==tmp['ROWS'] and pl['FLAGS']==0x26f6
        self.place('aliases',0x3460,0x3500,names)
        guard,gs=self.assemble('guard',0x2484,FIND=pp['FIND'],FLAGPTR=nn['FLAGPTR'],**base.select(labels,'IDLE ERROR SCAN ADVANCE'),**base.select(pl,'MARK PRINTER ALIAS QUERY RESULT'))
        assert gs['INJECT']==trial['INJECT']
        self.place('guard',0x3184,0x3200,guard)
        self.map['guard']['core_size']=gs['INJECT']-0x2484
        self.map['printer']['kindio']=pp['KINDIO']
        self.map['policy']['unit']=nn['UNIT']
""")
if not linear:
    import build_banked_slices as slices
    original_io=slices.usb_io
    def driver_io(source):
        # EmulatorKit maps SIO overrun to INT_ERR. WR0 reset-external
        # clears that latch without draining RX. ACIA never sets bit 3.
        marker='        EI\n        CALL 0FFF0H'
        io=original_io(source)
        assert io.count(marker)==1
        assert io.count('XOR 0EH')==1
        return io.replace('XOR 0EH','XOR 07CH').replace(marker,'''        IN A,(080H)
        AND 8
        JR Z,ENABLE
        LD A,010H
        OUT (080H),A
ENABLE: EI
        CALL 0FFF0H''')
    slices.usb_io=driver_io
if linear:
    import build_banked_linear as linear_builder
    adapt = linear_builder.adapter
    def refresh(name, source):
        result = adapt(name, source)
        if name == 'io' and profile.endswith('-63'):
            assert result.count('RECORD: PUSH BC') == 1
            result = result.replace('RECORD: PUSH BC','RECORD: CALL 08340H\n        PUSH BC')
        return result
    linear_builder.adapter=refresh
    if profile.endswith('-63'):
        # Only the private 63K linear adapter retains clean sector data.
        replace(tools.parent/'src/banked/cpmsim/linear-private.mac','        CP 0EH','        CP 07CH')
if experiment:
    from ccp15.repack import repack
    original_prepare=prepare
    def prepare(tree):
        original_prepare(tree)
        repack(tree)
target.stage=prepare
report=target.link(out,kit,usb=True,linear=linear)
(out/'new.json').write_text(json.dumps(report))
(out/'complete.img').write_bytes(target.build_disk(out,kit,usb=True,linear=linear))
# Refuse a changed medium before packaging. ZR_STAGE must select 7C00h
# for all USB sector reads and writes (size code 2), including 3740 media.
bios=report['components']['bios']
start=32768+bios['offset']
code=(out/'complete.img').read_bytes()[start:start+bios['size']]
if code.count(bytes.fromhex('fe0321000cd021007cc93e02c9')) != 1:
    raise ValueError('Recheck BIOS staging and physical sector size')
reader=(out/'io.mac').read_text()
if 'LD DE,07C00H' not in reader or 'LD BC,07C00H' not in reader:
    raise ValueError('Raw record reader scratch changed')
if linear and profile.endswith('-63'):
    private=(out/'linear-private.mac').read_text()
    if ('RECORD: CALL 08340H' not in reader or 'CP 07CH' not in private
            or 'DS 08340H-$' not in private or 'FLUSH:  PUSH AF' not in private):
        raise ValueError('Linear cache invalidation changed')
if not linear and not all(x in reader for x in
                          ('LD (CVALID),A','LD A,(UNIT)','CP C','JR Z,CSEEK','XOR 07CH')):
    raise ValueError('HBIOS clean sector cache changed')
from banked_driver_media import publish
publish(out,profile,report,plain=plain)
