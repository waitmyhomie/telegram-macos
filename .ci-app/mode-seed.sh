cp $I/$MEDIA/* /tmp/media/
run --open chat.screen --peer 7770002
for i in $(seq 90); do grep -qa "switched to the offline" $O/app.log && break; sleep 1; done; sleep 25; shot 0
kill -TERM $P; sleep 5; kill -9 $P 2>/dev/null; mkdir -p $I/$SEED; cp -a /tmp/root/. $I/$SEED/; du -sh $I/$SEED
