import sys,itertools,numpy as np,json; sys.path.insert(0,'.')
import feeders,dnr
from multiprocessing import Pool
def run(f):
    d=feeders.load(f); L=d['L']; seen=set(); out=[]
    for combo in itertools.product(*d['lp']):
        o=frozenset(combo)
        if len(o)<len(d['lp']) or o in seen: continue
        seen.add(o); cl=[k for k in range(L) if k not in o]
        if not dnr.is_tree(d,cl): continue
        r=dnr.pf(d,cl)
        out.append((r[0] if r else np.nan, r[1] if r else np.nan, sorted(k+1 for k in o)))
    loss=np.array([x[0] for x in out]); vmin=np.array([x[1] for x in out]); opens=np.array([x[2] for x in out])
    np.savez_compressed(f'landscape_{f}.npz',loss=loss,vmin=vmin,opens=opens)
    return f,len(out),int(np.isnan(loss).sum())
if __name__=='__main__':
    with Pool(3) as p:
        for r in p.imap_unordered(run,['16','33','69']): print(r,flush=True)
