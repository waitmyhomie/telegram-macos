import os,sys,time
root=int(sys.argv[1]); secs=float(sys.argv[2])
def procs():
    kids={}
    for p in os.listdir('/proc'):
        if p.isdigit():
            try: f=open(f'/proc/{p}/stat').read(); pp=int(f.rsplit(')',1)[1].split()[1]); kids.setdefault(pp,[]).append(int(p))
            except OSError: pass
    out=[];w=[root]
    while w: x=w.pop(); out.append(x); w+=kids.get(x,[])
    return out
def read():
    r={}
    for p in procs():
        try:
            for t in os.listdir(f'/proc/{p}/task'):
                s=open(f'/proc/{p}/task/{t}/stat').read(); n=s[s.index('(')+1:s.rindex(')')]; f=s.rsplit(')',1)[1].split()
                sw=[int(l.split()[1]) for l in open(f'/proc/{p}/task/{t}/status') if 'voluntary' in l]
                ns=int(open(f'/proc/{p}/task/{t}/schedstat').read().split()[0])
                r[(p,int(t),n)]=(ns,sum(sw))
        except OSError: pass
    return r
a=read(); time.sleep(secs); b=read()
rows=sorted(((b[k][0]-a.get(k,(0,0))[0],b[k][1]-a.get(k,(0,0))[1],k) for k in b),reverse=True)
print("cpu %.2f%% of a core, wakes/s %.1f"%(sum(r[0] for r in rows)/secs/1e7,sum(r[1] for r in rows)/secs))
for ns,sw,k in rows[:12]:
    if ns>0: print("  %.3f%% %.1f/s %s"%(ns/secs/1e7,sw/secs,k))
