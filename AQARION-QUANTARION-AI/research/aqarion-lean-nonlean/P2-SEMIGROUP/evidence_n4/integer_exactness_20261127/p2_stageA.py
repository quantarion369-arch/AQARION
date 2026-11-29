import json
from fractions import Fraction
from collections import defaultdict
d=json.load(open('resolution_n4.json')); D=d['D']; G=d['gens']
W=[1]*5+[2]*5
def rep(m,c): print('PASS' if c else 'FAIL',m)
rep('row counts match gens',all(len(D[k])==len(G[k]) for k in range(1,6)))
for k in range(2,6):
    bad=0
    for row in D[k]:
        acc=defaultdict(int)
        for i,e,c in row:
            for i2,e2,c2 in D[k-1][i]:
                acc[(i2,tuple(a+b for a,b in zip(e,e2)))]+=c*c2
        bad+=any(acc.values())
    rep('d%d.d%d = 0 over Z[x] (bad rows=%d)'%(k-1,k,bad),bad==0)
wbad=0
for k in range(1,6):
    for j,row in enumerate(D[k]):
        for i,e,c in row:
            if sum(w*a for w,a in zip(W,e))+G[k-1][i][1]!=G[k][j][1]: wbad+=1
rep('weight-homogeneous (bad terms=%d)'%wbad,wbad==0)
rep('minimal: no constant entries',all(sum(e)>0 for k in range(1,6) for row in D[k] for i,e,c in row))
rep('D1 rows are zero-sum binomials',all(len(r)==2 and sum(t[2] for t in r)==0 for r in D[1]))
print('coeff set',sorted({c for k in range(1,6) for r in D[k] for i,e,c in r}))
def solve(rows,n=10):
    M=[[Fraction(x) for x in r] for r in rows]; r=0; piv=[]
    for c in range(n):
        p=next((i for i in range(r,len(M)) if M[i][c]!=0),None)
        if p is None: continue
        M[r],M[p]=M[p],M[r]; M[r]=[x/M[r][c] for x in M[r]]
        for i in range(len(M)):
            if i!=r and M[i][c]!=0:
                f=M[i][c]; M[i]=[a-f*b for a,b in zip(M[i],M[r])]
        piv.append(c); r+=1
    ok=all(any(x!=0 for x in row[:n]) or row[n]==0 for row in M)
    return r,ok,[str(M[i][n]) for i in range(r)]
for col in range(5):
    rows=set()
    for k in range(1,6):
        for j,row in enumerate(D[k]):
            for i,e,c in row:
                rows.add(tuple(e)+(G[k][j][0][col]-(G[k-1][i][0][col] if k>1 else 0),))
    print('var-degree coord',col,'(rank,consistent,sol)=',solve(list(rows)))
