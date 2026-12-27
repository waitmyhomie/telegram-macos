. $D/start3.sh
T0=$(date +%s.%N); click 480 336 1; name; hide; follow 1.5; say pause; m Pause; follow 2
TR=$(gd --dest $N --object-path /org/mpris/MediaPlayer2 --method org.freedesktop.DBus.Properties.Get org.mpris.MediaPlayer2.Player Metadata | grep -oE "objectpath '[^']*'" | cut -d"'" -f2); say "seek while paused $TR"; m SetPosition "$TR 7000000"; follow 1.5
say play; m Play; follow 2; say previous; m Previous; follow 2; say seek; m Seek 4000000; follow 2; say next; m Next; follow 3
back; sleep .3; shot 1; get; sleep 2; shot 2; get; kill -0 $P && echo alive; kill $BUS
