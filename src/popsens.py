import json,pandas as pd,numpy as np
OPT={'33':139.55,'69':99.62}
R=pd.DataFrame([json.loads(l) for l in open('results_popsens.jsonl')]).drop(columns='trace')
R['hit']=R.apply(lambda r:r.best<=OPT[r.feeder]+0.01,axis=1)
H=pd.DataFrame([json.loads(l) for l in open('results_high.jsonl')]); H=H[H.feeder.isin(['33','69'])&(H.alg!='LLS')].copy(); H['N']=30
H['hit']=H.apply(lambda r:r.best<=OPT[r.feeder]+0.01,axis=1)
D=pd.concat([R[['feeder','alg','N','seed','best','hit']],H[['feeder','alg','N','seed','best','hit']]])
D['N']=D.N.astype(int)
S=D.groupby(['feeder','alg','N']).agg(hits=('hit','sum'),mean=('best','mean'),sd=('best','std')).reset_index()
S.to_csv('popsens_summary.csv',index=False)
print(S.pivot_table(index=['feeder','alg'],columns='N',values='hits'))
