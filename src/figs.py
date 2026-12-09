import pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.edgecolor':'#999','axes.labelcolor':'#191919','xtick.color':'#666','ytick.color':'#666','axes.spines.top':False,'axes.spines.right':False})
B,O='#257de0','#f47230'
S=pd.read_csv('summary.csv'); order=['LLS','GA','DE','SHADE','GWO','PSO','GTO','IGTOA']
fig,axs=plt.subplots(1,3,figsize=(7.2,3.0),sharey=True)
for ax,f in zip(axs,[16,33,69]):
    s=S[S.feeder==f]; buds=sorted(s.budget.unique())
    for j,(b,c,lab) in enumerate(zip(buds,[B,O],['Low budget','High budget'])):
        t=s[s.budget==b].set_index('alg').loc[order]; y=np.arange(len(order))+(j-0.5)*0.28
        ax.errorbar(t.hit_rate*100,y,xerr=[(t.hit_rate-t.wilson_lo)*100,(t.wilson_hi-t.hit_rate)*100],fmt='o',ms=5,color=c,ecolor=c,elinewidth=1.5,capsize=0,label=f'{lab}')
    ax.set_title(f'{f}-bus',fontsize=9,color='#191919'); ax.set_xlim(-3,103); ax.grid(axis='x',color='#e6e6e6',lw=0.8); ax.set_axisbelow(True)
    ax.set_xlabel('Runs reaching exact optimum (%)')
axs[0].set_yticks(range(len(order))); axs[0].set_yticklabels(order); axs[0].invert_yaxis()
h,l=axs[0].get_legend_handles_labels(); fig.legend(h,l,loc='upper center',ncol=2,frameon=False,fontsize=8,bbox_to_anchor=(0.5,1.0))
fig.tight_layout(rect=(0,0,1,0.92)); fig.savefig('fig_success.png',dpi=300); fig.savefig('fig_success.pdf')
# audit figure: every non-reproduced entry
A=pd.read_csv('audit_results.csv'); A=A[A.verdict!='REPRODUCED'].reset_index(drop=True)
fig,ax=plt.subplots(figsize=(7.2,4.4)); y=np.arange(len(A))
for i,r in A.iterrows():
    ax.plot([r.exact_opt_kW],[i],marker='|',ms=12,color='#191919',mew=1.5,label='Exact optimum' if i==0 else None)
    ax.plot([r.reported_kW],[i],'o',color=O,ms=6,label='Reported' if i==0 else None)
    if pd.notna(r.recomputed_kW): ax.plot([min(r.recomputed_kW,215)],[i],'s',color=B,ms=6,label='Recomputed' if i==1 else None)
    if r.recomputed_kW>215: ax.annotate(f'{r.recomputed_kW:.0f} kW →',(215,i),xytext=(-8,-3),textcoords='offset points',ha='right',fontsize=7.5,color='#666')
    if pd.isna(r.recomputed_kW): ax.annotate('not radial' if r.verdict=='NON-RADIAL' else 'no power-flow solution',(r.reported_kW,i),xytext=(-8,-3),textcoords='offset points',ha='right',fontsize=7.5,color='#666')
ax.set_yticks(y); ax.set_yticklabels([f"{a.source} ({a.feeder})" for a in A.itertuples()],fontsize=8); ax.invert_yaxis(); ax.set_xlim(85,220)
ax.set_xlabel('Active power loss (kW)'); ax.grid(axis='x',color='#e6e6e6',lw=0.8); ax.set_axisbelow(True)
h,l=ax.get_legend_handles_labels(); fig.legend(h,l,loc='upper center',ncol=3,frameon=False,fontsize=8)
fig.tight_layout(rect=(0,0,1,0.94)); fig.savefig('fig_audit.png',dpi=300); fig.savefig('fig_audit.pdf')
