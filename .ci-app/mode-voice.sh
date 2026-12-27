. $D/start3.sh
T0=$(date +%s.%N); click 480 396 1; name; shot 1; hide; follow 30; back; sleep 1; shot 2; kill -0 $P && echo alive; kill $BUS
