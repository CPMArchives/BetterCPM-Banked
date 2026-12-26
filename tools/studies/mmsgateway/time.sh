set -eu
for profile in old new;do
 mkdir "$profile"
 cp core.mac services.mac suite.mac checkclient.mac hold.mac bench.py "$profile/"
 if [ "$profile" = old ]; then
  cp ../mmsreside/{run.py,gen.py,bridge.mac} "$profile/"
  cp ../mmscompare/size.py "$profile/"
 else
  cp run.py gen.py size.py cp.mac rc.mac gate.mac dispatch.mac pages.mac "$profile/"
 fi
 (
 cd "$profile"
 ln -s ../cpplus
 ln -s ../rcplus
 python3 bench.py
 for m in cp63 rc63;do
  python3 -B run.py "$m" study >"$m.txt" 2>&1 &
 done
 wait
 ) &
done
wait
