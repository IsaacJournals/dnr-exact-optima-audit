import sys,json,time,numpy as np; sys.path.insert(0,'.')
import feeders,algos
from multiprocessing import Pool
OPT={'16':285.72,'33':139.55,'69':99.62}; BUD={'16':1500,'33':5000,'69':15000}
D={}
def job(a):
    fd,alg,seed,N=a
    if fd not in D: D[fd]=feeders.load(fd)
    P=algos.Problem(D[fd],BUD[fd]); P.target=OPT[fd]; rng=np.random.default_rng(1000*seed+7)
    try:
        if alg=='LLS' or N is None: algos.ALGOS[alg](P,rng)
        else: algos.ALGOS[alg](P,rng,N=N)
    except StopIteration: pass
    return dict(feeder=fd,alg=alg,seed=seed,N=N,budget=BUD[fd],best=P.best,first_hit=P.first_hit,trace=P.trace)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='trace': jobs=[(f,a,s,None) for f in ['16','33','69'] for a in algos.ALGOS for s in range(30)]; out='results_trace.jsonl'
    else: jobs=[(f,a,s,N) for f in ['33','69'] for a in ['GA','PSO','DE','SHADE','GWO','GTO','IGTOA'] for N in [10,50] for s in range(30)]; out='results_popsens.jsonl'
    open(out,'w').close()
    with Pool(4) as p, open(out,'a') as fh:
        for r in p.imap_unordered(job,jobs): fh.write(json.dumps(r)+'\n'); fh.flush()
