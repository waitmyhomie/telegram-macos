import json,os,subprocess,sys,tempfile
from pathlib import Path
name=sys.argv[1]
packs=[{"code":c,"title":t,"localized":l} for c,t,l in (("en","English","English"),("fr","French","Français"),("es","Spanish","Español"),("cs","Czech","Čeština"),("ru","Russian","Русский"))]
data={"current":"en","baseLanguage":"en","saved":[],"official":packs,"translateChats":False,"premium":False,"ignoredCodes":[],"translationLanguages":[],"rightToLeftLanguage":False,"rightToLeftInterface":True}
groups=[{"id":str(i),"title":t,"avatar":f"peer:{i}","group":True,"username":""} for i,t in enumerate(("Café Oslo","Cafe menu","Фёдор и друзья","Photography","Release Readers"),1)]
link={"isChannel":True,"peerId":"100","peerTitle":"Release Notes","available":["1","2","3","4","5"],"linked":{"id":"","channel":False,"mainCanPin":True,"linkedCanPin":False},"linkedPeers":[],"groups":groups,"searching":True}
files=[{"id":f"r42_0_{i}","fileName":t,"size":1024,"timestamp":1699963200,"thumb":f"media:42_0_{i}","previewCount":0,"status":"local","progress":0,"copyProtected":False,"canForward":True} for i,t in enumerate(("Résumé.pdf","Resume old.pdf","Счёт за май.pdf","Report.pdf"),1)]
jobs=[("settings.language",[p["localized"] for p in packs],lambda q:({"query":q},[]),("","francais","Français","cestina","русский","kfd")),
      ("channel.discussion",[g["title"] for g in groups],lambda q:({**link,"query":q},[]),("","cafe","café","федор","photo","зрщещ")),
      ("chatlist.downloads",[f["fileName"] for f in files],lambda q:({"data":{"ready":True,"active":[],"recent":files,"query":q}},[]),("","resume","счет","счёт","report"))]
def texts(v,o):
    if isinstance(v,dict): [texts(b,o) for b in v.values()]
    elif isinstance(v,list): [texts(b,o) for b in v]
    elif isinstance(v,str): o.append(v)
    return o
bad=0
for screen,titles,make,queries in jobs:
    for q in queries:
        state,steps=make(q)
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"r.json"; f.write_text(json.dumps({"state":state,"data":{"language.list":{"value":data}} if screen=="settings.language" else {},"steps":steps,"size":"420x720","json":True}),encoding="utf8")
            r=subprocess.run([sys.executable,"tools/loom/drive.py",screen,"--request",str(f)],capture_output=True,text=True,encoding="utf8",timeout=120)
        if r.returncode: bad=1; print(f"FACT {name} {screen} {q!r}: exit={r.returncode} {(r.stderr or r.stdout)[-300:]!r}",flush=True); continue
        report=json.loads(r.stdout)
        if steps:
            s=report["steps"][-1]; seen={"shown":[t for t in titles if any(t in x for x in texts(s["shown"],[]))],"removed":[t for t in titles if any(t in x for x in texts(s["removed"],[]))],"empty":any("Results" in x for x in texts(s["shown"],[]))}
        else: seen=[t for t in titles if any(t in x for x in texts(report["elements"],[]))]
        if not q and not seen: print("FACT raw "+json.dumps(report,ensure_ascii=False)[:2500],flush=True)
        print(f"FACT {name} {screen} {q!r}: {json.dumps(seen,ensure_ascii=False)}",flush=True)
        if steps and q in("francais","kfd"): print("FACT raw "+json.dumps(report,ensure_ascii=False)[:1800],flush=True)
sys.exit(bad)
