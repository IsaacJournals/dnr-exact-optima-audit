import json,numpy as np,pandas as pd,scipy.stats as st,itertools,sys
OPT={'16':285.72,'33':139.55,'69':99.62}
rows=[json.loads(l) for f in ['results_low.jsonl','results_high.jsonl'] for l in open(f)]
df=pd.DataFrame(rows); df['hit']=df.apply(lambda r:r.best<=OPT[r.feeder]+0.01,axis=1)
df['gap']=df.apply(lambda r:100*(r.best-OPT[r.feeder])/OPT[r.feeder],axis=1)
def wilson(k,n,z=1.96):
    p=k/n; c=(p+z*z/(2*n))/(1+z*z/n); h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n); return c-h,c+h
out=[]
for (b,f,a),g in df.groupby(['budget','feeder','alg']):
    k=g.hit.sum(); lo,hi=wilson(k,len(g))
    out.append(dict(feeder=f,budget=b,alg=a,n=len(g),hits=k,hit_rate=round(k/len(g),3),wilson_lo=round(lo,3),wilson_hi=round(hi,3),mean_loss=round(g.best.mean(),2),sd=round(g.best.std(),2),worst=round(g.best.max(),2),median_gap_pct=round(g.gap.median(),3),evals_to_opt_median=g.first_hit.dropna().median() if g.first_hit.notna().any() else None,invalid_pct=round(100*(g.invalid/g.evals).mean(),1),unique_pct=round(100*(g.unique/g.evals).mean(),1)))
S=pd.DataFrame(out).sort_values(['feeder','budget','mean_loss']); S.to_csv('summary.csv',index=False); print(S.to_string(index=False))
# Friedman across algorithms, blocks = seed, per feeder x budget; Holm-corrected Wilcoxon vs best mean-rank; Vargha-Delaney A
res=[]
for (f,b),g in df.groupby(['feeder','budget']):
    P=g.pivot(index='seed',columns='alg',values='best'); fr=st.friedmanchisquare(*[P[c] for c in P])
    R=P.rank(axis=1).mean().sort_values(); top=R.index[0]
    ps=[]
    for a in R.index[1:]:
        try: p=st.wilcoxon(P[top],P[a]).pvalue; p=1.0 if np.isnan(p) else p
        except ValueError: p=1.0
        A=np.mean([(x<y)+0.5*(x==y) for x in P[top] for y in P[a]])
        ps.append([a,p,A])
    ps.sort(key=lambda r:r[1]); m=len(ps); adj=0
    for i,r in enumerate(ps): adj=max(adj,min(1,(m-i)*r[1])); r.append(adj)
    res.append(dict(feeder=f,budget=b,friedman_chi2=round(fr.statistic,2),friedman_p=fr.pvalue,mean_ranks=R.round(2).to_dict(),best=top,vs_best=[(a,round(p,4),round(h,4),round(A,2)) for a,p,A,h in ps]))
json.dump(res,open('tests.json','w'),indent=1,default=str)
for r in res: print(r['feeder'],r['budget'],'chi2',r['friedman_chi2'],'p=%.2e'%r['friedman_p'],r['mean_ranks']); [print('   ',x) for x in r['vs_best']]
