import json
from collections import defaultdict
d=json.load(open('resolution_n4.json')); D=d['D']; G=d['gens']
V=[(0,0,0,0,-1),(1,0,0,0,0),(0,1,0,0,0),(0,0,1,0,0),(0,0,0,1,0),
   (0,1,1,1,1),(1,0,1,1,1),(1,1,0,1,1),(1,1,1,0,1),(1,1,1,1,2)]
WT=[1]*5+[2]*5
WM=12
bydeg=defaultdict(list)
def rec(i,w,cur):
    if i==10:
        bydeg[tuple(sum(cur[k]*V[k][c] for k in range(10)) for c in range(5))].append(tuple(cur))
        return
    for a in range((WM-w)//WT[i]+1):
        cur.append(a); rec(i+1,w+a*WT[i],cur); cur.pop()
rec(0,0,[])
def vec(i,j,m):
    v={}
    for t,e,c in D[i][j]:
        k=(t,tuple(x+y for x,y in zip(e,m)))
        v[k]=v.get(k,0)+c
    return v
def addZ(piv,r):
    r={k:x for k,x in r.items() if x}
    while r:
        k=min(r)
        if k in piv:
            f=r[k]
            for kk,vv in piv[k].items():
                nv=r.get(kk,0)-f*vv
                if nv: r[kk]=nv
                else: r.pop(kk,None)
        else:
            if abs(r[k])!=1: return False
            s=r[k]
            piv[k]={kk:x*s for kk,x in r.items()}
            return True
    return True
def inspanZ(piv,r):
    r={k:x for k,x in r.items() if x}
    while r:
        k=min(r)
        if k not in piv: return False
        f=r[k]
        for kk,vv in piv[k].items():
            nv=r.get(kk,0)-f*vv
            if nv: r[kk]=nv
            else: r.pop(kk,None)
    return True
red=[]; nonunit=[]; ncol=0
for i in range(1,6):
    for j in range(len(D[i])):
        ncol+=1
        a=G[i][j][0]
        piv={}; okc=True
        for l in range(len(D[i])):
            if l==j: continue
            beta=tuple(a[c]-G[i][l][0][c] for c in range(5))
            for m in bydeg.get(beta,[]):
                if not addZ(piv,vec(i,l,m)): okc=False
        if not okc:
            nonunit.append((i,j,a)); continue
        if inspanZ(piv,vec(i,j,(0,)*10)): red.append((i,j,a))
print("columns:",ncol,"redundant over Z (hence all p):",len(red),red[:10])
print("non-unit pivot cases (not decided here):",len(nonunit),nonunit[:10])
