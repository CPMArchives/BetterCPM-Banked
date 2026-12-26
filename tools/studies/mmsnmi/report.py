from pathlib import Path
assert __debug__
print('# cpmsim NMI entry traces\n')
print('Each loop completed two normal cycles. The two stop-on-entry cases per loop terminate deliberately before the vector executes. Byte pairs are in ascending memory order. Bank is decimal.\n\n~~~')
for name in ('exx','fixed'):
    p=Path(name)
    log=(p/'normal.txt').read_text().splitlines()
    assert log[-1]=='PASS boot-study-cp63' and log[2]=='size 480'
    assert log.count('big')==2
    normal=(p/'normal').read_text().splitlines()
    assert normal==[f'marker {i} wp=00' for i in [204,201,202,201,202,201,202]*2]
    forced=(p/'forced').read_text().splitlines()
    assert forced[:-2]==normal[:4]
    sp,after=('0008','0006') if name=='exx' else ('aff6','aff4')
    assert forced[-2].startswith(f'entry pc=ffb0 sp={sp} bank=256 split=9000 wp=00 iff=0 before=')
    assert forced[-2].endswith('vector=5a5a')
    if name=='exx':assert 'before=5a5a' in forced[-2]
    assert forced[-1]==f'land pc=0066 sp={after} after=b0ff'
    prot=(p/'protected').read_text().splitlines()
    assert prot[:-2]==normal[:2]+['port23 40']
    assert 'sp=b000 bank=1 split=9000 wp=c0 iff=0' in prot[-2]
    assert prot[-1]=='land pc=0066 sp=affe after='+prot[-2].split('before=')[1][:4]
    print(name,log[0],log[3],'normal',*normal,'forced',*forced,'protected',*prot,sep='\n')
print('~~~')
