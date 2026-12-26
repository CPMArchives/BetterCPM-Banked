from pathlib import Path as P
root=P(__file__).resolve().parent
src=(root.parent/'mmspause/build.py').read_text().replace('probe.c','timer.c')
exec(compile(src,'build.py','exec'))
p=P('runtime/cpmsim/srcsim/simio.c')
p.write_text(p.read_text().replace('void lab_event(unsigned long long now){','void lab_event(unsigned long long now){\n sample_mask(now,IFF!=3);',1))
p=P('build-usb.sh')
p.write_text(p.read_text().replace('root = Path(sys.argv[1])',"""root = Path(sys.argv[1])
z=root/'libz80/z80.c'
z.write_text(z.read_text().replace('if (ctx->nmi_req)', 'extern void sample_rc(unsigned,int); sample_rc(ctx->tstates,!ctx->IFF1 || ctx->defer_int); if (ctx->nmi_req)',1))"""))
