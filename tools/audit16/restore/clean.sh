set -eu
lab=$1
sed -i '' '/#include "cpmsim_stack_trace.h"/d; /bc_before();/d; /bc_after();/d' "$lab/z80core/simz80.c"
rm -f "$lab/cpmsim/srcsim/simz80.o" "$lab/cpmsim/cpmsim"
make -C "$lab/cpmsim/srcsim" -j4 all SIM="$lab/cpmsim/cpmsim" > "$lab/rebuild.log"
