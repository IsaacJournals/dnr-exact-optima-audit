import sys,numpy as np,matplotlib; sys.path.insert(0,'.'); matplotlib.use('Agg'); import matplotlib.pyplot as plt
import feeders
plt.rcParams.update({'font.family':'serif','font.size':8})
SHIFT={('33',36):(0.95,-0.75),('33',37):(-0.35,0.15),('69',72):(1.6,-0.05),('69',71):(0.3,0.45),('69',69):(-0.45,0.15),('16',14):(0.25,0.0)}
OPT={'16':[7,8,16],'33':[7,9,14,32,37],'69':[14,57,61,69,70]}
def layout(d):
    L=d['L']; adj={i:[] for i in d['nodes']}
    for k in range(L):
        if d['st'][k]==1: a,b=int(d['fb'][k]),int(d['tb'][k]); adj[a].append((b,k)); adj[b].append((a,k))
    s0=d['S0']; pos={}; row=[0]
    def dfs(u,p,depth):
        ch=sorted([v for v,k in adj[u] if v!=p])
        # main chain first: child with largest subtree goes straight
        if not ch: pos[u]=(depth,row[0]); return
        sz={v:size(v,u) for v in ch}; ch=sorted(ch,key=lambda v:-sz[v])
        dfs(ch[0],u,depth+1); pos[u]=(depth,pos[ch[0]][1])
        for v in ch[1:]: row[0]+=1; dfs(v,u,depth+1)
    def size(u,p): return 1+sum(size(v,u) for v,k in adj[u] if v!=p)
    sys.setrecursionlimit(10000); dfs(s0,None,0); return pos
fig,axs=plt.subplots(3,1,figsize=(16/2.54,21/2.54),gridspec_kw={'height_ratios':[1,1.2,1.6]})
for ax,f in zip(axs,['16','33','69']):
    d=feeders.load(f); pos=layout(d); op=set(k-1 for k in OPT[f])
    for k in range(d['L']):
        a,b=int(d['fb'][k]),int(d['tb'][k]); (x1,y1),(x2,y2)=pos[a],pos[b]
        tie=d['st'][k]==0; opened=k in op
        if tie:
            col='tab:red' if opened else 'tab:green'
            P1=np.array([x1,-y1]);P2=np.array([x2,-y2]);M=(P1+P2)/2;D=P2-P1;Ln=np.hypot(*D)
            nrm=np.array([D[1],-D[0]])/Ln
            if nrm[1]<0: nrm=-nrm
            if abs(D[1])>abs(D[0]): nrm=np.array([abs(nrm[0]),nrm[1]])
            C=M+nrm*max(0.6,0.22*Ln); t=np.linspace(0,1,60)[:,None]
            B=(1-t)**2*P1+2*(1-t)*t*C+t**2*P2
            ax.plot(B[:,0],B[:,1],ls='--',color=col,lw=1.1,zorder=1)
            Q=0.25*P1+0.5*C+0.25*P2 if not opened else 0.25*P1+0.5*C+0.25*P2
            LQ=Q+np.array(SHIFT.get((f,k+1),(0,0)))
            if opened: ax.plot(*Q,'x',color='tab:red',ms=7,mew=2,zorder=5)
            ax.text(LQ[0]+(0.0),LQ[1]+(0.45 if opened else 0),f'T{k+1}',color=col,fontsize=6.5,fontweight='bold' if opened else 'normal',ha='center',va='center',bbox=dict(fc='white',ec='none',pad=0.4),zorder=4)
            continue
        else:
            if y1==y2: xs,ys=[x1,x2],[-y1,-y2]
            else: xs,ys=[x1,x1,x2],[-y1,-y2,-y2]
            ax.plot(xs,ys,color='tab:red' if opened else 'k',lw=1.0 if not opened else 1.3,ls=':' if opened else '-',zorder=1)
        if opened:
            mx,my=(x1+x2)/2,-(y1+y2)/2 if tie or y1==y2 else -y2
            if not tie and y1!=y2: mx=(x1+x2)/2
            ax.plot(mx,my,'x',color='tab:red',ms=7,mew=2,zorder=3); ax.text(mx,my+0.45,str(k+1),color='tab:red',ha='center',fontsize=7,fontweight='bold',bbox=dict(fc='white',ec='none',pad=0.3),zorder=4)
    down=set()
    for k in range(d['L']):
        if d['st'][k]==1:
            a,b=int(d['fb'][k]),int(d['tb'][k])
            if pos[a][1]!=pos[b][1]: down.add(a if pos[a][0]<pos[b][0] else b)
    for n,(x,y) in pos.items():
        ax.plot(x,-y,'o',ms=4 if n!=d['S0'] else 7,color='k' if n!=d['S0'] else 'tab:blue',zorder=2)
        if n in down: ax.text(x-0.12,-y-0.3,str(n+1),fontsize=5.5,ha='right',va='top',zorder=6,bbox=dict(fc='white',ec='none',pad=0.15))
        else: ax.text(x,-y-0.42,str(n+1),fontsize=5.5,ha='center',va='top',zorder=6,bbox=dict(fc='white',ec='none',pad=0.15))
    ax.set_title(f'{f}-bus feeder: exact optimum opens branches {", ".join(map(str,OPT[f]))}',fontsize=9)
    ax.axis('off'); ax.margins(0.03,0.15)
from matplotlib.lines import Line2D
h=[Line2D([],[],color='k',label='Closed sectionalising branch'),Line2D([],[],color='tab:green',ls='--',label='Tie branch Tk closed at optimum'),
   Line2D([],[],color='tab:red',ls=':',marker='x',label='Branch opened at optimum (number shown; Tk = tie)'),Line2D([],[],color='tab:blue',marker='o',ls='',label='Substation')]
fig.legend(handles=h,loc='lower center',ncol=2,frameon=False,fontsize=7.5)
plt.tight_layout(rect=(0,0.05,1,1)); plt.savefig('fig_sld.png',dpi=300); plt.savefig('fig_sld.pdf')
