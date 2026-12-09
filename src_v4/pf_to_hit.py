# power-flow solves and wall-clock time until the first hit, for successful high-budget runs (deterministic re-run truncated at first_hit)
import sys,json,time,numpy as np; sys.path.insert(0,'.')
import run_v4 as R
import algos,feeders
H=[json.loads(l) for l in open('../results/results_high.jsonl')]
out=[]
class Hit(Exception): pass
class PH(algos.Problem):
    def f(s,x):
        v=super().f(x)
        if s.first_hit is not None:
            s.pfh=R.CNT['pf']; s.th=time.perf_counter(); raise Hit
        return v
D={f:feeders.load(f) for f in ['16','33','69']}
for r in H:
    if r['first_hit'] is None: continue
    f=str(r['feeder']); P=PH(D[f],r['budget']); P.target=R.OPT[f]; rng=np.random.default_rng(1000*r['seed']+7)
    R.CNT['uf']=R.CNT['pf']=0; t=time.perf_counter()
    try: algos.ALGOS[r['alg']](P,rng)
    except StopIteration: pass
    except Hit: pass
    assert P.first_hit==r['first_hit'],(r,P.first_hit)
    out.append(dict(feeder=f,alg=r['alg'],seed=r['seed'],first_hit=r['first_hit'],pf_hit=P.pfh,sec_hit=P.th-t))
json.dump(out,open(sys.argv[1],'w'))
