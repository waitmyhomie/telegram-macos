. $D/start3.sh
T0=$(date +%s.%N); click 480 336 1; name; click 1079 102 1.5; click 794 459 .7; shot 1; xdotool key Escape; sleep .5; hide; follow 38; back; sleep .4; shot 2; kill -0 $P && echo alive; kill $BUS
