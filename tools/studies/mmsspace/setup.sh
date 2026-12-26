# Build the approved source layout in a fresh disposable studies copy.
set -eu
case "$1" in cp|dma|rc) ;; *) exit 2;; esac
layout=${2-move}
case "$layout" in move|short|pack|base) ;; *) exit 2;; esac
if [ -f layout ] && [ "$(cat layout)" != "$layout" ]; then
 echo "Use a fresh directory for a different layout" >&2
 exit 2
fi
echo "$layout" >layout
cp ../mmsmap/{adapt.py,*.mac} .
bash ../mmsmap/setup.sh "$1"
(cd "$1"; python3 ../compact.py "$1" "$layout")
