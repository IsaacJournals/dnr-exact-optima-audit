import sys,json,time,numpy as np; sys.path.insert(0,'.')
import feeders,algos
from multiprocessing import Pool
OPT={'16':285.72,'33':139.55,'69':99.62}; import os
BUDS={'low':{'16':300,'33':1000,'69':3000},'high':{'16':1500,'33':5000,'69':15000}}
BUD=BUDS[os.environ.get('BUDGET','high')]
D={}
def job(a):
    fd,alg,seed=a
    if fd not in D: D[fd]=feeders.load(fd)
    P=algos.Problem(D[fd],BUD[fd]); P.target=OPT[fd]; rng=np.random.default_rng(1000*seed+7)
    t=time.time()
    try: algos.ALGOS[alg](P,rng)
    except StopIteration: pass
    return dict(budget=BUD[fd],feeder=fd,alg=alg,seed=seed,best=P.best,open=P.bestopen,evals=P.n,unique=len(P.cache),invalid=P.invalid,first_hit=P.first_hit,sec=round(time.time()-t,1))
if __name__=='__main__':
    fds=sys.argv[1].split(','); seeds=int(sys.argv[2]); algs=sys.argv[3].split(',') if len(sys.argv)>3 else list(algos.ALGOS)
    if fds==['16']: pass
    jobs=[(f,a,s) for f in fds for a in algs for s in range(seeds)]
    out=sys.argv[4] if len(sys.argv)>4 else 'results.jsonl'
    with Pool(4) as p, open(out,'a') as fh:
        for r in p.imap_unordered(job,jobs):
            fh.write(json.dumps(r)+'\n'); fh.flush()
