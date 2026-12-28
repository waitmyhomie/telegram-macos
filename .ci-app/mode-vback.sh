. $D/start3.sh
T0=$(date +%s.%N); click 480 396 1; name; hide; sleep 4; follow .3; back
for i in 1 2 3 4 5 6; do sleep .1; say shot $i; shot $i; done; get; say end; kill -0 $P && echo alive; kill $BUS
