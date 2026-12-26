set -eu
mkdir irqbin
cp mmspause/{build.py,probe.c} irqbin/
sed -i "s/phase%2?16/phase%2?(phase==181?16:128)/;s/'A'+nrx++/'A'+(nrx++%16)/" irqbin/probe.c
sed -i '/if(id==186)/i\ if(id==191){\n#ifdef PROBE_CP\n fprintf(logio,"map%u %u\\n",selbnk,SP);\n#else\n fprintf(logio,"map%u %u\\n",bankreg[0],cpu_z80.R1.wr.SP);\n#endif\n }' irqbin/probe.c
sed 's|dir=$PWD/mmspause|dir=$PWD/irqbin|; /mkdir "\$1"/d' mmspause/make.sh | bash -se -- irqbin
