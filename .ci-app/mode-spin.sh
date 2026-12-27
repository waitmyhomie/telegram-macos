SEED=seed-long; . $D/start3.sh
prof(){ say "== $1"; python3 $D/snap.py $P 8 | head -4; sudo perf record -q -F 199 -g --call-graph dwarf,16384 -t $P -o /tmp/p.data -- sleep 4 >/dev/null 2>&1; sudo perf script -i /tmp/p.data --no-inline 2>/dev/null > /tmp/p.txt; python3 -I $D/stacks.py /tmp/p.txt > $O/$1.stacks; head -25 $O/$1.stacks; }
sleep 10; prof open-quiet; hide; sleep 15; prof min-quiet; back; sleep 2
click 480 336 3; name; get; prof open-song; hide; sleep 15; prof min-song; get; kill -0 $P && echo alive; kill $BUS
