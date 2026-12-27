import json,os,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
app,media,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
def c(x,y,w=1): return f"--hover {x},{y} --wait 1 --click {x},{y} --wait {w}".split()
k=lambda *a:[x for n in a for x in ("--key",n,"--wait","1")]
start="--open chat.screen --peer 7770002 --wait 9".split()
settings=c(246,720,5)
scroll="--hover 150,560 --wait 1 --scroll 150,560,0,-400 --wait 2 --scroll 150,560,0,-400 --wait 2".split()
S=[("folder",7770002,settings+scroll+c(105,517,2)+c(492,273,2)+["--type","Work","--wait","1"]+c(532,334,2)+["--type","lab","--wait","1"]+k("return","return")+["--wait","5"]),
   ("exception",7770002,settings+scroll+c(152,312,2)+c(572,90,2)+c(702,424,2)+c(788,561,2)+c(502,115,2)+k("down","return")+["--wait","2"]),
   ("export",4302737396,c(152,335,2)+c(1062,32,1)+c(1006,108,2)+c(666,112,1)+c(666,537,1)+c(548,657,1)+["--wait","8"])]
if len(sys.argv)>4: S=[s for s in S if s[0] in sys.argv[4:]]
def texts(v,o):
    if isinstance(v,dict):
        for a,b in v.items():
            if a in("text","label","title","value") and isinstance(b,str) and b.strip(): o.append(b)
            texts(b,o)
    elif isinstance(v,list):
        for x in v: texts(x,o)
    return o
def go(s):
    n,peer,steps=s; tree=os.path.join(out,n+".json"); shot=os.path.join(out,n+".png")
    st=list(start); st[3]=str(peer); home=tempfile.mkdtemp(); env=dict(os.environ) if os.name=="nt" else dict(os.environ,HOME=home)
    try: r=subprocess.run([app,"--root",tempfile.mkdtemp(),"--sample",media,"--day","--size","1100x760",*st,*steps,"--shot",shot,"--tree",tree],capture_output=True,timeout=170,env=env); r=(r.returncode,r.stderr[:500] if r.returncode else "")
    except subprocess.TimeoutExpired: r="timeout"
    try: t=texts(json.load(open(tree,encoding="utf8")),[])
    except Exception as e: t=[f"no tree {e}"]
    d=[p for b in {home,os.path.join(os.path.expanduser("~"),"Downloads")} for p,_,_ in os.walk(b) if os.path.basename(p).startswith("ChatExport_")]
    h=[]
    for p in d:
        q=open(os.path.join(p,"messages.html"),encoding="utf8").read(); h.append((os.path.basename(p),q[q.find("<title>"):q.find("</title>")],q.count("Media Lab")))
    return f"FACT {n}: exit={r} own={t.count('Media Lab')} saved={t.count('Saved Messages')} export={h} texts={list(dict.fromkeys(t))[-14:]}"
with ThreadPoolExecutor(3) as p:
    for x in p.map(go,S): print(x,flush=True)
