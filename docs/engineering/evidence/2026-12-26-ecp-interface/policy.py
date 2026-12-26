from pathlib import Path
def change(path,a,b):
    p=Path('source')/path
    s=p.read_text()
    assert s.count(a)==1,a
    p.write_text(s.replace(a,b))
change('src/ccp/ccp.mac','        JR C,CCP_VARFAIL\n','        JR C,CCP_VARFAIL\nECP_FINAL:\n')
change('src/banked/ecp-test-core.mac','JP CCP_DISPATCH','JP ECP_FINAL')
change('tools/build_banked.py','CCP_SNAPSHOT CCP_DISPATCH MP02','CCP_SNAPSHOT ECP_FINAL MP02')
change('tools/build_banked.py',"        self.place('ecp-test-core',","        self.cancel_state = ecp['ECP_STATE']\n        self.place('ecp-test-core',")
change('tools/build_banked.py',"self.component('console', 0x4c00, 0x4eff, includes=ccp_checks,", "self.component('console', 0x4c00, 0x4eff, includes=ccp_checks, ECP_STATE=self.cancel_state,")
change('src/banked/console.mac','        CALL NZ,CS_CANCEL','''        JR Z,KEEPECP
        XOR A
        LD (ECP_STATE),A
        CALL CS_CANCEL
KEEPECP:''')
