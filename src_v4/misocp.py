# Exact minimum-loss reconfiguration by mixed-integer SOCP (branch flow model, Farivar-Low / Jabr type)
# solved with SCIP (open source). The layout returned is re-solved with the BFS of dnr.py.
import sys,time,json,numpy as np; sys.path.insert(0,'.')
import dnr
from pyscipopt import Model,quicksum
def load(name):
    if name=='118':
        d=dnr.prep('case118zh.m'); d['L']=len(d['fb']); d['lp']=dnr.loops(d); return d
    import feeders; return feeders.load(name)
def solve(d,tlim=3600,vlo=0.5,threads=1):
    L=d['L']; N=d['nodes']; S0=d['S0']; fb,tb=d['fb'],d['tb']
    r=d['z'].real; x=d['z'].imag; p=d['S'].real; q=d['S'].imag
    # loads of merged slack nodes are zero in these feeders
    m=Model(); m.hideOutput(); m.setParam('limits/time',tlim); m.setParam('limits/gap',1e-7); m.setParam('numerics/feastol',1e-8)
    M=2.0*max(1.0,abs(p).sum()+abs(q).sum()); Ml=M*M/(vlo**2)
    y={k:m.addVar(vtype='B',name=f'y{k}') for k in range(L)}
    P={k:m.addVar(lb=-M,ub=M,name=f'P{k}') for k in range(L)}
    Q={k:m.addVar(lb=-M,ub=M,name=f'Q{k}') for k in range(L)}
    l={k:m.addVar(lb=0,ub=Ml,name=f'l{k}') for k in range(L)}
    v={i:m.addVar(lb=vlo**2,ub=1.1**2,name=f'v{i}') for i in N}
    F={k:m.addVar(lb=-len(N),ub=len(N),name=f'F{k}') for k in range(L)}   # single-commodity connectivity flow
    m.addCons(v[S0]==1.0)
    for k in range(L):
        m.addCons(P[k]<=M*y[k]); m.addCons(P[k]>=-M*y[k]); m.addCons(Q[k]<=M*y[k]); m.addCons(Q[k]>=-M*y[k])
        m.addCons(l[k]<=Ml*y[k]); m.addCons(F[k]<=len(N)*y[k]); m.addCons(F[k]>=-len(N)*y[k])
        i,j=fb[k],tb[k]; z2=r[k]**2+x[k]**2
        e=v[j]-v[i]+2*(r[k]*P[k]+x[k]*Q[k])-z2*l[k]
        m.addCons(e<=2.0*(1-y[k])); m.addCons(e>=-2.0*(1-y[k]))
        m.addCons(P[k]*P[k]+Q[k]*Q[k]<=v[i]*l[k])
    m.addCons(quicksum(y.values())==len(N)-1)
    for n in N:
        if n==S0: continue
        inn=[k for k in range(L) if tb[k]==n]; out=[k for k in range(L) if fb[k]==n]
        m.addCons(quicksum(P[k]-r[k]*l[k] for k in inn)-quicksum(P[k] for k in out)==p[n])
        m.addCons(quicksum(Q[k]-x[k]*l[k] for k in inn)-quicksum(Q[k] for k in out)==q[n])
        m.addCons(quicksum(F[k] for k in inn)-quicksum(F[k] for k in out)==1)
    m.setObjective(quicksum(r[k]*l[k] for k in range(L)),'minimize')
    t=time.time(); m.optimize(); sec=time.time()-t
    st=m.getStatus(); base=d['base']*1e3  # p.u. -> kW
    opens=sorted(k+1 for k in range(L) if m.getVal(y[k])<0.5)
    cl=[k for k in range(L) if k+1 not in opens]; rad=dnr.is_tree(d,cl); bfs=dnr.pf(d,cl) if rad else None
    return dict(status=st,sec=round(sec,1),obj_kW=m.getObjVal()*base,bound_kW=m.getDualbound()*base,gap=m.getGap(),
                opens=opens,radial=rad,bfs_kW=(bfs[0] if bfs else None),bfs_vmin=(bfs[1] if bfs else None),nodes=m.getNNodes())
if __name__=='__main__':
    out={}
    for f in sys.argv[2].split(','):
        d=load(f); r=solve(d,tlim=float(sys.argv[3]) if len(sys.argv)>3 else 3600); out[f]=r; print(f,r,flush=True)
    json.dump(out,open(sys.argv[1],'w'),indent=1,default=str)
