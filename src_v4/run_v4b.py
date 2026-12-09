import sys,json,time,numpy as np; sys.path.insert(0,'.')
import feeders,algos,algos_v4,dnr
from run_v4 import path_loops
from multiprocessing import Pool
algos.ALGOS.update(IGA=algos_v4.IGA,TS=algos_v4.TS,LLSB=algos_v4.LLSB)
class PT(algos.Problem):
    def f(s,x):
        v=super().f(x)
        if not s.tr or v<s.tr[-1][1]-1e-12: s.tr.append([s.n,round(v,6)])
        return v
def load(fd,mode):
    if fd=='118':
        d=dnr.prep('case118zh.m'); d['L']=len(d['fb']); d['lp']=dnr.loops(d)
    else: d=feeders.load(fd)
    if mode=='path': d['lp']=path_loops(d)
    d['ties']=[k for k in range(len(d['st'])) if d['st'][k]==0]
    return d
D={}
def job(a):
    mode,fd,alg,seed,bud=a
    if (mode,fd) not in D: D[(mode,fd)]=load(fd,mode)
    P=PT(D[(mode,fd)],bud); P.target=None; P.tr=[]; P.ties=D[(mode,fd)]['ties']; rng=np.random.default_rng(1000*seed+7); t=time.perf_counter()
    try: algos.ALGOS[alg](P,rng)
    except StopIteration: pass
    return dict(mode=mode,feeder=fd,alg=alg,seed=seed,budget=bud,best=P.best,open=P.bestopen,evals=P.n,unique=len(P.cache),invalid=P.invalid,trace=P.tr,sec=round(time.perf_counter()-t,3))
if __name__=='__main__':
    spec=json.loads(sys.argv[2]); jobs=[]
    for s in spec:
        for f in s['feeders']:
            for a in s['algs']:
                for b in s['budgets'][f]:
                    jobs+= [(s['mode'],f,a,sd,b) for sd in range(30)]
    import os
    done=set()
    for fn in sys.argv[4:]:
        for l in open(fn): r=json.loads(l); done.add((r['mode'],r['feeder'],r['alg'],r['seed'],r['budget']))
    jobs=[j for j in jobs if j not in done]
    jobs.sort(key=lambda j:-j[4])
    with Pool(int(sys.argv[3])) as p, open(sys.argv[1],'w') as fh:
        for r in p.imap_unordered(job,jobs,chunksize=1): fh.write(json.dumps(r)+'\n'); fh.flush()
