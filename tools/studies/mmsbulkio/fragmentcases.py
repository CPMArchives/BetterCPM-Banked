from pathlib import Path as P
def script():
 s=(P(__file__).resolve().parent.parent/'mmscounts/cases.py').read_text()
 s=s.replace(' emit(0,n=size)',''' emit(0,n=49280)
 emit(254)
 emit(0,n=384)
 emit(4,n=384,v=201)
 emit(254)
 emit(1)
 emit(0,n=size)''',1)
 s=s.split(' size=1048576')[0]+''' emit(254)
 emit(2,n=384,v=201)
 emit(1)
 emit(255)
 return '\\n'.join(rows)
'''
 ns={}
 exec(s,ns)
 return ns['table']()
