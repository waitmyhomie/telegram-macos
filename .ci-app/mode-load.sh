SEED=seed-long; . $D/start3.sh
click 480 336 3; name; get; shot 1; hide; sleep 32; python3 $D/snap.py $P 14; get; back; sleep 1; shot 2; get; kill -0 $P && echo alive; kill $BUS
