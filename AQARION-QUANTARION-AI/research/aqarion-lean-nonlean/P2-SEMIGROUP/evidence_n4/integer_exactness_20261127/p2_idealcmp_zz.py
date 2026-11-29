exec(open('p2_idealcmp.py').read())
def sub(v,p,q):
    out=dict(v)
    for kk,c in p.items():
        n=out.get(kk,0)-q*c
        if n: out[kk]=n
        else: out.pop(kk,None)
    return out
def insert(piv,v):
    v=dict(v)
    while v:
        k=max(v)
        if k not in piv: piv[k]=v; return
        p=piv[k]
        v=sub(v,p,v[k]//p[k])
        if k in v: piv[k],v=v,p
def member(piv,f):
    f=dict(f)
    while f:
        k=max(f)
        if k not in piv: return False
        p=piv[k]
        if f[k]%p[k]: return False
        f=sub(f,p,f[k]//p[k])
    return True
def inside_z(f,gens):
    m0=next(iter(f)); d=deg(m0); W=wt(m0); piv={}
    for g in gens:
        gm=next(iter(g)); dg=deg(gm); wg=wt(gm)
        if wg>W: continue
        for m in monos(W-wg):
            dm=deg(m)
            if all(dm[j]+dg[j]==d[j] for j in range(5)):
                insert(piv,{tuple(a+b for a,b in zip(m,x)):c for x,c in g.items()})
    return member(piv,f)
print("ZZ: old gens in new Z-ideal:",sum(inside_z(f,gnew) for f in gold),"/",len(gold))
print("ZZ: new gens in old Z-ideal:",sum(inside_z(f,gold) for f in gnew),"/",len(gnew))
