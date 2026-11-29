import sys
from collections import defaultdict
W=int(sys.argv[1]) if len(sys.argv)>1 else 14
CAP=5
V=[(0,0,0,0,-1),(1,0,0,0,0),(0,1,0,0,0),(0,0,1,0,0),(0,0,0,1,0),
   (0,1,1,1,1),(1,0,1,1,1),(1,1,0,1,1),(1,1,1,0,1),(1,1,1,1,2)]
WT=[1]*5+[2]*5
FAC=[(0,0,0,1,0),(0,0,1,0,0),(0,0,1,1,-1),(0,1,0,0,0),(0,1,0,1,-1),
     (0,1,1,0,-1),(1,0,0,0,0),(1,0,0,1,-1),(1,0,1,0,-1),(1,1,0,0,-1)]
dot=lambda n,v: sum(x*y for x,y in zip(n,v))
HV=[[dot(n,v) for v in V] for n in FAC]
HM=[tuple(sum(HV[f][i] for i in range(10) if m>>i&1) for f in range(10)) for m in range(1024)]
POP=[bin(m).count("1") for m in range(1024)]
lam={}
for a0 in range(W+1):
  for a1 in range(W+1-a0 if False else W+1):
    for a2 in range(W+1):
      for a3 in range(W+1):
        s=a0+a1+a2+a3
        mp=min(a0+a1,a0+a2,a0+a3,a1+a2,a1+a3,a2+a3)
        for a4 in range(s-W,mp+1):
            lam[(a0,a1,a2,a3,a4)]=s-a4
Z=(0,0,0,0,0)
S={Z:0}; byw=defaultdict(list); byw[0].append(Z)
for w in range(W+1):
    for b in byw[w]:
        for v,t in zip(V,WT):
            if w+t<=W:
                nb=tuple(x+y for x,y in zip(b,v))
                if nb not in S:
                    S[nb]=w+t; byw[w+t].append(nb)
print("cone lattice pts",len(lam),"semigroup pts",len(S),"EQUAL" if lam==S else "DIFFER",flush=True)
def reduce(rows):
    rows=[dict(r) for r in rows]; cm=defaultdict(set)
    for i,r in enumerate(rows):
        for c in r: cm[c].add(i)
    alive={i for i,r in enumerate(rows) if r}; rank=0
    while alive:
        best=None
        for i in alive:
            for c,v in rows[i].items():
                if abs(v)==1:
                    cost=len(rows[i])*len(cm[c])
                    if best is None or cost<best[0]: best=(cost,i,c)
        if best is None: return rank,True
        _,i,c=best; p=rows[i][c]; piv=rows[i]
        for x in list(cm[c]):
            if x==i: continue
            f=rows[x][c]*p
            for cc,v in piv.items():
                nv=rows[x].get(cc,0)-f*v
                if nv: rows[x][cc]=nv; cm[cc].add(x)
                else: rows[x].pop(cc,None); cm[cc].discard(x)
        for cc in piv: cm[cc].discard(i)
        rows[i]={}; rank+=1
        alive={x for x in alive if rows[x]}
    return rank,False
def homology(P):
    fm=[m for m in range(1024) if all(HM[m][f]<=P[f] for f in range(10))]
    fs=set(fm)
    if any(all((m|(1<<i)) in fs for m in fm) for i in range(10)): return {},False
    groups=defaultdict(list)
    for m in fm: groups[POP[m]].append(m)
    idx={k:{m:i for i,m in enumerate(v)} for k,v in groups.items()}
    rk={}; unres=False
    for k in range(1,11):
        if not groups.get(k): rk[k]=0; continue
        rows=[]
        for F in groups[k]:
            pos=0; row={}
            for i in range(10):
                if F>>i&1:
                    row[idx[k-1][F^(1<<i)]]=1 if pos%2==0 else -1; pos+=1
            rows.append(row)
        r,u=reduce(rows); rk[k]=r; unres|=u
    h={i:len(groups.get(i,[]))-rk.get(i,0)-rk.get(i+1,0) for i in range(11)}
    return {i:v for i,v in h.items() if v},unres
cnt=defaultdict(lambda:defaultdict(int)); first={}
for b,w in lam.items():
    P=tuple(min(dot(n,b),CAP) for n in FAC)
    cnt[P][w]+=1
    if P not in first or w<first[P]: first[P]=w
newbyw=defaultdict(int)
for P,w in first.items(): newbyw[w]+=1
print("profiles:",len(cnt),"new by weight:",[newbyw[w] for w in range(W+1)],flush=True)
tab=defaultdict(int); tot=defaultdict(int); unresolved=[]; hi=[]
for n,(P,wc) in enumerate(cnt.items()):
    h,u=homology(P)
    if u: unresolved.append(P)
    for w,c in wc.items():
        for i,v in h.items():
            tab[(i,w)]+=v*c; tot[i]+=v*c
            if w>12: hi.append((i,w,v*c))
print("unresolved (non-unit pivots) profiles:",len(unresolved),unresolved[:3])
print("Betti by (degree,weight):",dict(sorted(tab.items())))
print("totals by degree:",dict(sorted(tot.items())))
print("Betti at weight>12:",hi)
