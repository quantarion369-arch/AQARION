import itertools, sys, numpy as np
def all_rgs(m):
    out=[]
    def rec(i,cur,mx):
        if i==m: out.append(tuple(cur)); return
        for b in range(mx+2):
            cur.append(b); rec(i+1,cur,max(mx,b)); cur.pop()
    rec(0,[],-1); return out
def gen_reps(m,prev):
    perms=np.array(list(itertools.permutations(range(m))))
    def canon_g(g):
        g=np.array(g); new=np.empty((len(perms),m),dtype=np.int64)
        new[np.arange(len(perms))[:,None],perms]=perms[:,g]
        code=(new*(m**np.arange(m))).sum(1); return int(code.min())
    cands=[tuple(g)+(t,) for g in prev for t in range(m-1)]
    def cyc(n,mx=None):
        mx=n if mx is None else mx
        if n==0: yield (); return
        for a in range(min(n,mx),0,-1):
            for r in cyc(n-a,a): yield (a,)+r
    for ct in cyc(m):
        g=[0]*m; pos=0
        for L in ct:
            for i in range(L): g[pos+i]=pos+(i+1)%L
            pos+=L
        cands.append(tuple(g))
    reps={}
    for g in cands: reps[canon_g(g)]=g
    return list(reps.values())
def census(m,reps):
    parts=all_rgs(m); pairs=[(i,j) for i in range(m) for j in range(i+1,m)]
    pidx={p:k for k,p in enumerate(pairs)}
    mask=lambda r:[int(r[i]==r[j]) for i,j in pairs]
    perms=np.array(list(itertools.permutations(range(m))))
    Tn=np.array([[pidx[tuple(sorted((s[i],s[j])))] for i,j in pairs] for s in perms])
    W=(1<<Tn).T.astype(np.int64)
    disc=tuple(range(m)); raw=set()
    def chain(g,p1):
        ch=[disc,p1]; cur=p1
        while True:
            par=list(range(m))
            def f(a):
                while par[a]!=a: par[a]=par[par[a]]; a=par[a]
                return a
            fm={}
            for x in range(m):
                c=cur[x]
                if c in fm: par[f(x)]=f(fm[c])
                else: fm[c]=x
            fm={}
            for x in range(m):
                c=cur[x]
                if c in fm:
                    a,b=f(g[x]),f(g[fm[c]])
                    if a!=b: par[a]=b
                else: fm[c]=x
            lab={}; nx=[]
            for x in range(m):
                r=f(x); lab.setdefault(r,len(lab)); nx.append(lab[r])
            nx=tuple(nx)
            if nx==cur: return tuple(ch)
            ch.append(nx); cur=nx
    for g in reps:
        im=set(g)
        for p in parts:
            if p==disc: raw.add((disc,)); continue
            blocks={}
            for x in range(m): blocks.setdefault(p[x],[]).append(x)
            if all(len(b)==1 or set(b)&im for b in blocks.values()): raw.add(chain(g,p))
    out=set()
    for ch in raw:
        new=np.array([mask(r) for r in ch],dtype=np.int64)@W
        o=np.lexsort(tuple(new[i] for i in range(len(ch)-1,-1,-1)))[0]
        out.add(tuple(int(new[i,o]) for i in range(len(ch))))
    return out
M=int(sys.argv[1]); reps={1:[(0,)]}
for m in range(2,M+1):
    reps[m]=gen_reps(m,reps[m-1])
    print("m=%d maps_up_to_relabeling=%d realizable_histories=%d"%(m,len(reps[m]),len(census(m,reps[m]))))
