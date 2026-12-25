from pathlib import Path
p=Path('run.py')
s=p.read_text().replace(' p,q,r=build_clients(w,rc,tag)',""" p,q,_=build_clients(w,rc,tag)
 from guest import make
 r=make(w,os.environ['MODE'])""")
s=s.replace("  run('mmspages','MMS PASS')","  run('mmspages','SWITCH PASS')").replace("  print('PASS',tag","  run('big','PASS 64512')\n  print('PASS',tag")
p.write_text(s+"  shutil.copyfile(w/'dma',tag+'.dma')\n")
