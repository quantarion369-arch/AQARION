#!/usr/bin/env python3
import hashlib,json,platform,tempfile,time
from pathlib import Path
from itertools import combinations

def check(ok,msg):
    if not ok: raise RuntimeError(msg)
def add(p,q,scale=1):
    r=p.copy()
    for m,c in q.items():
        r[m]=r.get(m,0)+scale*c
        if not r[m]: del r[m]
    return r
def mul(p,q):
    r={}
    for a,c in p.items():
        for b,d in q.items():
            m=tuple(x+y for x,y in zip(a,b));r[m]=r.get(m,0)+c*d
    return {m:c for m,c in r.items() if c}
def audit(n):
    N=2*n+2;P=[];labels=[];masks=[];pos={};cols=[];edges=[]
    def m(A=0,C=0,E=(),B=()):
        v=[0]*N;v[0]=A;v[1]=C
        for i in E:v[2+i]+=1
        for i in B:v[2+n+i]+=1
        return tuple(v)
    def pp(*ix):return m(E=[i for i in range(n) if i not in ix])
    def gen(label,a,b):
        pos[label]=len(P);labels.append(label);P.append({a:1,b:-1})
        masks.append(sum(1<<(i-2) for i in range(2,N) if a[i]))
    for i in range(n):gen(('F',i),pp(i),m(A=1,B=[i]))
    for i in range(n):gen(('G',i),m(E=[i],B=[i]),m(A=1,C=1))
    for i,j in combinations(range(n),2):gen(('H',i,j),m(B=[i,j]),m(C=1,E=[k for k in range(n) if k not in (i,j)]))
    def F(i):return pos['F',i]
    def G(i):return pos['G',i]
    def H(i,j):return pos['H',min(i,j),max(i,j)]
    weights=(1,n-2)+(1,)*n+(n-2,)*n
    def degree(v):return sum(a*b for a,b in zip(v,weights))
    def put(tag,terms,edge,d):
        col={}
        for row,mon,c in terms:col[row]=add(col.get(row,{}),{mon:c})
        col={r:p for r,p in col.items() if p};image={}
        for row,p in col.items():
            image=add(image,mul(p,P[row]))
            for mon in p:check(degree(mon)+degree(next(iter(P[row])))==d,'SHIFT FAIL')
        check(not image,'COMPOSITION FAIL')
        cols.append({'label':tag,'degree':d,'entries':[{'row':r,'terms':[[list(mon),c] for mon,c in sorted(p.items())]} for r,p in sorted(col.items())]})
        edges.append(edge)
    for i in range(n-1):
        j=n-1;put(('A',i,j),[(F(i),m(E=[i]),1),(F(j),m(E=[j]),-1),(G(j),m(A=1),-1),(G(i),m(A=1),1)],(F(i),F(j)),n)
    for i in range(n):
        for j in range(n):
            if i==j:continue
            put(('B',i,j),[(F(i),m(B=[j]),1),(G(j),pp(i,j),-1),(H(i,j),m(A=1),1)],(F(i),G(j)),2*n-3)
            put(('C',i,j),[(G(i),m(B=[j]),1),(H(i,j),m(E=[i]),-1),(F(j),m(C=1),-1)],(G(i),H(i,j)),2*n-3)
    for i,j,k in combinations(range(n),3):
        for center,left,right in [(i,j,k),(j,i,k)]:
            tail=m(C=1,E=[x for x in range(n) if x not in (i,j,k)])
            put(('D',center,left,right),[(H(center,left),m(B=[right]),1),(H(center,right),m(B=[left]),-1),(G(left),tail,-1),(G(right),tail,1)],(H(center,left),H(center,right)),3*n-6)
    check(len(cols)==(n-1)*(n+1)*(n+3)//3,'COUNT FAIL')
    em=[masks[i]|masks[j] for i,j in edges]
    def root(par,i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    for i,j in combinations(range(len(P)),2):
        target=masks[i]|masks[j];par=list(range(len(P)))
        for (a,b),v in zip(edges,em):
            if v&target==v:par[root(par,a)]=root(par,b)
        check(root(par,i)==root(par,j),'GENERATION FAIL')
    for target in set(em):
        vs=[i for i,v in enumerate(masks) if v&target==v];par=list(range(len(P)))
        for i,j in combinations(vs,2):
            if masks[i]|masks[j]!=target:par[root(par,i)]=root(par,j)
        for (i,j),v in zip(edges,em):
            if v==target:
                check(root(par,i)!=root(par,j),'MINIMALITY FAIL')
                par[root(par,i)]=root(par,j)
        check(len({root(par,i) for i in vs})==1,'MISSING MULTIDEGREE RELATION')
    record={'n':n,'indexing':'ZERO BASED','variables':['A','C']+['E'+str(i) for i in range(n)]+['B'+str(i) for i in range(n)],'row_labels':labels,'generators':[[[list(mon),c] for mon,c in p.items()] for p in P],'columns':cols}
    result={'n':n,'rows':len(P),'columns':len(cols),'pair_tests':len(P)*(len(P)-1)//2,'status':'PASS'}
    return record,result

def main():
    dest=Path(tempfile.mkdtemp(prefix='AQARION_P2_D2_INLINE_',dir=Path.home()))
    start=time.time();results=[]
    for n in range(3,13):
        record,r=audit(n);results.append(r)
        (dest/('D2_n%d.json'%n)).write_text(json.dumps(record,separators=(',',':'))+'\n')
        print('n=%d d2=%dx%d composition/shifts/generation/minimality PASS'%(n,r['rows'],r['columns']),flush=True)
    data=Path(__file__).read_bytes();(dest/'p2_d2_inline.py').write_bytes(data)
    summary={'status':'PASS','governance':'FROZEN / EXACT / NO PROMOTION','source_sha256':hashlib.sha256(data).hexdigest(),'python':platform.python_version(),'platform':platform.platform(),'elapsed_seconds':round(time.time()-start,3),'results':results,'scope':'Finite polynomial and monomial-graph checks; uniform lifting uses the written proof; no full resolution or Lean certification'}
    (dest/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.iterdir()) if p.is_file()}
    (dest/'MANIFEST_SHA256.json').write_text(json.dumps(hashes,indent=2)+'\n')
    print('SOURCE_SHA256='+summary['source_sha256']);print('NEW_RESEARCH_DIRECTORY='+str(dest));print('FROZEN / EXACT / NO PROMOTION')
if __name__=='__main__':main()
