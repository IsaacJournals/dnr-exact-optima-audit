import json,numpy as np,pandas as pd,scipy.stats as st,sys
V='../results/v4/'
R='../results/'
OPT={'16':285.72,'33':139.55,'69':99.62}
def wilson(k,n,z=1.96):
    p=k/n; c=(p+z*z/(2*n))/(1+z*z/n); h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n); return max(0,c-h),min(1,c+h)
def hu(x):  # round half up
    return int(np.floor(x+0.5))
out={}
# ---- 118 reference
import os
runs118={}
for k,fn in [('cold','misocp_118.json'),('warm','misocp_118_ws.json')]:
    if os.path.exists(V+fn): runs118[k]=json.load(open(V+fn))['118']
assert runs118, 'no 118 MISOCP result'
inc=min(runs118.values(),key=lambda c:c['bfs_kW'])
m118=dict(inc); m118['bound_kW']=max(c['bound_kW'] for c in runs118.values())
m118['gap']=(m118['obj_kW']-m118['bound_kW'])/m118['obj_kW']
m118['status']='optimal' if all(c['status']=='optimal' for c in runs118.values()) or m118['gap']<1e-6 else 'timelimit'
m118['runs']={k:dict(status=c['status'],sec=c['sec'],obj_kW=c['obj_kW'],bound_kW=c['bound_kW'],gap=c['gap'],nodes=c['nodes']) for k,c in runs118.items()}
m3={}
m3.update(json.load(open(V+'misocp_16_69.json'))); m3.update(json.load(open(V+'misocp_33.json')))
out['misocp_small']={f:dict(obj=m3[f]['obj_kW'],bfs=float(m3[f]['bfs_kW']),opens=m3[f]['opens'],sec=m3[f]['sec'],gap=m3[f]['gap'],status=m3[f]['status']) for f in m3}
out['misocp_118']=m118
# ---- runs
b=pd.concat([pd.read_json(V+f,lines=True,dtype={'feeder':str}) for f in ['results_v4b_part1.jsonl','results_v4b.jsonl','results_v4c.jsonl']],ignore_index=True)
best118=b[b.feeder=='118'].best.min()
ref118=float(m118['bfs_kW']) if m118 and m118.get('radial') else best118
OPT['118']=round(ref118,2); out['ref118']=ref118; out['best118_runs']=float(best118)
def first_hit(tr,target):
    for e,v in tr:
        if v<=target+0.01: return e
    return None
b['hit']=b.apply(lambda r:r.best<=OPT[r.feeder]+0.01,axis=1)
b['fh']=b.apply(lambda r:first_hit(r.trace,OPT[r.feeder]),axis=1)
rows=[]
for (mode,f,a,bud),g in b.groupby(['mode','feeder','alg','budget']):
    k=int(g.hit.sum()); lo,hi=wilson(k,len(g)); fh=g.fh.dropna()
    rows.append(dict(mode=mode,feeder=f,alg=a,budget=int(bud),n=len(g),hits=k,lo=round(100*lo),hi=round(100*hi),mean=g.best.mean(),sd=g.best.std(),worst=g.best.max(),
        medgap=float(np.median(100*(g.best-OPT[f])/OPT[f])),medfh=(hu(fh.median()) if len(fh) else None),medsec=float(g.sec.median()),
        open_best=g.loc[g.best.idxmin(),'open'], nfeas=int((g.best<1e5).sum()),
        median_loss=(float(g.best.median()) if g.best.median()<1e5 else None), worst_feas=(float(g.best[g.best<1e5].max()) if (g.best<1e5).any() else None)))
out['v4b']=rows
# ---- path vs sorted (720 + 720)
v=pd.read_json(V+'results_v4.jsonl',lines=True,dtype={'feeder':str}); v['hit']=v.apply(lambda r:r.best<=OPT[r.feeder]+0.01,axis=1)
ps=[]
for (mode,f,a),g in v.groupby(['mode','feeder','alg']):
    fh=g.first_hit.dropna(); ps.append(dict(mode=mode,feeder=f,alg=a,hits=int(g.hit.sum()),mean=g.best.mean(),medfh=(hu(fh.median()) if len(fh) else None),
        pf_med=float(g.pf.median()),pf_pct=float((100*g.pf/g.evals).median()),sec=float(g.sec.median())))
out['order']=ps
w=v[v['mode']=='path']; ig={}
for f in ['16','33','69']:
    P=w[w.feeder==f].pivot(index='seed',columns='alg',values='best'); I,G=P['IGTOA'],P['GTO']
    p=1.0 if ((I-G)==0).all() else float(st.wilcoxon(I,G).pvalue); hI=int((I<=OPT[f]+.01).sum()); hG=int((G<=OPT[f]+.01).sum())
    ig[f]=dict(p=p,hI=hI,hG=hG,fisher=float(st.fisher_exact([[hI,30-hI],[hG,30-hG]]).pvalue),A=float(np.mean([(a<c)+0.5*(a==c) for a in I for c in G])))
out['igtoa_path']=ig
s=v[v['mode']=='sorted']; out['cpu_sorted']=float(s.sec.sum()); out['cpu_by_feeder']=s.groupby('feeder').sec.sum().round(0).to_dict()
p=pd.read_json(V+'pf_to_hit.json'); p['feeder']=p.feeder.astype(str)
out['pf_to_hit']={f'{f}|{a}':dict(pf=float(g.pf_hit.median()),ms=float(1000*g.sec_hit.median()),n=len(g)) for (f,a),g in p.groupby(['feeder','alg'])}
# 118 statistics: Friedman + Holm-Wilcoxon vs best (by hits then mean), sorted-mode 8 + IGA,TS,LLSB
g118=b[(b.feeder=='118')]
g118=g118.assign(key=g118['alg'])
P=g118.pivot_table(index='seed',columns='key',values='best')
fr=st.friedmanchisquare(*[P[c] for c in P]); Rk=P.rank(axis=1).mean().sort_values(); top=Rk.index[0]
cmp=[]
for a in Rk.index[1:]:
    d=P[top]-P[a]; pv=1.0 if (d==0).all() else float(st.wilcoxon(P[top],P[a]).pvalue); A=float(np.mean([(x<y)+0.5*(x==y) for x in P[top] for y in P[a]])); cmp.append([a,pv,A])
cmp.sort(key=lambda r:(np.nan_to_num(r[1],nan=2.0))); adj=0
for i,r in enumerate(cmp): adj=max(adj,min(1,(len(cmp)-i)*r[1])); r.append(adj)
out['stats118']=dict(chi2=float(fr.statistic),p=float(fr.pvalue),ranks=Rk.round(2).to_dict(),top=top,cmp=cmp)
json.dump(out,open(V+'nums.json','w'),indent=1,default=lambda o: o.item() if hasattr(o,'item') else str(o))
print(json.dumps({k:out[k] for k in ['ref118','best118_runs','misocp_118','stats118']},indent=0,default=str)[:3000])
for r in rows:
    if r['budget'] in (15000,5000,30000) : print(r['mode'],r['feeder'],r['alg'],r['hits'],round(r['mean'],2),r['medfh'],round(r['medsec'],1))
