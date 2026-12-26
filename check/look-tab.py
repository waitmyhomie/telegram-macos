import json,os,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
app,media,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True)
start="--open chat.screen --peer 7770002 --wait 9 --hover 560,730 --wait 1 --click 560,730 --wait 1 --type hello --wait 1".split()
menu="--menu 600,470 --wait 1 --wait 1".split()
k=lambda *a:[x for n in a for x in ("--key",n)]
runs={
 "plain-tab":k("tab"),
 "menu":menu,
 "menu-tab3":menu+k("tab","tab","tab"),
 "menu-shift-tab":menu+k("shift-tab"),
 "menu-tab3-escape":menu+k("tab","tab","tab","escape"),
 "menu-tab3-escape-send":menu+k("tab","tab","tab","escape")+["--wait","1"]+k("return"),
 "menu-ctrl-tab":menu+k("ctrl-tab"),
 "submenu-tab":menu+"--hover 660,585 --wait 1 --wait 1".split()+k("tab","tab"),
 "dots-tab":"--hover 1064,32 --wait 1 --click 1064,32 --wait 1".split()+k("tab","tab"),
}
def texts(v,o):
    if isinstance(v,dict):
        for a,b in v.items():
            if a in("text","label","title","value") and isinstance(b,str): o.append(b)
            texts(b,o)
    elif isinstance(v,list):
        for x in v: texts(x,o)
    return o
def go(n):
    tree=os.path.join(out,n+".json"); shot=os.path.join(out,n+".png")
    try: r=subprocess.run([app,"--root",tempfile.mkdtemp(),"--sample",media,"--day","--size","1100x760",*start,*runs[n],"--wait","1","--wait","1","--shot",shot,"--tree",tree],capture_output=True,timeout=170).returncode
    except subprocess.TimeoutExpired: r="timeout"
    try: t=texts(json.load(open(tree,encoding="utf8")),[])
    except Exception as e: return f"FACT {n}: exit={r} no tree {e}"
    hello=sorted({x for x in t if x.startswith("hello")}); has=lambda s:any(s==x for x in t)
    return f"FACT {n}: exit={r} hello={hello} menu={has('Reply') or has('Clear Chat History')} submenu={has('Saved Messages') and n.startswith('sub')} placeholder={has('Write a message...')} texts={len(t)}"
with ThreadPoolExecutor(3) as p:
    for x in p.map(go,runs): print(x,flush=True)
