set -eu
pair() {
    python3 -B run.py "$sim" "$image" "$@"
}
sim=$1
image=$2
pair 4c03 ffff ff00 6c70 6c71
(KEY=R pair 4c03 6c70 6c71)
for vector in 4c03 4c0f; do
    pair "$vector" 4c5b 4c61 4c64 4c69 4c70 4c73 4c83 4c86
done
(ABSENT=1 pair 4c0f 4c64 4c83)
(REPEAT=1 pair 4c03 4c64)
for entry in 1f93 1fb2; do
    ENTRY="$entry" pair 4c0f ffff 4c61 4c64 4c70 4c73
done
