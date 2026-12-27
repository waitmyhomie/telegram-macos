SEED=seed-long; . $D/start3.sh
T0=$(date +%s.%N); t(){ say $1; shot $1; }
click 480 336 4; name; t 1playing; get; click 503 102; t 2paused; get; sleep 3; t 3paused; get; click 503 102; t 4resumed; get
click 860 120; t 5sought; get; sleep 3; t 6sought3; get
hide; follow 4; say pause; m Pause; follow 3; say play; m Play; follow 3; back; sleep 1; t 7back; get; kill -0 $P && echo alive; kill $BUS
