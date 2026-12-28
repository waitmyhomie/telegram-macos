# run.sh <имя> <сценарий>
D=$CI_DIR; I=$WORK; NAME=$1; O=$I/out/$NAME; mkdir -p $O; rm -rf /tmp/root /tmp/media /tmp/rt; mkdir -p /tmp/root /tmp/media /tmp/rt /tmp/home; chmod 700 /tmp/rt
export XDG_RUNTIME_DIR=/tmp/rt HOME=/tmp/home DISPLAY=:77; unset WAYLAND_DISPLAY
env -u LD_LIBRARY_PATH LIBGL_ALWAYS_SOFTWARE=1 Xvfb :77 -screen 0 1360x900x24 -nolisten tcp >/tmp/x.log 2>&1 & XV=$!; sleep 2
env -u LD_LIBRARY_PATH openbox >/dev/null 2>&1 & WM=$!; sleep 1
shot(){ env -u LD_LIBRARY_PATH import -window root $O/$1.png; }
run(){ $I/app/Telegram --root /tmp/root --sample /tmp/media --day --size 1100x760 "$@" >>$O/app.log 2>&1 & P=$!; }
. $D/mode-$2.sh > $O/out.txt 2>&1
kill -9 $P $WM $XV 2>/dev/null; wait 2>/dev/null
echo "FACT == $NAME"; tail -n 60 $O/out.txt | cut -c1-200 | sed 's/^/FACT    /'; grep -aiE "fatal|crash|assert" $O/app.log | head -3 | cut -c1-200 | sed 's/^/FACT log /'; true
