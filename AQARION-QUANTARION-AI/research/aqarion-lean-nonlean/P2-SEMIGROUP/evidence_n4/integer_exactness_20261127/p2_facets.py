from itertools import combinations
from fractions import Fraction
from math import gcd, lcm
V=[(0,0,0,0,-1),(1,0,0,0,0),(0,1,0,0,0),(0,0,1,0,0),(0,0,0,1,0),
   (0,1,1,1,1),(1,0,1,1,1),(1,1,0,1,1),(1,1,1,0,1),(1,1,1,1,2)]
def normal(rows):
    M=[[Fraction(x) for x in r] for r in rows]
    piv=[]; r=0
    for c in range(5):
        p=next((i for i in range(r,len(M)) if M[i][c]!=0),None)
        if p is None: continue
        M[r],M[p]=M[p],M[r]
        M[r]=[x/M[r][c] for x in M[r]]
        for i in range(len(M)):
            if i!=r and M[i][c]!=0:
                f=M[i][c]
                M[i]=[a-f*b for a,b in zip(M[i],M[r])]
        piv.append(c); r+=1
    if r!=4: return None
    free=[c for c in range(5) if c not in piv][0]
    n=[Fraction(0)]*5; n[free]=Fraction(1)
    for i,c in enumerate(piv): n[c]=-M[i][free]
    L=1
    for x in n: L=lcm(L,x.denominator)
    n=[int(x*L) for x in n]
    g=0
    for x in n: g=gcd(g,abs(x))
    return [x//g for x in n]
F=set()
for sub in combinations(range(10),4):
    n=normal([V[i] for i in sub])
    if n is None: continue
    vals=[sum(a*b for a,b in zip(n,v)) for v in V]
    if all(x>=0 for x in vals): F.add(tuple(n))
    elif all(x<=0 for x in vals): F.add(tuple(-x for x in n))
print("facets:",len(F))
for n in sorted(F):
    print(n,[sum(a*b for a,b in zip(n,v)) for v in V])
