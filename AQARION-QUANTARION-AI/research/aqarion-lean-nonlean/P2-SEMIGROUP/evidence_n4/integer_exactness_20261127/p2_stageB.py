import json,sys
from collections import defaultdict
WMAX=int(sys.argv[1]) if len(sys.argv)>1 else 6
d=json.load(open('resolution_n4.json')); D=d['D']; G=d['gens']
wt=[1]*5+[2]*5
V=[(0,0,0,0,-1),(1,0,0,0,0),(0,1,0,0,0),(0,0,1,0,0),(0,0,0,1,0),
   (0,1,1,1,1),(1,0,1,1,1),(1,1,0,1,1),(1,1,1,0,1),(1,1,1,1,2)]
mons=defaultdict(list)
def rec(i,w,cur):
    if i==10: mons[w].append(tuple(cur)); return
    for a in range((WMAX-w)//wt[i]+1):
        cur.append(a); rec(i+1,w+a*wt[i],cur); cur.pop()
rec(0,0,[])
dm=lambda e: tuple(sum(e[i]*V[i][c] for i in range(10)) for c in range(5))
mdeg={e:dm(e) for w in mons for e in mons[w]}
S=defaultdict(lambda:[[] for _ in range(6)])
for w in range(WMAX+1):
    for k in range(6):
        for j,(dg,wj) in enumerate(G[k]):
            if wj<=w:
                for e in mons[w-wj]:
                    a=tuple(x+y for x,y in zip(dg,mdeg[e])); S[a][k].append((j,e))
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
tot=ex=0; bad=[]; unres=[]; coker=defaultdict(int)
for a,B in S.items():
    n=[len(b) for b in B]
    if sum(n)==0: continue
    idx=[{x:i for i,x in enumerate(b)} for b in B]
    r=[0]*7; res=False
    for k in range(1,6):
        rows=[]
        for (j,e) in B[k]:
            row={}
            for i,e2,c in D[k][j]:
                col=idx[k-1][(i,tuple(x+y for x,y in zip(e,e2)))]
                row[col]=row.get(col,0)+c
            rows.append({c:v for c,v in row.items() if v})
        r[k],rs=reduce(rows); res|=rs
    tot+=1
    if res: unres.append(a); continue
    good=all(n[k]==r[k]+r[k+1] for k in range(1,6)) and r[1]<=n[0]
    coker[n[0]-r[1]]+=1
    if good: ex+=1
    else: bad.append((a,n,r[1:6]))
print('WMAX',WMAX,'max gen weight',max(w for g in G for _,w in g))
print('strands',tot,'integer-exact (all unit pivots)',ex,'not exact',len(bad),'unresolved',len(unres))
print('coker rank histogram (S/I piece rank)',dict(coker))
for b in bad[:10]: print('NOT EXACT',b)
for u in unres[:10]: print('UNRESOLVED',u)
