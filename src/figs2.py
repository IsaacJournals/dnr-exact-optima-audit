import json,numpy as np,pandas as pd,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'serif','font.size':9})
OPT={'16':285.72,'33':139.55,'69':99.62}; BUD={'16':1500,'33':5000,'69':15000}
ORD=['LLS','GA','DE','SHADE','GWO','PSO','GTO','IGTOA']
COL=dict(zip(ORD,['#000000','#1f77b4','#2ca02c','#17becf','#9467bd','#ff7f0e','#d62728','#8c564b']))
LSTY=dict(zip(ORD,['-','-','--','--','-.','-.',':',':']))
# 1 convergence
R=[json.loads(l) for l in open('results_trace.jsonl')]
conv={}
fig,ax=plt.subplots(1,3,figsize=(16/2.54,6/2.54))
for i,f in enumerate(['16','33','69']):
    grid=np.unique(np.round(np.logspace(0,np.log10(BUD[f]),120)).astype(int))
    for a in ORD:
        M=[]
        for r in R:
            if r['feeder']!=f or r['alg']!=a: continue
            t=np.array(r['trace']); cur=np.full(len(grid),np.nan)
            idx=np.searchsorted(t[:,0],grid,side='right')-1
            v=np.where(idx>=0,t[np.maximum(idx,0),1],np.nan); v=np.where(v>1e5,np.nan,v)
            M.append(100*(v-OPT[f])/OPT[f])
        M=np.array(M); med=np.nanmedian(M,axis=0); conv[(f,a)]=(grid,med,M)
        ax[i].plot(grid,np.maximum(med,1e-3),LSTY[a],color=COL[a],label=a,lw=1)
    ax[i].set_xscale('log'); ax[i].set_yscale('log'); ax[i].set_title(f'{f}-bus'); ax[i].set_xlabel('Fitness evaluations')
    ax[i].set_ylim(1e-3,200)
ax[0].set_ylabel('Median gap to optimum (%)'); ax[2].legend(fontsize=6.5,ncol=2,frameon=False)
plt.tight_layout(); plt.savefig('fig_conv.png',dpi=300); plt.savefig('fig_conv.pdf')
# conv table: median gap at 10%,25%,50%,100% budget
rows=[]
for f in ['16','33','69']:
    for a in ORD:
        grid,med,M=conv[(f,a)]
        row=dict(feeder=f,alg=a)
        for frac in [0.05,0.1,0.25,0.5,1.0]:
            j=np.searchsorted(grid,int(frac*BUD[f]),side='right')-1; row[f'gap@{frac}']=float(np.nanmedian(M[:,j])); row[f'hit@{frac}']=int(np.sum(M[:,j]<=100*0.01/OPT[f]))
        rows.append(row)
pd.DataFrame(rows).to_csv('conv_table.csv',index=False)
# determinism check vs results_high
H={(r['feeder'],r['alg'],r['seed']):r['best'] for r in map(json.loads,open('results_high.jsonl'))}
mism=sum(abs(H[(r['feeder'],r['alg'],r['seed'])]-r['best'])>1e-9 for r in R)
print('determinism mismatches',mism,'of',len(R))
# 2 landscape
st=json.load(open('landscape_stats.json')); AD=json.load(open('audit_detail.json'))
fig,ax=plt.subplots(1,3,figsize=(16/2.54,6/2.54))
for i,f in enumerate(['16','33','69']):
    l=np.load(f'landscape_{f}.npz')['loss']; l=l[~np.isnan(l)]
    ax[i].hist(l,bins=np.logspace(np.log10(l.min()*0.98),np.log10(l.max()),60),color='0.6')
    ax[i].set_xscale('log'); ax[i].set_yscale('log'); ax[i].axvline(l.min(),color='k',lw=1)
    ax[i].set_title(f'{f}-bus ({len(l):,} converged layouts)',fontsize=8); ax[i].set_xlabel('Active loss (kW)')
ax[0].set_ylabel('Number of layouts')
plt.tight_layout(); plt.savefig('fig_landscape.png',dpi=300); plt.savefig('fig_landscape.pdf')
# 3 voltage profiles
V=json.load(open('vprof.json'))
fig,ax=plt.subplots(1,3,figsize=(16/2.54,6/2.54))
for i,f in enumerate(['16','33','69']):
    n=np.arange(1,len(V[f]['base'])+1)
    ax[i].plot(n,V[f]['base'],'o-',ms=2,lw=0.8,color='0.5',label='Base layout'); ax[i].plot(n,V[f]['opt'],'s-',ms=2,lw=0.8,color='k',label='Exact optimum')
    ax[i].set_title(f'{f}-bus'); ax[i].set_xlabel('Bus (feeder order)')
ax[0].set_ylabel('Voltage magnitude (p.u.)'); ax[0].legend(fontsize=7,frameon=False)
plt.tight_layout(); plt.savefig('fig_vprof.png',dpi=300); plt.savefig('fig_vprof.pdf')
