set -eu
case "$1" in
 cp) set -- "$MEDIA/plain/disks/drivea.dsk" "$LAB/Banked-linear/cpmsim" ;;
 cm) set -- "$MEDIA/enabled/disks/drivea.dsk" "$LAB/Banked-linear/cpmsim" ;;
 cl) set -- "$MEDIA/enabled/62/disks/drivea.dsk" "$LAB/Banked-linear/cpmsim" --tpa 62 ;;
 r*) mode=$1
     variant=enabled
     if [ "$mode" = rp ]; then variant=plain; fi
     set -- "$MEDIA/$variant/Banked-Boot.img" "$LAB/RC2014/rc2014-usb" --rom "$LAB/RC2014/RCZ80_std.rom" --dual
     if [ "$mode" = rm ]; then set -- "$@" --mms; fi
     if [ "$mode" = rl ]; then set -- "$@" --tpa 62; fi ;;
 *) exit 2 ;;
esac
python3 -B tools/check_banked_cpx.py "$@" --hide
