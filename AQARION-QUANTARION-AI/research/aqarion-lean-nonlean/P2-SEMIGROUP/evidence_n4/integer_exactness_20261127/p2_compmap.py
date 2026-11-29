exec(open('p2_idealcmp.py').read())
from functools import lru_cache
def add(d,k,c):
    n=d.get(k,0)+c
    if n: d[k]=n
    else: d.pop(k,None)
def subv(v,p,q):
    out=dict(v)
    for kk,c in p.items(): add(out,kk,-q*c)
    return out
def insert(piv,v):
    v=dict(v)
    while v:
        k=max(v)
        if k not in piv: piv[k]=v; return
        p=piv[k]
        v=subv(v,p,v[k]//p[k])
        if k in v: piv[k],v=v,p
def solve(cols,t):
    piv={}
    for u,col in enumerate(cols):
        v={(1,k):c for k,c in col.items()}; v[(0,u)]=1
        insert(piv,v)
    f={(1,k):c for k,c in t.items()}
    while f and max(f)[0]==1:
        k=max(f)
        if k not in piv: return None
        p=piv[k]
        if f[k]%p[k]: return None
        f=subv(f,p,f[k]//p[k])
    return {k[1]:-c for k,c in f.items()}
@lru_cache(None)
def bydeg(W):
    d={}
    for m in monos(W): d.setdefault(deg(m),[]).append(m)
    return d
R=6
Fdeg=[[tuple(g[0]) for g in new['gens'][i]] for i in range(R)]
Fwt=[[g[1] for g in new['gens'][i]] for i in range(R)]
Gdeg=[[tuple(s) for s in old['module_semigroup_shifts'][i]] for i in range(R)]
Gwt=[list(x) for x in old['module_scalar_shifts']]
Fcol={i:[{} for _ in Fdeg[i]] for i in range(1,R)}
Gcol={i:[{} for _ in Gdeg[i]] for i in range(1,R)}
for i in range(1,R):
    assert len(new['D'][i])==len(Fdeg[i])
    for j,col in enumerate(new['D'][i]):
        for t,e,c in col: add(Fcol[i][j],(t,tuple(e)),c)
    for r,row in enumerate(old['matrices']['D%d'%i]):
        for k,s in enumerate(row):
            for e,c in parse(s).items(): add(Gcol[i][k],(r,e),c)
zero=(0,)*10
phi={0:[{(0,zero):1}]}
ok=True
for i in range(1,R):
    phi[i]=[]
    for j in range(len(Fdeg[i])):
        tau={}
        for (t,e),c in Fcol[i][j].items():
            for (k,e3),c3 in phi[i-1][t].items():
                add(tau,(k,tuple(a+b for a,b in zip(e,e3))),c*c3)
        a=Fdeg[i][j]; W=Fwt[i][j]; unk=[]; cols=[]
        for k in range(len(Gdeg[i])):
            wb=Gwt[i][k]
            if wb>W: continue
            need=tuple(x-y for x,y in zip(a,Gdeg[i][k]))
            for m in bydeg(W-wb).get(need,[]):
                col={}
                for (t,e2),c2 in Gcol[i][k].items():
                    add(col,(t,tuple(x+y for x,y in zip(m,e2))),c2)
                unk.append((k,m)); cols.append(col)
        sol=solve(cols,tau)
        if sol is None:
            print("NO integer lift: i=%d gen=%d deg=%s"%(i,j,a)); ok=False; phi[i].append({}); continue
        chk={}
        for u,c in sol.items():
            for kk,cc in cols[u].items(): add(chk,kk,c*cc)
        assert chk==tau
        phi[i].append({unk[u]:c for u,c in sol.items()})
    print("stage",i,"lifted" if ok else "FAILED somewhere",flush=True)
def det(M):
    n=len(M); A=[[Fraction(x) for x in r] for r in M]; d=Fraction(1)
    for c in range(n):
        p=next((r for r in range(c,n) if A[r][c]!=0),None)
        if p is None: return Fraction(0)
        if p!=c: A[c],A[p]=A[p],A[c]; d=-d
        d*=A[c][c]
        for r in range(c+1,n):
            f=A[r][c]/A[c][c]
            A[r]=[x-f*y for x,y in zip(A[r],A[c])]
    return d
allgood=ok
for i in range(R):
    gr={}
    for j,dg in enumerate(Fdeg[i]): gr.setdefault(dg,([],[]))[0].append(j)
    for k,dg in enumerate(Gdeg[i]): gr.setdefault(dg,([],[]))[1].append(k)
    bad=[]
    for dg,(js,ks) in gr.items():
        if len(js)!=len(ks): bad.append((dg,'size')); continue
        M=[[phi[i][j].get((k,zero),0) for k in ks] for j in js]
        d=det(M)
        if abs(d)!=1: bad.append((dg,str(d)))
    print("i=%d: %d degrees, non-unimodular blocks: %d"%(i,len(gr),len(bad)),bad[:5])
    if bad: allgood=False
print("RESULT:", "unimodular comparison map; complexes isomorphic over ZZ[x]" if allgood else "NOT established")
