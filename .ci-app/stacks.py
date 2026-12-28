import sys,collections,subprocess
self_=collections.Counter();inc=collections.Counter();paths=collections.Counter();n=0;st=[]
def end():
    global n
    if not st: return
    n+=1; self_[st[0]]+=1
    for f in set(st): inc[f]+=1
    paths[' < '.join(st[:45])]+=1; st.clear()
for l in open(sys.argv[1],errors='replace'):
    if l[:1] in('\t',' ') and l.strip():
        p=l.strip().split(' ',1)
        if len(p)>1: st.append(p[1].rsplit('+0x',1)[0].rsplit(' (',1)[0])
    elif not l.strip(): end()
end()
names=[k for k,_ in inc.most_common(400)]
try: d=dict(zip(names,subprocess.run(['swift','demangle','--compact','--simplified'],input='\n'.join(names),capture_output=True,text=True,timeout=60).stdout.split('\n')))
except Exception: d={}
f=lambda k:d.get(k,k)[:170]
print('samples',n)
for k,c in inc.most_common(130): print('inc %5.1f%% %s'%(100*c/max(n,1),f(k)))
for k,c in self_.most_common(20): print('self %5.1f%% %s'%(100*c/max(n,1),f(k)))
for p,c in paths.most_common(4): print('PATH',c); print('\n'.join('    '+f(x) for x in p.split(' < ')))
