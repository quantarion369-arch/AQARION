import itertools, sys, numpy as np
def all_rgs(m):
    out=[]
    def rec(i,cur,mx):
        if i==m: out.append(tuple(cur)); return
        for b in range(mx+2):
            cur.append(b); rec(i+1,cur,max(mx,b)); cur.pop()
    rec(0,[],-1); return out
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
    p1=ch[1]; q=nb(p1); size=[p1.count(B) for B in range(q)]
    rep=[p1.index(B) for B in range(q)]
    pis=[tuple(ch[r][rep[B]] for B in range(q)) for r in range(1,len(ch))]
    pi2=pis[1] if len(pis)>1 else pis[0]
    D=sorted(set(pi2)); ch_of={d:[B for B in range(q) if pi2[B]==d] for d in D}
    rep2={d:ch_of[d][0] for d in D}
    for f2 in itertools.product(D,repeat=q):
        ok=True
        for d in D:
            trig=[B for B in range(q) if f2[B]==d]; k=len(ch_of[d])
            if k>=2:
                if sum(size[B]-1 for B in trig)<k-1: ok=False;break
            elif size[ch_of[d][0]]>1 and not trig: ok=False;break
        if not ok: continue
        good=True
        for r in range(1,len(pis)):
            cur=pis[r] if r<len(pis) else pis[-1]
            target=pis[r+1] if r+1<len(pis) else pis[r]
            par=list(range(q))
            def find(x):
                while par[x]!=x: par[x]=par[par[x]]; x=par[x]
                return x
            classes={}
            for B in range(q): classes.setdefault(cur[B],[]).append(B)
            for cl in classes.values():
                tg=sorted({cur[rep2[f2[B]]] for B in cl})
                reps=[classes[t][0] for t in tg]
                for u in reps[1:]:
                    x,y=find(reps[0]),find(u)
                    if x!=y: par[x]=y
            for cl in classes.values():
                for B in cl[1:]:
                    x,y=find(cl[0]),find(B)
                    if x!=y: par[x]=y
            lab={}; new=[]
            for B in range(q):
                rt=find(B); lab.setdefault(rt,len(lab)); new.append(lab[rt])
            tl={}; tnew=[]
            for B in range(q):
                tl.setdefault(target[B],len(tl)); tnew.append(tl[target[B]])
            if tuple(new)!=tuple(tnew): good=False;break
        if good: return True
    return False
good=sum(1 for ch in adm.values() if solvable(ch))
print("m=%d admissible chains %d, solvable by two-level criterion %d"%(m,len(adm),good),flush=True)
