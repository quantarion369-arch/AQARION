import sys
m=int(sys.argv[1])
L={}; sys.argv=["two_level_check.py",str(m)]
src=open("two_level_check.py").read().split("good=sum")[0]
assert src.count("if good: return True")==1
cl='            elif size[ch_of[d][0]]>1 and not trig: ok=False;break\n'
assert cl in src
exec(src.replace(cl,"").replace("if good: return True","if good: return f2"),L)
H={}; sys.argv=["x",str(m)]
exec(open("chain_first_check.py").read().split("m=int(sys.argv[1])")[0],H)
history=H["history"]; adm,nb,solv=L["adm"],L["nb"],L["solvable"]
n=ok=0; bad=[]
for ch in adm.values():
    if len(ch)==1: continue
    w=solv(ch)
    if not w: continue
    n+=1
    p1=ch[1]; q=nb(p1); s=[p1.count(B) for B in range(q)]
    rep=[p1.index(B) for B in range(q)]
    pis=[tuple(ch[r][rep[B]] for B in range(q)) for r in range(1,len(ch))]
    pi2=pis[1] if len(pis)>1 else pis[0]
    labs=[[a for a in range(m) if p1[a]==B] for B in range(q)]
    f=[None]*m
    for d in set(pi2):
        path=[B for B in range(q) if pi2[B]==d]; k=len(path)
        rem=k-1; pos=0
        for C in [B for B in range(q) if w[B]==d]:
            t=min(s[C]-1,rem); tg=path[pos:pos+t+1]
            rem-=t; pos+=t
            for i,a in enumerate(labs[C]): f[a]=tg[min(i,len(tg)-1)]
        if rem!=0: bad.append(("cap",ch)); break
    else:
        fs=set(f); big=[B for B in range(q) if s[B]>1]
        if history(p1,tuple(f),m,q)==ch: ok+=1
        else: bad.append(("hist",ch,f))
print("m=%d solvable %d constructed-and-verified %d failures %d"%(m,n,ok,len(bad)))
for b in bad[:3]: print(b)
