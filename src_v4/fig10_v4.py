import json,numpy as np,matplotlib,sys; matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'serif','font.size':8})
OPT={'16':285.72,'33':139.55,'69':99.62}; BUD={'16':1500,'33':5000,'69':15000}
ORD=['LLS','GA','DE','SHADE','GWO','PSO','GTO','IGTOA']
COL=dict(zip(ORD,['#000000','#1f77b4','#2ca02c','#17becf','#9467bd','#ff7f0e','#d62728','#8c564b']))
LSTY=dict(zip(ORD,['-','-','--','--','-.','-.',':',':']))
R=[json.loads(l) for l in open('results_trace.jsonl')]
H=[json.loads(l) for l in open('results_high.jsonl')]
FL=1e-3
fig,ax=plt.subplots(2,3,figsize=(16/2.54,12/2.54))
for i,f in enumerate(['16','33','69']):
    grid=np.unique(np.round(np.logspace(0,np.log10(BUD[f]),120)).astype(int))
    for a in ORD:
        M=[]
        for r in R:
            if r['feeder']!=f or r['alg']!=a: continue
            t=np.array(r['trace']); idx=np.searchsorted(t[:,0],grid,side='right')-1
            v=np.where(idx>=0,t[np.maximum(idx,0),1],np.nan); v=np.where(v>1e5,np.nan,v)
            M.append(100*(v-OPT[f])/OPT[f])
        M=np.maximum(np.array(M),FL)
        q1,med,q3=np.nanpercentile(M,[25,50,75],axis=0)
        ax[0,i].fill_between(grid,q1,q3,color=COL[a],alpha=0.10,lw=0)
        ax[0,i].plot(grid,med,LSTY[a],color=COL[a],label=a,lw=1)
        fh=np.array([r['first_hit'] if r['first_hit'] is not None else np.inf for r in H if str(r['feeder'])==f and r['alg']==a])
        ecdf=[(fh<=g).mean() for g in grid]
        ax[1,i].step(grid,ecdf,LSTY[a],color=COL[a],where='post',lw=1,label=a)
    ax[0,i].set_xscale('log'); ax[0,i].set_yscale('log'); ax[0,i].set_ylim(FL*0.8,200); ax[0,i].set_title(f'{f}-bus')
    ax[1,i].set_xscale('log'); ax[1,i].set_ylim(-0.02,1.02); ax[1,i].set_xlabel('Fitness evaluations')
    ax[0,i].set_yticks([1e-3,1e-2,1e-1,1,10,100]); ax[0,i].set_yticklabels(['0','0.01','0.1','1','10','100'])
ax[0,0].set_ylabel('Gap to optimum (%)\nmedian, IQR shaded'); ax[1,0].set_ylabel('Share of runs at optimum\n(ECDF)')
h,l=ax[1,2].get_legend_handles_labels(); fig.legend(h,l,ncol=8,fontsize=7,frameon=False,loc='lower center',handlelength=2.2,columnspacing=1.0)
for k,a_ in enumerate(ax.flat): a_.set_title('(%s) %s-bus'%('abcdef'[k],['16','33','69'][k%3]),fontsize=8)
plt.tight_layout(rect=(0,0.06,1,1)); plt.savefig(sys.argv[1]+'.png',dpi=300); plt.savefig(sys.argv[1]+'.pdf')
