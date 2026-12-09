import sys,csv,itertools,json; sys.path.insert(0,'.')
import feeders,dnr
D={'33':feeders.load('33'),'69':feeders.load('69')}
TIES={'33':[33,34,35,36,37],'69':[69,70,71,72,73]}
rows=list(csv.DictReader(open('../results/audit_results.csv')))
def ev(f,o):
    d=D[f]
    if len(set(o))!=5 or min(o)<1 or max(o)>d['L']: return None
    oo=[v-1 for v in o]; cl=[k for k in range(d['L']) if k not in oo]
    if not dnr.is_tree(d,cl): return 'NR'
    r=dnr.pf(d,cl); return round(r[0],2) if r else 'NC'
out=[]
for r in rows:
    if not (r['verdict'].startswith('MISMATCH') or r['verdict'].startswith('NON-RADIAL')): continue
    f=r['feeder']; o=list(map(int,r['open'].split())); rep=float(r['reported_kW'])
    alts={'+1 (0-based source)':[v+1 for v in o],'-1':[v-1 for v in o]}
    T=TIES[f]
    for p in itertools.permutations(T):
        if p==tuple(T): continue
        m=dict(zip(T,p)); alts['ties '+''.join(str(x-T[0]) for x in p)]=[m.get(v,v) for v in o]
    res={}
    for k,a in alts.items():
        v=ev(f,a); res[k]=v
    radial=[k for k,v in res.items() if isinstance(v,float)]
    match=[(k,res[k]) for k in radial if abs(res[k]-rep)/rep<=0.015]
    out.append(dict(src=r['source'],f=f,open=o,rep=rep,verdict=r['verdict'],n_alt=len(alts),n_radial=len(radial),matches=match,
      pm1={k:res[k] for k in ['+1 (0-based source)','-1']}))
for x in out: print(json.dumps(x))
json.dump(out,open(sys.argv[1],'w'),indent=1)
