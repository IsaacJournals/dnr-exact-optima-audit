# Re-run the high-budget benchmark with counters (union-find checks, power-flow solves, wall-clock),
# under the published loop ordering ('sorted') and a path-ordered loop ordering ('path').
import sys,json,time,numpy as np,networkx as nx; sys.path.insert(0,'.')
import feeders,algos,dnr
from multiprocessing import Pool
OPT={'16':285.72,'33':139.55,'69':99.62}; BUD={'16':1500,'33':5000,'69':15000}
CNT={'uf':0,'pf':0}
_tree,_pf=dnr.is_tree,dnr.pf
def tree_c(d,cl): CNT['uf']+=1; return _tree(d,cl)
def pf_c(d,cl): CNT['pf']+=1; return _pf(d,cl)
dnr.is_tree=tree_c; dnr.pf=pf_c
def path_loops(d):
    T=nx.Graph()
    for k in range(len(d['fb'])):
        if d['st'][k]==1: T.add_edge(d['fb'][k],d['tb'][k],k=k)
    res=[]
    for k in range(len(d['fb'])):
        if d['st'][k]==0:
            p=nx.shortest_path(T,d['fb'][k],d['tb'][k]); res.append([T[a][b]['k'] for a,b in zip(p,p[1:])]+[k])
    return res
D={}
def job(a):
    mode,fd,alg,seed=a
    if (mode,fd) not in D:
        d=feeders.load(fd)
        if mode=='path': d['lp']=path_loops(d)
        D[(mode,fd)]=d
    P=algos.Problem(D[(mode,fd)],BUD[fd]); P.target=OPT[fd]; rng=np.random.default_rng(1000*seed+7)
    CNT['uf']=CNT['pf']=0; t=time.perf_counter()
    try: algos.ALGOS[alg](P,rng)
    except StopIteration: pass
    return dict(mode=mode,feeder=fd,alg=alg,seed=seed,best=P.best,evals=P.n,unique=len(P.cache),invalid=P.invalid,first_hit=P.first_hit,uf=CNT['uf'],pf=CNT['pf'],sec=round(time.perf_counter()-t,3))
if __name__=='__main__':
    jobs=[(m,f,a,s) for m in ['sorted','path'] for f in ['16','33','69'] for a in algos.ALGOS for s in range(30)]
    with Pool(4) as p, open(sys.argv[1],'w') as fh:
        for r in p.imap_unordered(job,jobs,chunksize=4): fh.write(json.dumps(r)+'\n'); fh.flush()
