import subprocess,sys,os,json,re,hashlib,concurrent.futures as f
app=sys.argv[1]; wait=os.environ.get('SLOW','1'); os.makedirs('out',exist_ok=True); os.makedirs('fx',exist_ok=True)
M="--type First --wait 1 --key enter --wait 3 --type Second --wait 1 --key enter --wait 5"
C="--open chat.screen --peer 4302737396 --wait 8 --click 440,32 --wait 4"
S={f'chat{i}':'--open chat.screen --peer 4302737396 --wait 8' for i in range(30)}
def go(n):
    o=os.path.abspath('out/'+n); r=os.path.abspath('root-'+n)
    try: p=subprocess.run([app,'--root',r,'--sample',os.path.abspath('fx'),'--day','--size','1000x760',*S[n].split(),'--shot',o+'.png','--tree',o+'.json'],capture_output=True,timeout=240)
    except subprocess.TimeoutExpired: return n,'timeout',[]
    open(o+'.log','wb').write(p.stderr+p.stdout)
    try: j=json.load(open(o+'.json',encoding='utf-8'))
    except Exception as e: return n,p.returncode,[repr(e)+(p.stderr[-300:]).decode(errors='replace').replace('\n',' / ')]
    t=[re.sub(r'^(page|tabs\.item)\..*\|',r'\1|',(e.get('id') or '')+'|'+(e.get('text') or '')) for e in j if e.get('id') or e.get('text')]
    return n,p.returncode,t
V={}
with f.ThreadPoolExecutor(2) as x:
    for n,c,t in x.map(go,S):
        k=t.index('background|') if 'background|' in t else len(t)
        print('FACT',n,'exit',c,'items',len(t),'hash',hashlib.md5('\n'.join(t).encode()).hexdigest()[:10],flush=True)
        V.setdefault((len(t),' '.join(v.split('|')[0] for v in t if re.match(r'(m\d+|photo:|near:|senderName)',v))),[]).append(n)
for k,v in sorted(V.items()): print('VARIANT',len(v),k[0],k[1],flush=True)