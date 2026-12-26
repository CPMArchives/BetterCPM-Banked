from pathlib import Path
p=Path('build.py')
s=p.read_text()
i=s.index('for p in sorted')
p.write_text(s[:i]+"""
for name in ['MISS','REFUSE','STAGE','HALFLINE','EXTRA','FREE','RECOVER']:
    start()
    lookup('FR')
    if name in ['EXTRA','FREE']:
        mgmt(3 if name=='EXTRA' else 4)
    elif name=='RECOVER':
        op(133,0)
        mgmt(4)
    else:
        mgmt(3)
        op(129,0)
        if name=='STAGE':
            put(bytes(4))
        else:
            put(record('NOSHELL' if name=='MISS' else 'REFUSE',1))
            op(130,1)
            if name=='HALFLINE':op(193,65)
    say(name+' OK')
    finish(name)
    if name=='REFUSE':
        p=Path('REFUSE.mac')
        p.write_text(p.read_text().replace('ORG 100H', 'ORG 100H\\n        LD A,(80H)\\n        OR A\\n        JR Z,FRESH\\n        LD DE,NOTE\\n        LD C,9\\n        CALL 5\\n        JP 0\\nNOTE: DB '+repr('NO CLAIM')+',13,10,36\\nFRESH:'))
        assemble(name,'REFUSE.COM')
"""+s[i:])
p=Path('run.py')
s=p.read_text().replace("'PACK.COM']","'PACK.COM','MISS.COM','REFUSE.COM','STAGE.COM','HALFLINE.COM','EXTRA.COM','FREE.COM','RECOVER.COM']")
s=s[:s.index('    suite=')]+"""    suite=[ver,('rsx load one',['RSX updated']),('miss',['MISS OK']),('empty',['EMPTY PASS']),
           ('rsx unload xone',['RSX rejected']),('recover',['RECOVER OK']),('rsx unload xone',['RSX updated'])]
    for fault in ['miss','refuse','stage','halfline']:
        suite.extend([('rsx load one',['RSX updated']),('extra',['EXTRA OK']),
            (fault,[fault.upper()+' OK']+(['NO CLAIM'] if fault=='refuse' else [])),
            ('empty',['EMPTY PASS'] if fault !='halfline' else ['PROBE FAILED EMPTY','NO CLAIM']),
            ('rsx unload xone',['RSX rejected']),('recover',['RECOVER OK']),
            ('empty',['EMPTY PASS']),('rsx unload xone',['RSX rejected']),
            ('free',['FREE OK']),('rsx unload xone',['RSX updated'])])
    suite.extend([('rsx load one',['RSX updated']),('menu',chain),('rsx unload xone',['RSX updated']),(big,[bigmark]),ver])
"""+s[s.index('    for cmd,markers'):]
s=s[:s.index("    assert b'PROBE")]+"""    assert t.data.count(b'PROBE FAILED')==1
    assert t.data.count(b'NO CLAIM')==2
    assert t.data.count(b'RSX rejected')==9
    assert t.data.count(b'VERIFIED 36 POP')==3
"""+s[s.index("    print('PASS'"):]
p.write_text(s)
