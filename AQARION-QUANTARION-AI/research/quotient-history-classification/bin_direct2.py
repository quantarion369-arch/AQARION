import itertools
def merge(es):
    cs=list(es); ch=True
    while ch:
        ch=False
        for i in range(len(cs)):
            for j in range(i+1,len(cs)):
                if cs[i]&cs[j]:
                    cs[i]|=cs[j]; del cs[j]; ch=True; break
            if ch: break
    return cs
def run(sizes,cls,stab):
    q=len(sizes)
    ids=sorted(set(cls))
    tgt={sum(1<<b for b in range(q) if cls[b]==c) for c in ids}
    classes=[[b for b in range(q) if cls[b]==c] for c in ids]
    subs=[[m for m in range(1,1<<q) if bin(m).count("1")<=s] for s in sizes]
    n=0
    for es in itertools.product(*subs):
        cs=merge(es); cov=0
        for c in cs: cov|=c
        comp=set(cs)|{1<<v for v in range(q) if not cov>>v&1}
        if comp!=tgt: continue
        if stab:
            ok=True
            for cl in classes:
                u=0
                for b in cl: u|=es[b]
                if not any(u&t==u for t in tgt): ok=False;break
            if not ok: continue
        n+=1
    return n
T=[((4,2,1,1,1,1),[0,0,0,1,1,1],"0 / 0"),
   ((3,3,1,1,1,1),[0,0,0,0,1,1],"0 / 0"),
   ((4,3,1,1,1,1),[0,0,0,1,1,1],">0 / 0"),
   ((3,1,1),[0,0,0],">0 / >0"),
   ((2,1,2,1),[0,0,1,1],">0 / >0")]
for s,c,e in T:
    print(s,c,"prefix:",run(s,c,False),"terminal:",run(s,c,True),"expect",e,flush=True)
