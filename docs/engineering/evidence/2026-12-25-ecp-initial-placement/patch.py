from pathlib import Path
def replace(p,a,b):
    p=Path(p)
    s=p.read_text()
    assert s.count(a)==1,(p,a,s.count(a))
    p.write_text(s.replace(a,b))
def main():
    p='src/ccp/ccp.mac'
    replace(p,'CCP_LOOP:                               ; prompt for and dispatch next command\n        CALL CCP_SNAPSHOT','CCP_LOOP:                               ; prompt for and dispatch next command\n        CALL ECP_RESUME')
    replace(p,'        CALL    CCP_LOPEN\n        JP      Z,CCP_LFAIL','        CALL    CCP_LOPEN\n        JP      Z,ECP_MISS')
    replace(p,'CCP_MTCR:\n        XOR     A\n        LD      (DE),A','CCP_MTCR:\n        CALL ECP_TERM')
    p='tools/build_banked_commands.py'
    replace(p,'links = dict(CCPBASE=BASE, BCSTDISK=base.position(base.STARTUP), RAWREAD=0x1180, SKIPCMD=base.SKIP_CMD)','links = dict(CCPBASE=BASE, BCSTDISK=base.position(base.STARTUP), RAWREAD=0x1180, SKIPCMD=base.SKIP_CMD, ECP_MISS=0x5f34, ECP_RESUME=0x5f37, ECP_TERM=0x5f3a)')
    replace(p,'        self.used = len(code)','        self.ecp_symbols = dict(labels)\n        self.used = len(code)')
    p='tools/build_banked.py'
    replace(p,'        worker = self.worker()\n        guard =', '''        worker = self.worker()
        self.ecp_build(g)
        guard =''')
    replace(p,'    def system(self, g, ub, abi, split, reader, install_id, bios, mapper):', '''    def ecp_build(self, g):
        links = select(self.ecp_symbols, 'CCP_LFAIL CCP_LURST CCP_LOP CCP_FCB CCP_LUACT CCP_QLEN CCP_CMDLEN CCP_RAW CCP_DATA CCP_LEOF CCP_SNAPSHOT CCP_DISPATCH MP02 LY_PATH PATHMAX CCP_COUNT')
        core, ecp = self.assemble('ecp-test-core', 0x5f34, **links)
        self.place('ecp-test-core', 0x5f34, 0x6000, core)
        reply, _ = self.assemble('ecp-test-reply', 0x6d95, **select(ecp, 'ECP_STATE ECP_ENABLE'), **select(links, 'CCP_COUNT CCP_DATA'), **select(g, 'GET WINDOW'))
        self.place('ecp-test-reply', 0x6d95, 0x6df4, reply)
        print('ECP measured core/reply/CCP linked bytes', len(core), len(reply), self.used, flush=True)

    def system(self, g, ub, abi, split, reader, install_id, bios, mapper):''')
    p='src/banked/public-bdos.mac'
    replace(p,'        CP 181\n        JP Z,DRIVEQUERY','        CP 238\n        JP Z,06D95H\n        CP 181\n        JP Z,DRIVEQUERY')
if __name__=='__main__': main()
