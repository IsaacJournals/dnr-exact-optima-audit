import sys,numpy as np,json; sys.path.insert(0,'.')
import feeders,dnr
src=open('dnr.py').read(); 
def pfV(d,closed):
    adj={i:[] for i in d['nodes']}
    for k in closed: adj[d['fb'][k]].append((d['tb'][k],k)); adj[d['tb'][k]].append((d['fb'][k],k))
    s0=d['S0']; order=[s0]; par={s0:(None,None)}
    for u in order:
        for v,k in adj[u]:
            if v not in par: par[v]=(u,k); order.append(v)
    V=np.ones(d['nb'],complex); S=d['S']
    for it in range(50):
        Inode=np.conj(S/V).copy(); Ib={}
        for v in reversed(order[1:]):
            u,k=par[v]; Ib[k]=Inode[v]; Inode[u]+=Inode[v]
        Vn=V.copy()
        for v in order[1:]:
            u,k=par[v]; Vn[v]=Vn[u]-d['z'][k]*Ib[k]
        if np.max(abs(Vn-V))<1e-10: V=Vn;break
        V=Vn
    return abs(V)
OPT={'16':[7,8,16],'33':[7,9,14,32,37],'69':[14,57,61,69,70]}
out={}
for f in ['16','33','69']:
    d=feeders.load(f); L=d['L']
    base=[k for k in range(L) if d['st'][k]==1]; opt=[k for k in range(L) if k+1 not in OPT[f]]
    out[f]={'nodes':[int(i) for i in d['nodes']],'base':pfV(d,base)[d['nodes']].tolist(),'opt':pfV(d,opt)[d['nodes']].tolist()}
    # also branch data table
json.dump(out,open('vprof.json','w'))
for f in out: print(f,len(out[f]['base']),min(out[f]['base']),min(out[f]['opt']))
