from pathlib import Path
src=Path('ecp.mac').read_text()
src=src.replace('        LD DE,MARK','''        LD DE,2
        LD C,238
        CALL 5
        LD A,H
        CP 1
        JP NZ,FAIL
        LD A,L
        PUSH AF
        RRCA
        RRCA
        RRCA
        RRCA
        CALL HEX
        POP AF
        CALL HEX
        LD DE,MARK''')
src=src.replace("        CP 'T'",'''        LD DE,ONE
        CP 'A'
        JP Z,SEND
        LD DE,TWO
        CP 'B'
        JP Z,SEND
        LD DE,THREE
        CP 'C'
        JP Z,SEND
        LD DE,FOUR
        CP 'F'
        JP Z,SEND
        LD DE,OKAY
        CP 'P'
        JP Z,SEND
        CP 'T' ''')
src=src.replace('MARK:   DB',"""HEX:    AND 15
        ADD A,90H
        DAA
        ADC A,40H
        DAA
        LD E,A
        LD C,2
        JP 5
ONE:    DB 9,'SUBMIT D1'
TWO:    DB 9,'SUBMIT D2'
THREE:  DB 9,'SUBMIT D3'
FOUR:   DB 11,'SUBMIT MANY'
OKAY:   DB 7,'ECHO OK'
MARK:   DB""".replace('90H','090H'))
Path('probe.mac').write_text(src)
s=Path('run.py').read_text().replace("['ecp','on','off','dma']","['probe','on','off','dma']").replace("cpm(name+'.com','0:'+name+'.com')","""cpm(name+'.com','0:'+('ecp' if name=='probe' else name)+'.com')
cpm('0:submit.com','old.com')
stock=(P/'stock.com').read_bytes()
assert (w/'old.com').read_bytes()[:3419]==stock[:3419]
cpm('old.com','0:legacy.com')
subprocess.run(['cpmrm','-T','raw','-f','bettercpm-romwbw','boot.img','0:submit.com'],cwd=w,check=True)
cpm(str(P/'aware.com'),'0:submit.com')
for key,lines in [('d1',['BRAVO']),('d2',['CHARLIE']),('d3',['ECHO PASTLIMIT']),('many',['PING']*5+['ECHO PASTLIMIT']),('two',['PING','PING','ECHO DONE'])]:
    (w/key).write_bytes(('\\r\\n'.join(lines)+'\\r\\n\\x1a').encode())
    cpm(key,'0:'+key+'.sub')""")
s=s[:s.index("    test('ver /v',ver)")]+"""    test('ver /v',ver)
    test('on','CONTROL OK')
    test('ping','03RESOLVER>ping','OK',count=1)
    test('ping;ping','03RESOLVER>ping','42RESOLVER>ping',count=2)
    test('alpha','03RESOLVER>alpha','D2RESOLVER>BRAVO','E1RESOLVER>CHARLIE','Script depth',count=3)
    test('flood','03RESOLVER>flood','D2RESOLVER>PING','D1RESOLVER>PING','D0RESOLVER>PING','ECP budget',count=4)
    test('submit two;ping','D3RESOLVER>PING','D2RESOLVER>PING','DONE','41RESOLVER>ping',count=3)
    test('legacy many','C3RESOLVER>PING','C0RESOLVER>PING','ECP budget',count=4)
    test('ping','03RESOLVER>ping',count=1)
    test('rsx load one','RSX updated')
    test('menu','TOOLS SAVED 4 LINE 125','83RESOLVER>runmax',big,'MENU VERIFIED 36 POP 0',count=1)
    test('rsx unload xone','RSX updated')
    test('wide','A'*121+'Z',count=1)
    test('runmax','03RESOLVER>runmax',big,count=1)
    test('ver /v',ver)
    assert b'PASTLIMIT' not in t.data and b'PROBE FAILED' not in t.data
    print('PASS',flush=True)
"""+s[s.index('finally:'):]
Path('trial.py').write_text(s)
