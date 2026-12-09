import sys,json,numpy as np,pandas as pd,networkx as nx; sys.path.insert(0,'.')
import feeders,dnr
A=pd.read_csv('audit_results.csv'); D={f:feeders.load(f) for f in ['33','69']}
LS={f:np.load(f'landscape_{f}.npz') for f in ['16','33','69']}
out=[]
for r in A.itertuples():
    f=str(r.feeder); d=D[f]; L=d['L']; o=[int(v)-1 for v in r.open.split()]
    cl=[k for k in range(L) if k not in o]
    G=nx.MultiGraph(); G.add_nodes_from(d['nodes'])
    for k in cl: G.add_edge(int(d['fb'][k]),int(d['tb'][k]))
    comps=list(nx.connected_components(G)); s0=d['S0']
    isl=[sorted(int(b)+1 for b in c) for c in comps if s0 not in c]
    cyc=len(cl)-len(d['nodes'])+len(comps)
    loss=LS[f]['loss']; ok=~np.isnan(loss)
    rec=r.recomputed_kW
    pct=None if pd.isna(rec) else round(100*np.mean(loss[ok]<rec-1e-6),2)
    nbelow_rep=int(np.sum(loss[ok]<r.reported_kW))
    # which loop has no open branch
    lp=d['lp']; unopened=[j+1 for j,l in enumerate(lp) if not any(k in o for k in l)]
    out.append(dict(source=r.source,feeder=f,open=r.open,radial=bool(dnr.is_tree(d,cl)),closed_loops=cyc,islanded_buses=isl,loops_without_open=unopened,recomputed=rec,rank_pct=pct,layouts_below_reported=nbelow_rep))
json.dump(out,open('audit_detail.json','w'),indent=1)
for x in out: print(x)
# landscape stats
st={}
for f in ['16','33','69']:
    l=LS[f]['loss']; ok=~np.isnan(l); lo=l[ok]
    st[f]=dict(n=int(len(l)),nonconv=int((~ok).sum()),min=float(lo.min()),p1=float(np.percentile(lo,1)),p10=float(np.percentile(lo,10)),median=float(np.median(lo)),p90=float(np.percentile(lo,90)),max=float(lo.max()),
      within1=int(np.sum(lo<=lo.min()*1.01)),within5=int(np.sum(lo<=lo.min()*1.05)),vmin_at_min=float(LS[f]['vmin'][ok][np.argmin(lo)]),
      top5=[(round(float(a),2),[int(v) for v in b]) for a,b in sorted(zip(lo,LS[f]['opens'][ok]),key=lambda t:t[0])[:5]])
json.dump(st,open('landscape_stats.json','w'),indent=1); print(json.dumps(st,indent=1))
