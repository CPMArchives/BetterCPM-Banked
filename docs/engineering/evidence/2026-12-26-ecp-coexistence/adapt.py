from pathlib import Path
p=Path('run.py')
s=p.read_text().replace("def cpm(*args):","""from shell.patch import install
install(w/'boot.img')
def cpm(*args):""").replace("cpm('off.com','1:ecp.com')","""cpm('off.com','1:ecp.com')
for n in ['ONE.RSX','GUARD.COM','PACK.COM','MENU.COM','FILES.COM','VIEW.COM','TOOLS.COM']:
    cpm(str(P/'shell'/n),'0:'+n)
(w/'join.sub').write_bytes(b'MENU\\r\\nECHO BATCHDONE\\r\\n\\x1a')
cpm('join.sub','0:join.sub')""")
s=s.replace("    test('runmax','RESOLVER>'","""    test('rsx load one','RSX updated')
    test('guard','GUARD PASS')
    test('pack','PACK PASS')
    chain=['MENU SAVED 1','FILES SAVED 2','VIEW SAVED 3','COPY REFUSED','TOOLS SAVED 4 LINE 125','RESOLVER>runmax',big,'Ab7x'*28+'Z','TOOLS VERIFIED 36 POP 3','VIEW VERIFIED 36 POP 2','FILES VERIFIED 36 POP 1','MENU VERIFIED 36 POP 0']
    test('menu',*chain,count=1)
    test('submit join;runmax',chain[0],'BATCHDONE','RESOLVER>runmax',big,*chain[1:],count=2)
    test('rsx unload xone','RSX updated')
    assert b'PROBE FAILED' not in t.data
    test('runmax','RESOLVER>'""").replace('t.expect(marker,30)','t.expect(marker,50 if platform=="romwbw" else 3)')
p.write_text(s)
