import sys,re,time,subprocess,os
bus,secs,t0=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); e=dict(os.environ); e.pop('LD_LIBRARY_PATH',None)
def get():
    s=subprocess.run(['gdbus','call','--session','--dest',bus,'--object-path','/org/mpris/MediaPlayer2','--method','org.freedesktop.DBus.Properties.GetAll','org.mpris.MediaPlayer2.Player'],env=e,capture_output=True,text=True).stdout
    g=lambda p,d='-':(re.search(p,s) or [0,d])[1]
    n=lambda p:int(g(p,'0'))/1e6
    return (g(r"PlaybackStatus.: <.(\w+)"),g(r"xesam:title.: <.([^'\"]*)"),g(r"'Rate.: <([\d.]+)"),g(r"CanGoNext.: <(\w+)"),"%.1f"%n(r"mpris:length.: <(?:int64 )?(\d+)")),n(r"Position.: <(?:int64 )?(\d+)")
last=None;worst=0;end=time.time()+secs
while time.time()<end:
    k,p=get(); now=time.time()
    if last and k==last[0]:
        want=last[1]+(now-last[2])*(float(k[2]) if k[0]=='Playing' and k[2]!='-' else 0); d=p-want
        if abs(d)>.25: print("%.1f jump %.2f -> %.2f"%(now-t0,want,p))
        else: worst=max(worst,abs(d))
    else:
        if last: print("%.1f   until %.2f"%(last[2]-t0,last[1]))
        print("%.1f %s pos %.2f"%(now-t0,' | '.join(k),p))
    last=(k,p,now); time.sleep(.15)
print("%.1f   until %.2f, off by at most %.2f"%(last[2]-t0,last[1],worst),flush=True)
