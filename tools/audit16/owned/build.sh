set -eu
lab=$1
cp "${2:-trace.h}" "$lab/z80core/cpmsim_stack_trace.h"
touch "$lab/z80core/simz80.c"
rm -f "$lab/cpmsim/srcsim/simz80.o" "$lab/cpmsim/cpmsim"
make -C "$lab/cpmsim/srcsim" -j4 all SIM="$lab/cpmsim/cpmsim" > "$lab/rebuild.log"
