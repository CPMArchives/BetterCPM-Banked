from pathlib import Path
p=Path('rc2014.c')
s=p.read_text()
a='return 0x78;\t/* 78 is what my actual board floats at */'
assert s.count(a)==1
p.write_text(s.replace(a,'if (addr == 0) return 0;\n\t'+a))
p=Path('vtcon_noui.c')
s=p.read_text()
a='static void vtcon_put(struct serial_device *dev, uint8_t c)\n{'
assert s.count(a)==1
p.write_text(s.replace(a,a+'''
        static FILE *capture;
        if (!capture) capture=fopen("channel-b.bin","wb");
        if (!capture || fputc(c,capture)==EOF || fflush(capture)) abort();'''))
