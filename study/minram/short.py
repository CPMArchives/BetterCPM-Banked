from pathlib import Path
p=Path('short/rc2014.c')
s=p.read_text()
for op,ret in [('read','0xff'),('write','')]:
 pos=s.index('if (trace & TRACE_MEM)',s.index('mem_'+op+'0(uint16_t'))
 s=s[:pos]+'''static int pages;
        if (!pages) pages=atoi(getenv("PAGES"));
        if (bankreg[bank] >= pages) {
            static int seen;
            if (!seen++) fprintf(stderr, "missing page %u %s\\n",bankreg[bank],"'''+op+'''");
            return '''+ret+''';
        }
        '''+s[pos:]
p.write_text(s)
