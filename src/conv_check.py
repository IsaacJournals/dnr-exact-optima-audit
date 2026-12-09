import sys,numpy as np; sys.path.insert(0,'.')
import feeders
def pfN(d,closed,N):
    adj={i:[] for i in d['nodes']}
    for k in closed: adj[d['fb'][k]].append((d['tb'][k],k)); adj[d['tb'][k]].append((d['fb'][k],k))
    s0=d['S0']; order=[s0]; par={s0:(None,None)}
    for u in order:
        for v,k in adj[u]:
            if v not in par: par[v]=(u,k); order.append(v)
    V=np.ones(d['nb'],complex); S=d['S']
    for it in range(N):
        Inode=np.conj(S/V).copy(); Ib={}
        for v in reversed(order[1:]):
            u,k=par[v]; Ib[k]=Inode[v]; Inode[u]+=Inode[v]
        Vn=V.copy()
        for v in order[1:]:
            u,k=par[v]; Vn[v]=Vn[u]-d['z'][k]*Ib[k]
        if np.max(abs(Vn-V))<1e-10:
            V=Vn; return it+1, sum(abs(Ib[k])**2*d['rpu'][k] for k in Ib)*d['base']*1000, min(abs(V[i]) for i in d['nodes'])
        V=Vn
    return None, None, min(abs(V[i]) for i in d['nodes'])
d=feeders.load('33'); z=np.load('landscape_33.npz'); L=d['L']
nan=np.where(np.isnan(z['loss']))[0]; ok=np.where(~np.isnan(z['loss']))[0]
rng=np.random.default_rng(0)
res=[]
for i in rng.choice(nan,40,replace=False):
    o=set(int(k)-1 for k in z['opens'][i]); cl=[k for k in range(L) if k not in o]
    res.append(pfN(d,cl,1000))
conv=[r for r in res if r[0]]
print('of 40 sampled nonconv: converge within 1000 it:',len(conv)); print('iters',[r[0] for r in conv][:20]); print('loss',[round(r[1],1) for r in conv][:20]); print('vmin',[round(r[2],3) for r in res][:20])
print('converged set: max loss',np.nanmax(z['loss']),'min vmin',np.nanmin(z['vmin']), 'max',np.nanmax(z['vmin']))
