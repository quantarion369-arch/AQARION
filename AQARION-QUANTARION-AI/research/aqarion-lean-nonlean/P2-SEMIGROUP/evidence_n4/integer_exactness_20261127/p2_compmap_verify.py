import hashlib,json,re,sys
exec(open('p2_compmap.py').read())
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
fails=[]
def check(name,cond):
    print(("PASS " if cond else "FAIL ")+name,flush=True)
    if not cond: fails.append(name)
shaF=sha(P); shaG=sha(OLD)
print("candidate",P.split('/')[-1],shaF)
print("reference",OLD.split('/')[-1],shaG)
check("candidate hash starts c541b648",shaF.startswith('c541b648'))
check("reference hash starts 1a9f2286",shaG.startswith('1a9f2286'))
check("lifting program reported success",bool(allgood))
pos={n:i for i,n in enumerate(old['variables'])}
def padd(d,k,c):
    n=d.get(k,0)+c
    if n: d[k]=n
    else: d.pop(k,None)
def parse2(s):
    out={}
    for sg,body in re.findall(r'([+-]?)\s*([^+-]+)',s.replace('**','^')):
        c=-1 if sg=='-' else 1; e=[0]*10
        for f in body.strip().split('*'):
            f=f.strip()
            if f.isdigit(): c*=int(f)
            else:
                n,_,p=f.partition('^'); e[pos[n]]+=int(p) if p else 1
        if c: padd(out,tuple(e),c)
    return out
DF={i:{} for i in range(1,R)}; DG={i:{} for i in range(1,R)}
for i in range(1,R):
    for j,col in enumerate(new['D'][i]):
        for t,e,c in col: padd(DF[i].setdefault((t,j),{}),tuple(e),c)
    DF[i]={k:v for k,v in DF[i].items() if v}
    for r,row in enumerate(old['matrices']['D%d'%i]):
        for k,s in enumerate(row):
            p=parse2(s)
            if p: DG[i][(r,k)]=p
Phi={0:{(0,0):{zero:1}}}
for i in range(1,R):
    Phi[i]={}
    for j,el in enumerate(phi[i]):
        for (k,m),c in el.items(): padd(Phi[i].setdefault((k,j),{}),m,c)
def pmul(a,b):
    out={}
    for ea,ca in a.items():
        for eb,cb in b.items(): padd(out,tuple(x+y for x,y in zip(ea,eb)),ca*cb)
    return out
def mmul(A,B):
    Brow={}
    for (k,c),p in B.items(): Brow.setdefault(k,[]).append((c,p))
    out={}
    for (r,k),p in A.items():
        for c,q in Brow.get(k,[]):
            cur=out.setdefault((r,c),{})
            for e,v in pmul(p,q).items(): padd(cur,e,v)
    return {k:v for k,v in out.items() if v}
for i in range(1,R):
    check("chain map D^G_%d*Phi_%d == Phi_%d*D^F_%d"%(i,i,i-1,i),mmul(DG[i],Phi[i])==mmul(Phi[i-1],DF[i]))
for i in range(2,R):
    check("D^F_%d*D^F_%d == 0"%(i-1,i),mmul(DF[i-1],DF[i])=={})
    check("D^G_%d*D^G_%d == 0"%(i-1,i),mmul(DG[i-1],DG[i])=={})
check("Phi homogeneous (multidegree-preserving)",all(deg(m)==tuple(a-b for a,b in zip(Fdeg[i][j],Gdeg[i][k])) for i in range(1,R) for (k,j),pl in Phi[i].items() for m in pl))
total=0; unimod=True
for i in range(R):
    gr={}
    for j,dg in enumerate(Fdeg[i]): gr.setdefault(dg,([],[]))[0].append(j)
    for k,dg in enumerate(Gdeg[i]): gr.setdefault(dg,([],[]))[1].append(k)
    for dg,(js,ks) in gr.items():
        total+=1
        if len(js)!=len(ks): unimod=False; continue
        M=[[Phi[i].get((k,j),{}).get(zero,0) for k in ks] for j in js]
        if abs(det(M))!=1: unimod=False
check("all %d constant blocks have determinant +-1"%total,unimod)
cert={"status":"CERTIFIED" if not fails else "FAILED","failed_checks":fails,
 "candidate":{"file":P.split('/')[-1],"sha256":shaF},"reference":{"file":OLD.split('/')[-1],"sha256":shaG},
 "lift_script_sha256":sha('p2_compmap.py'),"verify_script_sha256":sha(__file__),"blocks":total,
 "phi":{str(i):[[[k,list(m),c] for (k,m),c in sorted(el.items())] for el in phi[i]] for i in range(1,R)}}
json.dump(cert,open('compmap_cert.json','w'))
print("certificate sha256:",sha('compmap_cert.json'))
if fails: print("NOT CERTIFIED:",fails); sys.exit(1)
print("CERTIFIED: unimodular chain isomorphism candidate -> reference over ZZ[x]")
