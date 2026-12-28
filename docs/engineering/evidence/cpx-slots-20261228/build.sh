set -e
export PYTHONDONTWRITEBYTECODE=1
if [ "$1" = bank ];then
python3 tools/build_banked_13.py "$INPUTS" media "$LAB/RC2014/RCZ80_std.rom"
elif [ "$1" = rom ];then
python3 standard/tools/build_romwbw.py --work work
else
PYTHONPATH=standard/tools python3 - <<'PY'
from build_distribution import *
p=PROFILES['cpmsim-fullram']
prepare_profile(Path("work").resolve(),p.target,source_identity(p),p)
PY
export BETTERCPM_BUILD_CONTEXT="$PWD/work/profiles/cpmsim-fullram/z80pack/build/profile/context.json"
python3 work/profiles/cpmsim-fullram/z80pack/tools/build_checked_distribution.py --output flat --simulator "$STD_SIM"
fi
