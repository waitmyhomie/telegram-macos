import json,os,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
media,out=sys.argv[1:3]; apps=dict(a.split("=",1) for a in sys.argv[3:]); os.makedirs(out,exist_ok=True)
w=lambda n:["--wait",str(n)]
Q={"all":"","cafe":"cafe","cafe-accent":"café","resume":"resume","fedor":"федор","fyodor":"фёдор","keyboard":"щыдщ"}
if os.environ.get("ONLY"): Q={k:Q[k] for k in os.environ["ONLY"].split(",")}
T={"Oslo","Résumé tips","Фёдор","Cafe menu","Café"}
def titles(v,o):
    if isinstance(v,dict):
        for b in v.values(): titles(b,o)
    elif isinstance(v,list):
        for x in v: titles(x,o)
    elif isinstance(v,str) and (v in T or v.startswith("There were no results")): o.append(v)
    return o
def go(j):
    (name,app),(q,text)=j; f=os.path.join(out,f"{name}-{q}"); home=tempfile.mkdtemp()
    env=dict(os.environ) if os.name=="nt" else dict(os.environ,HOME=home)
    steps=w(14)+["--key","ctrl+k"]+w(2)+["--type","Topics"]+w(2)+["--key","return"]+w(3)+(["--type",text]+w(2) if text else [])
    try: r=subprocess.run([app,"--root",tempfile.mkdtemp(),"--sample",media,"--day","--size","1100x760","--open","chat.screen","--peer","7770300",*steps,"--shot",f+".png","--tree",f+".json"],capture_output=True,timeout=150,env=env); e=r.returncode
    except subprocess.TimeoutExpired: e="timeout"
    try: t=list(dict.fromkeys(titles(json.load(open(f+".json",encoding="utf8")),[])))
    except Exception as x: t=f"no tree {x}"
    return f"FACT {name} {text!r}: exit={e} {t}"
with ThreadPoolExecutor(3) as p:
    for x in p.map(go,[(a,q) for q in Q.items() for a in apps.items()]): print(x,flush=True)
