import json,glob,os
from fractions import Fraction
from functools import lru_cache
P=os.path.expanduser('~/AQARION_push/AQARION-QUANTARION-AI/research/aqarion-lean-nonlean/P2-SEMIGROUP/evidence_n4/resolution_n4.json')
OLD=glob.glob(os.path.expanduser('~/AQARION-release-control-u7qcntie/checkout/**/00-frozen-archive/AQARION-complete-complex-*.json'),recursive=True)[0]
new=json.load(open(P)); old=json.load(open(OLD))
names=old['variables']; V=old['variable_semigroup_degrees']; w=old['weights']
idx={n:i for i,n in enumerate(names)}
def wt(e): return sum(a*b for a,b in zip(e,w))
def deg(e): return tuple(sum(e[i]*V[i][j] for i in range(10)) for j in range(5))
def parse(s):
    s=s.replace(' ','').replace('**','^').replace('-','+-'); out={}
    for t in s.split('+'):
        if not t: continue
        c=1
        if t[0]=='-': c=-1; t=t[1:]
        e=[0]*10
        for f in t.split('*'):
            if f.lstrip('-').isdigit(): c*=int(f)
            else:
                n,_,p=f.partition('^'); e[idx[n]]+=int(p) if p else 1
        if c: out[tuple(e)]=out.get(tuple(e),0)+c
    return out
def conv(col):
    out={}
    for t,e,c in col: out[tuple(e)]=out.get(tuple(e),0)+c
    return out
old_ent=[[parse(s) for row in old['matrices']['D%d'%k] for s in row] for k in range(1,6)]
new_ent=[[conv(col) for col in new['D'][k]] for k in range(1,6)]
gold=[parse(s) for s in old['matrices']['D1'][0]]
gnew=new_ent[0]
print("D1 sizes old/new:",len(gold),len(gnew))
hom=lambda gs: all(len({deg(m) for m in g})==1 for g in gs)
print("D1 homogeneous old/new:",hom(gold),hom(gnew))
mini=lambda ents: all(wt(m)>0 for lst in ents for g in lst for m in g)
print("no constant terms old/new:",mini(old_ent),mini(new_ent))
@lru_cache(None)
def monos(W,i=0):
    if i==10: return [()] if W==0 else []
    return [(a,)+r for a in range(W//w[i]+1) for r in monos(W-a*w[i],i+1)]
def rank(vs):
    piv={}; r=0
    for v in vs:
        v={k:Fraction(c) for k,c in v.items() if c}
        while v:
            k=max(v)
            if k in piv:
                p=piv[k]; f=v[k]/p[k]
                for kk,cc in p.items():
                    nv=v.get(kk,0)-f*cc
                    if nv: v[kk]=nv
                    else: v.pop(kk,None)
            else: piv[k]=v; r+=1; break
    return r
def inside(f,gens):
    m0=next(iter(f)); d=deg(m0); W=wt(m0); vecs=[]
    for g in gens:
        gm=next(iter(g)); dg=deg(gm); wg=wt(gm)
        if wg>W: continue
        for m in monos(W-wg):
            dm=deg(m)
            if all(dm[j]+dg[j]==d[j] for j in range(5)):
                vecs.append({tuple(a+b for a,b in zip(m,x)):c for x,c in g.items()})
    return rank(vecs+[f])==rank(vecs)
print("old gens in new ideal:",sum(inside(f,gnew) for f in gold),"/",len(gold))
print("new gens in old ideal:",sum(inside(f,gold) for f in gnew),"/",len(gnew))
