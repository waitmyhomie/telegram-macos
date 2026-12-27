import subprocess,sys,os,json,re,concurrent.futures as f
app=sys.argv[1]; os.makedirs('out',exist_ok=True); os.makedirs('fx',exist_ok=True)
M="--type First --wait 1 --key enter --wait 3 --type Second --wait 1 --key enter --wait 5"
Q="--open business.quickreplies --wait 6 --tap add --wait 2 --type hi --wait 1 --key enter --wait 4"
G="--open business.message --wait 6 --tap enabled --wait 2 --tap create_message --wait 5"
C="--open chat.screen --peer 4302737396 --wait 8 --click 440,32 --wait 4 --tap navigation.action.edit --wait 4 --tap c5/row:a7 --wait 5"
W=lambda n:' '.join(f'--type W{i} --wait 0.5 --key enter --wait 2' for i in range(1,n+1))
S={'editor':Q,'sent':f'{Q} {M}','deleted':f'{Q} {M} --menu 968,682 --wait 2 --click 895,722 --wait 4','greeting':f'{G} {M}','welcome':C,'limit':f'{C} {W(6)} --wait 2','welcome-deleted':f'{C} {W(2)} --menu 331,682 --wait 2 --click 390,702 --wait 4'}
def go(n):
    o=os.path.abspath('out/'+n); r=os.path.abspath('root-'+n)
    try: p=subprocess.run([app,'--root',r,'--sample',os.path.abspath('fx'),'--day','--size','1000x760',*S[n].split(),'--shot',o+'.png','--tree',o+'.json'],capture_output=True,timeout=240)
    except subprocess.TimeoutExpired: return n,'timeout',[]
    open(o+'.log','wb').write(p.stderr+p.stdout)
    try: j=json.load(open(o+'.json',encoding='utf-8'))
    except Exception as e: return n,p.returncode,[repr(e)+(p.stderr[-300:]).decode(errors='replace')]
    t=[re.sub(r'^(page|tabs\.item)\..*\|',r'\1|',(e.get('id') or '')+'|'+(e.get('text') or '')) for e in j if e.get('id') or e.get('text')]
    return n,p.returncode,t
with f.ThreadPoolExecutor(2) as x:
    for n,c,t in x.map(go,S):
        k=t.index('history|') if 'history|' in t else 0; h=[e.split('|',1)[1] for e in t[k:] if not re.match(r'(k\d|glass)',e)]
        e=next((i for i,v in enumerate(t) if v=='background|'),len(t))
        print('FACT',n,'exit',c,'items',len(t),'title',next((v for v in t if v.startswith('title|title')),''),'history',[v.split('|',1)[1] for v in t[k:e] if v.split('|',1)[1]])
