from pathlib import Path
import shutil
p=Path('source/src/banked/files.mac')
s=p.read_text()
anchor='; UB_ENTRY returns status'
assert s.count(anchor)==1
p.write_text(s.replace(anchor,'; UB_ENTRY returns through the existing pin helper.\n        CALL 0580H\n; Status'))
shutil.copy(Path(__file__).with_name('watch.mac'),p.with_name('watch.mac'))
p=Path('source/tools/build_banked.py')
s=p.read_text()
a="        self.component('observe',"
assert s.count(a)==1
p.write_text(s.replace(a,"""        assert ub['FILEEND']<=0x4840
        self.component('watch',0x580,0x600,EXPECTED=context['EXPECTED'],
                       **select(ub,'FUNC ACTIVE UB_USERNO UB_DRIVE'))
"""+a))
