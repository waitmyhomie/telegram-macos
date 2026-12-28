. $D/start3.sh
T0=$(date +%s.%N); click 480 336 2; name; click 459 102 1; follow 1; hide; follow 30; back; sleep .4; shot 1; follow 2; kill -0 $P && echo alive; kill $BUS
