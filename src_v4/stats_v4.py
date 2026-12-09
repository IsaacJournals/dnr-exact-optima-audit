import json,numpy as np,pandas as pd,scipy.stats as st,sys
R='../results/'
OPT={'16':285.72,'33':139.55,'69':99.62}
rows=[json.loads(l) for f in ['results_low.jsonl','results_high.jsonl'] for l in open(R+f)]
df=pd.DataFrame(rows); df['feeder']=df.feeder.astype(str)
res=[]
for (f,b),g in df.groupby(['feeder','budget']):
    P=g.pivot(index='seed',columns='alg',values='best'); H=g.pivot(index='seed',columns='alg',values='first_hit')
    fr=st.friedmanchisquare(*[P[c] for c in P]); R_=P.rank(axis=1).mean()
    med=H.fillna(np.inf).median()           # median evaluations to optimum, failed runs = inf
    order=sorted(R_.index,key=lambda a:(round(R_[a],6),med[a],a)); top=order[0]
    tied=[a for a in order if abs(R_[a]-R_[top])<1e-9]
    ps=[]
    for a in order[1:]:
        d=P[top]-P[a]
        if np.all(d==0): p=1.0; nz=0
        else: p=st.wilcoxon(P[top],P[a],zero_method='wilcox').pvalue; nz=int((d!=0).sum())
        A=np.mean([(x<y)+0.5*(x==y) for x in P[top] for y in P[a]])
        ps.append([a,p,A,nz])
    ps.sort(key=lambda r:r[1]); m=len(ps); adj=0
    for i,r in enumerate(ps): adj=max(adj,min(1,(m-i)*r[1])); r.append(adj)
    res.append(dict(feeder=f,budget=int(b),chi2=round(fr.statistic,1),p=fr.pvalue,ranks=[(a,round(R_[a],2)) for a in order],tied=tied,
        med={a:(None if np.isinf(med[a]) else float(med[a])) for a in tied},best=top,
        vs_best=[(a,round(p,4),round(h,4),round(A,2),nz) for a,p,A,nz,h in ps]))
json.dump(res,open(sys.argv[1],'w'),indent=1)
for r in res:
    print(r['feeder'],r['budget'],r['chi2'],'%.1e'%r['p'],'best',r['best'],'tied',r['tied'],r['med'])
    print('   ranks',r['ranks']); print('   sig',[(a,h,A,nz) for a,p,h,A,nz in r['vs_best'] if h<0.05])
    print('   nonsig',[(a,h,A,nz) for a,p,h,A,nz in r['vs_best'] if h>=0.05])
