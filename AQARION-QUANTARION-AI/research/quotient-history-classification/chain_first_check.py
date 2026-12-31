import itertools, sys, numpy as np
def all_rgs(m):
    out=[]
    def rec(i,cur,mx):
        if i==m: out.append(tuple(cur)); return
        for b in range(mx+2):
            cur.append(b); rec(i+1,cur,max(mx,b)); cur.pop()
    rec(0,[],-1); return out
def history(p1,f,m,q):
    disc=tuple(range(m)); ch=[disc,p1]
    F=[set() for _ in range(q)]
    for a in range(m): F[p1[a]].add(f[a])
    cur=list(range(q))
    while True:
        par=list(range(q))
        def find(x):
            while par[x]!=x: par[x]=par[par[x]]; x=par[x]
            return x
        groups={}
        for B in range(q): groups.setdefault(cur[B],[]).append(B)
        for g in groups.values():
            for B in g[1:]:
                x,y=find(g[0]),find(B)
                if x!=y: par[x]=y
            hyper=sorted(set().union(*[F[B] for B in g]))
            for t in hyper[1:]:
                x,y=find(hyper[0]),find(t)
                if x!=y: par[x]=y
        lab={}; new=[]
        for B in range(q):
            r=find(B); lab.setdefault(r,len(lab)); new.append(lab[r])
        if len(set(new))==len(set(cur)): break
        cur=new
        mp={}; rl=[]
        for a in range(m):
            c=cur[p1[a]]; mp.setdefault(c,len(mp)); rl.append(mp[c])
        ch.append(tuple(rl))
    return tuple(ch)
m=int(sys.argv[1])
parts=all_rgs(m); disc=tuple(range(m)); nb=lambda p:max(p)+1
def coarser(p,r):
    if p==r: return False
    mp={}
    for x in range(m):
        if p[x] in mp and mp[p[x]]!=r[x]: return False
        mp[p[x]]=r[x]
    return True
pairs=[(i,j) for i in range(m) for j in range(i+1,m)]; pidx={p:k for k,p in enumerate(pairs)}
perms=np.array(list(itertools.permutations(range(m))))
Tn=np.array([[pidx[tuple(sorted((s[i],s[j])))] for i,j in pairs] for s in perms]); W=(1<<Tn).T.astype(np.int64)
def canon(ch):
    new=np.array([[int(r[i]==r[j]) for i,j in pairs] for r in ch],dtype=np.int64)@W
    o=np.lexsort(tuple(new[i] for i in range(len(ch)-1,-1,-1)))[0]
    return tuple(int(new[i,o]) for i in range(len(ch)))
up={p:[r for r in parts if coarser(p,r)] for p in parts}
adm={canon((disc,)):(disc,)}; frontier=[(disc,)]
while frontier:
    nxt=[]
    for ch in frontier:
        cur=ch[-1]; last=(nb(ch[-2])-nb(cur)) if len(ch)>1 else None
        for r in up[cur]:
            d=nb(cur)-nb(r)
            if last is None or d<=last:
                c2=ch+(r,); k=canon(c2)
                if k not in adm: adm[k]=c2; nxt.append(c2)
    frontier=nxt
def solvable(ch):
    if len(ch)==1: return True
    p1=ch[1]; q=nb(p1); big=[B for B in range(q) if p1.count(B)>1]
    for f in itertools.product(range(q),repeat=m):
        fs=set(f)
        if all(B in fs for B in big) and history(p1,f,m,q)==ch: return True
    return False
good=[ch for ch in adm.values() if solvable(ch)]
bad=[ch for ch in adm.values() if ch not in good]
print("m=%d admissible chains %d, solvable %d, unsolvable %d"%(m,len(adm),len(good),len(bad)),flush=True)
