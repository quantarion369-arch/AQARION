#!/usr/bin/env python3
import csv,hashlib,json,math,platform,tempfile,time
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

def need(ok,msg):
    if not ok: raise RuntimeError(msg)

def rank_integer(columns,n):
    a=[[int(v[i]) for v in columns] for i in range(n)]
    row=0
    for j in range(len(columns)):
        p=next((i for i in range(row,n) if a[i][j]),None)
        if p is None: continue
        a[row],a[p]=a[p],a[row]
        for i in range(row+1,n):
            c=a[i][j]
            if not c: continue
            b=a[row][j]
            a[i]=[b*x-c*y for x,y in zip(a[i],a[row])]
            g=0
            for x in a[i]: g=math.gcd(g,abs(x))
            if g>1: a[i]=[x//g for x in a[i]]
        row+=1
        if row==n: break
    return row

def insert(basis,v):
    w=list(map(Q,v))
    for j,b in sorted(basis.items()):
        c=w[j]
        if c: w=[x-c*y for x,y in zip(w,b)]
    j=next((i for i,x in enumerate(w) if x),None)
    if j is None: return False
    c=w[j];basis[j]=[x/c for x in w]
    return True

def closure(F,obs):
    n=len(F);basis={};accepted=[];raw=[]
    def append(v):
        raw.append(v)
        if insert(basis,v): accepted.append(v)
    for v in obs: append(v)
    dims=[len(basis)];front=obs;defects=[]
    need(rank_integer(raw,n)==len(basis),'INITIAL RANK DISAGREEMENT')
    for _ in range(n+1):
        front=[[v[F[i]] for i in range(n)] for v in front]
        before=len(basis)
        for v in front: append(v)
        need(rank_integer(raw,n)==len(basis),'RANK METHODS DISAGREE')
        d=len(basis)-before;defects.append(d)
        need(d<= (dims[0] if len(defects)==1 else defects[-2]),'INCREASING DEFECT')
        if not d:
            for v in accepted:
                probe={j:b[:] for j,b in basis.items()}
                need(not insert(probe,[v[F[i]] for i in range(n)]),'NOT INVARIANT')
            return {'dimensions':dims,'defects':defects,'dimension':len(basis),'basis_columns':accepted,'raw_count':len(obs),'redundancy':len(obs)-dims[0]}
        dims.append(len(basis))
    raise RuntimeError('NO STABILIZATION')

def indicators(n,mask):
    return [[int(i==a) for i in range(n)] for a in range(n) if mask>>a&1]

def singleton_dimension(F,a):
    seen={};y=a
    while y not in seen:
        seen[y]=len(seen);y=F[y]
    p=len(seen) if y==a else 0
    H=0
    for x in range(len(F)):
        used=set();q=0;y=x
        while y!=a and y not in used:
            used.add(y);y=F[y];q+=1
        if y==a: H=max(H,q)
    return max(p,H+1) if p else H+1

def chain(p,h):
    return [(i+1)%p for i in range(p)]+[0 if j==1 else p+j-2 for j in range(1,h+1)]

def chain_prediction(p,h,mask):
    cyc=[i for i in range(p) if mask>>i&1]
    tree=[j for j in range(1,h+1) if mask>>(p+j-1)&1]
    if not cyc: return h-min(tree)+1
    d=max(cyc);base=max(p,h+d+1)
    if not tree: return base
    j=min(tree);blocked=max(0,min(h,p-d-1)-j+1)
    return base+blocked

def coordinates(columns,v):
    d=len(columns);n=len(v)
    a=[[Q(columns[j][i]) for j in range(d)]+[Q(v[i])] for i in range(n)]
    r=0
    for j in range(d):
        p=next((i for i in range(r,n) if a[i][j]),None)
        need(p is not None,'DEPENDENT EXPORTED BASIS')
        a[r],a[p]=a[p],a[r];q=a[r][j]
        a[r]=[x/q for x in a[r]]
        for i in range(n):
            if i!=r:
                q=a[i][j]
                if q:a[i]=[x-q*y for x,y in zip(a[i],a[r])]
        r+=1
    need(all(not any(row[:d]) and not row[d] for row in a[d:]),'OUTSIDE SPAN')
    return [a[j][-1] for j in range(d)]

def example(name,F,obs):
    r=closure(F,obs);basis=r['basis_columns']
    columns=[coordinates(basis,[v[F[i]] for i in range(len(F))]) for v in basis]
    r.update({'name':name,'transition':F,'initial_observables':obs,'restricted_U_columns':[[str(x) for x in col] for col in columns]})
    return r

def run(csv_writer=None):
    results=[]
    for n in range(1,5):
        cases=0;singles=0
        for F in product(range(n),repeat=n):
            for mask in range(1,1<<n):
                r=closure(F,indicators(n,mask));cases+=1
                if mask.bit_count()==1:
                    a=mask.bit_length()-1;expected=singleton_dimension(F,a)
                    need(r['dimension']==expected,'SINGLETON FORMULA FAIL');singles+=1
                if csv_writer:csv_writer.writerow(['all_maps',n,json.dumps(F),mask,json.dumps(r['dimensions']),json.dumps(r['defects']),r['dimension'],''])
        results.append({'suite':'all_maps_all_nonempty_indicator_dictionaries','n':n,'cases':cases,'singleton_formula_checks':singles})
        print('ALL MAPS n=%d dictionaries=%d: two exact rank methods, invariance, growth PASS'%(n,cases),flush=True)
    for n in range(1,8):
        cases=0
        for p in range(1,n+1):
            h=n-p;F=chain(p,h)
            for mask in range(1,1<<n):
                r=closure(F,indicators(n,mask));expected=chain_prediction(p,h,mask)
                need(r['dimension']==expected,'CHAIN FORMULA FAIL '+str((p,h,mask,r['dimension'],expected)))
                if csv_writer:csv_writer.writerow(['cycle_chain',n,json.dumps(F),mask,json.dumps(r['dimensions']),json.dumps(r['defects']),r['dimension'],expected])
                cases+=1
        results.append({'suite':'cycle_chain_all_nonempty_indicator_dictionaries','n':n,'cases':cases})
        print('CYCLE+CHAIN n=%d dictionaries=%d: multi-indicator formula PASS'%(n,cases),flush=True)
    e=lambda n,i:[int(j==i) for j in range(n)]
    examples=[example('same_D_small',[2,0,2],[e(3,0)]),example('same_D_large',[1,0,1],[e(3,0)]),example('same_profile_cycle',[1,2,0],[e(3,0)]),example('same_profile_transient',[1,2,2],[e(3,2)]),example('redundant_dictionary',[0,0,2,2],[e(4,0),e(4,2),[1,0,1,0]]),example('linear_vs_partition',[1,2,3,0],[[1,1,1,1],[1,1,0,0]])]
    need(examples[0]['dimension']==2 and examples[1]['dimension']==3,'SAME-D COUNTEREXAMPLE FAIL')
    need(examples[2]['defects']==examples[3]['defects']==[1,1,0],'PROFILE COUNTEREXAMPLE FAIL')
    need(examples[4]['redundancy']==1,'REDUNDANCY CHECK FAIL')
    return results,examples

def main():
    dest=Path(tempfile.mkdtemp(prefix='AQARION_MULTI_CLOSURE_',dir=Path.home()))
    start=time.time()
    with (dest/'CASES.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['suite','n','transition','dictionary_bitmask','dimensions','defects','closure_dimension','predicted_dimension'])
        results,examples=run(w)
    raw=Path(__file__).read_bytes();(dest/'multi_closure_audit.py').write_bytes(raw)
    (dest/'EXAMPLES.json').write_text(json.dumps(examples,indent=2)+'\n')
    summary={'status':'PASS','governance':'FROZEN / EXACT / NO PROMOTION','source_sha256':hashlib.sha256(raw).hexdigest(),'python':platform.python_version(),'platform':platform.platform(),'elapsed_seconds':round(time.time()-start,3),'results':results,'total_dictionary_cases':sum(r['cases'] for r in results),'scope':['Exact rational column elimination cross-checked by integer row elimination','Single-cycle single-chain final-dimension formula, all tested dictionaries','Full growth profiles computed, not a closed-form profile theorem','No original receipts read or modified','No novelty, Lean, memory-realization, or general branching multi-indicator classification certified']}
    (dest/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
    manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.iterdir()) if p.is_file()}
    (dest/'MANIFEST_SHA256.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('ALL FINITE CHECKS PASSED');print('TOTAL DICTIONARY CASES:',summary['total_dictionary_cases'])
    print('SOURCE_SHA256='+summary['source_sha256']);print('NEW_RESEARCH_DIRECTORY='+str(dest));print('FROZEN / EXACT / NO PROMOTION')
if __name__=='__main__': main()
