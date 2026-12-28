export DBUS_SESSION_BUS_ADDRESS=unix:path=/tmp/rt/bus
env -u LD_LIBRARY_PATH dbus-daemon --session --address=$DBUS_SESSION_BUS_ADDRESS --nofork --nopidfile >/tmp/bus.log 2>&1 & BUS=$!
gd(){ env -u LD_LIBRARY_PATH gdbus call --session "$@" 2>&1; }
name(){ N=$(gd --dest org.freedesktop.DBus --object-path /org/freedesktop/DBus --method org.freedesktop.DBus.ListNames | tr "'" '\n' | grep mpris); }
m(){ gd --dest $N --object-path /org/mpris/MediaPlayer2 --method org.mpris.MediaPlayer2.Player.$1 $2 | grep -v "^()"; }
T0=$(date +%s.%N); say(){ echo "$(echo "$(date +%s.%N)-$T0"|bc|cut -c1-6) # $*"; }
get(){ gd --dest $N --object-path /org/mpris/MediaPlayer2 --method org.freedesktop.DBus.Properties.GetAll org.mpris.MediaPlayer2.Player | python3 -I -c '
import sys,re
s=sys.stdin.read(); g=lambda p:(re.search(p,s) or [0,"-"])[1]
print(g(r"PlaybackStatus.: <.(\w+)"),"|",g(r"xesam:title.: <.([^\x27\"]*)"),"| rate",g(r"Rate.: <([\d.]+)"),"| next",g(r"CanGoNext.: <(\w+)"),"| pos %.2f"%(int(g(r"Position.: <(?:int64 )?(\d+)").replace("-","0"))/1e6), "/ %.2f"%(int(g(r"mpris:length.: <(?:int64 )?(\d+)").replace("-","0"))/1e6))'; }
follow(){ python3 -I $D/follow.py "$N" $1 $T0; }
click(){ xdotool mousemove $1 $2 click 1; sleep ${3:-1}; }
wins(){ W=$(xdotool search --onlyvisible --name 'Telegram|Alice Cooper'); }
hide(){ wins; for w in $W; do xdotool windowminimize $w; done; sleep .1; say minimised "$(for w in $W; do env -u LD_LIBRARY_PATH xprop -id $w WM_STATE | grep -o "window state: .*"; done | sort | uniq -c | xargs)"; [ -n "$W" ] || say "NO WINDOW"; }
back(){ for w in $W; do xdotool windowmap $w windowactivate $w; done; say back; }
