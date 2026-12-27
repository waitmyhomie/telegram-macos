import struct,sys
src,dst,secs=sys.argv[1],sys.argv[2],float(sys.argv[3])
d=open(src,'rb').read()
def boxes(b,s,e):
    while s<e:
        n,t=struct.unpack('>I4s',b[s:s+8]); h=8
        if n==1: n=struct.unpack('>Q',b[s+8:s+16])[0]; h=16
        if n==0: n=e-s
        yield t,b[s+h:s+n],s; s+=n
def box(t,p): return struct.pack('>I4s',8+len(p),t)+p
top=list(boxes(d,0,len(d)))
moov=[p for t,p,_ in top if t==b'moov'][0]
def find(b,path):
    for t in path: b=[p for q,p,_ in boxes(b,0,len(b)) if q==t][0]
    return b
md=find(moov,[b'trak',b'mdia',b'mdhd']); scale,dur=struct.unpack('>II',md[12:20]) if md[0]==0 else struct.unpack('>IQ',md[20:32])
stbl=find(moov,[b'trak',b'mdia',b'minf',b'stbl']); sz=find(stbl,[b'stsz']); one,cnt=struct.unpack('>II',sz[4:12])
sizes=list(struct.unpack('>%dI'%cnt,sz[12:12+4*cnt])) if one==0 else [one]*cnt
co=find(stbl,[b'stco']); nc=struct.unpack('>I',co[4:8])[0]; off=struct.unpack('>%dI'%nc,co[8:8+4*nc])
sc=find(stbl,[b'stsc']); m=struct.unpack('>I',sc[4:8])[0]; ent=[struct.unpack('>3I',sc[8+12*i:20+12*i]) for i in range(m)]
pos=[];k=0
for c in range(1,nc+1):
    per=[e[1] for e in ent if e[0]<=c][-1]; o=off[c-1]
    for _ in range(per):
        if k<cnt: pos.append(o); o+=sizes[k]; k+=1
tt=find(stbl,[b'stts']); delta=struct.unpack('>I',tt[12:16])[0]
N=int(secs*scale/(delta*cnt))+1; T=cnt*N; D=T*delta
data=b''.join(d[p:p+s] for p,s in zip(pos,sizes))
ftyp=[box(t,p) for t,p,_ in top if t==b'ftyp'][0]; base=len(ftyp)+8
mvs=struct.unpack('>I',find(moov,[b'mvhd'])[12:16])[0]
rel=[];o=base
for s in sizes: rel.append(o); o+=s
def rew(b):
    out=b''
    for t,p,_ in boxes(b,0,len(b)):
        if t in(b'edts',b'udta',b'meta',b'sgpd',b'sbgp',b'iods'): continue
        if t in(b'trak',b'mdia',b'minf',b'stbl'): p=rew(p)
        elif t==b'mvhd': p=p[:16]+struct.pack('>I',int(D/scale*mvs))+p[20:]
        elif t==b'tkhd': p=p[:20]+struct.pack('>I',int(D/scale*mvs))+p[24:]
        elif t==b'mdhd': p=p[:16]+struct.pack('>I',D)+p[20:]
        elif t==b'stts': p=struct.pack('>4I',0,1,T,delta)
        elif t==b'stsz': p=struct.pack('>3I',0,0,T)+struct.pack('>%dI'%T,*(sizes*N))
        elif t==b'stsc': p=struct.pack('>5I',0,1,1,1,1)
        elif t==b'stco': p=struct.pack('>2I',0,T)+struct.pack('>%dI'%T,*(rel*N))
        out+=box(t,p)
    return out
open(dst,'wb').write(ftyp+box(b'mdat',data)+box(b'moov',rew(moov)))
print(scale,cnt,delta,N,D/scale)
