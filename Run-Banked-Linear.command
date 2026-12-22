#!/bin/sh
set -eu
cd "$(dirname "$0")/../PlatformLab/Banked-linear"
unset CPMSIM_WRITABLE
# Hold the lock across exec. An abnormal exit releases it as well.
exec python3 -c '
import fcntl, os
lock = open(".session", "a")
try:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    raise SystemExit("This Banked cpmsim lab is already running.")
os.set_inheritable(lock.fileno(), True)
os.execl("./cpmsim", "cpmsim")
'
