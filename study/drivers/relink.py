def relink(b,w,P,raw,meta):
    import subprocess,sys,json
    tools=b/('linear' if 'cpmsim' in b.name else 'rc2014')/'tools' if '63' in b.name else P.parents[1]/'tools'
    extra=''
    for name,addr,tail in [('system',0x100,0x53a),('bios',0x600,0x7f1)]:
        size=meta['components'][name]['size']
        extra+=f"""        if name=='{name}':
            assert start=={addr} and len(data)=={size}
            data=bytes.fromhex('{raw[32640+addr:32640+tail].hex()}')
"""
    (w/'changes').write_text(extra)
    subprocess.run([sys.executable,'-B',P/'second.py',tools,P/'inputs',w],check=True,stdout=subprocess.DEVNULL)
    raw[:]=(w/"complete.img").read_bytes()
    revised=json.loads((w/'new.json').read_text())
    for key in ('common','mms-fixed','leaf-engine','bridge'):
        assert revised['components'].get(key)==meta['components'].get(key)
