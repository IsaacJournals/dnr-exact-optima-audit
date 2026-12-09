import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8})
NAVY='#1F4E79'; TEAL='#2A7F7F'; AMBER='#C07A1A'; GREY='#5A5A5A'
FILL={NAVY:'#DCE6F2',TEAL:'#D9EFEC',AMBER:'#F8E9D2',GREY:'#ECECEC','#7A2E2E':'#F3DEDE'}
RED='#7A2E2E'
def box(ax,x,y,w,h,title,body='',col=NAVY,fs=7.5,tfs=8.5):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02,rounding_size=0.12',fc=FILL[col],ec=col,lw=1.4))
    ax.add_patch(FancyBboxPatch((x,y+h-0.42),w,0.42,boxstyle='round,pad=0.02,rounding_size=0.12',fc=col,ec=col,lw=1.4))
    ax.text(x+w/2,y+h-0.21,title,ha='center',va='center',color='white',fontsize=tfs,fontweight='bold')
    if body: ax.text(x+w/2,y+(h-0.42)/2,body,ha='center',va='center',fontsize=fs,color='#1a1a1a',linespacing=1.35)
def arr(ax,p,q,col=GREY,rad=0.0,ls='-'):
    ax.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=11,color=col,lw=1.3,ls=ls,connectionstyle=f'arc3,rad={rad}'))
def band(ax,x,y,w,h,label,col):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02,rounding_size=0.15',fc='none',ec=col,lw=1.0,ls=(0,(4,3))))
    ax.text(x+0.12,y+h-0.12,label,ha='left',va='top',fontsize=7.5,color=col,fontweight='bold',style='italic')
def save(fig,name):
    fig.savefig(name+'.png',dpi=300,bbox_inches='tight'); fig.savefig(name+'.pdf',bbox_inches='tight'); plt.close(fig)
def canvas(w,h):
    fig,ax=plt.subplots(figsize=(w,h)); ax.set_xlim(0,w*1.6); ax.set_ylim(0,h*1.6); ax.axis('off'); return fig,ax

# ---------- Framework architecture ----------
fig,ax=canvas(6.8,5.4)  # 10.88 x 8.64
band(ax,0.1,6.45,10.6,2.1,'Layer 1  Inputs',GREY)
box(ax,0.4,6.6,6.2,1.45,'Feeder data','16-, 33- and 69-bus feeders (MATPOWER)\nline impedances, loads, tie branches',GREY)
box(ax,6.9,6.6,3.1,1.45,'Published results','8 open-access sources\n28 printed results',GREY,fs=7)
band(ax,0.1,3.95,10.6,2.35,'Layer 2  Common evaluation core',NAVY)
box(ax,0.4,4.1,3.0,1.75,'Topology','fundamental loops\nunion-find radiality\ntest (spanning tree)',NAVY)
box(ax,3.7,4.1,3.0,1.75,'Power flow','backward/forward sweep\ntol 1e-10, max 50 iter.\nNewton-Raphson check',NAVY)
box(ax,7.0,4.1,3.0,1.75,'Encoding','x in [0,1)^m: one open\nbranch per loop; penalty\n1e6 kW if infeasible',NAVY)
band(ax,0.1,1.35,10.6,2.45,'Layer 3  Analysis modules',TEAL)
box(ax,0.4,1.5,3.0,1.85,'A. Exact reference','enumerate 190 / 50,751\n/ 407,924 radial layouts\nexact optima, loss\nlandscape',TEAL)
box(ax,3.7,1.5,3.0,1.85,'B. Benchmark','8 optimisers, 30 seeds\n2 equal budgets\n(1,440 runs); Friedman,\nHolm-Wilcoxon, A12',TEAL)
box(ax,7.0,1.5,3.0,1.85,'C. Audit','re-simulate printed\nlayouts; five verdicts\nagainst the exact\noptimum',TEAL)
box(ax,0.4,0.0,9.6,1.1,'Outputs','exact optima  |  corrected base-paper results\nreliability ranking of optimisers  |  reporting checklist',AMBER,fs=7.5)
for xx in [1.9,5.2,8.5]: arr(ax,(xx,4.08),(xx,3.37)); arr(ax,(xx,1.48),(xx,1.12))
arr(ax,(3.5,6.58),(3.5,5.87))
ax.plot([10.02,10.35,10.35],[7.3,7.3,2.45],color=GREY,lw=1.3); arr(ax,(10.35,2.45),(10.02,2.45))
save(fig,'diag_framework')

# ---------- Enumeration flowchart ----------
fig,ax=canvas(4.4,6.2)  # 7.04 x 9.92
cx=3.52; bw=5.4
steps=[('Start','feeder data, tie branches, base tree',GREY),
       ('Build fundamental loops','one loop per tie branch L1 ... Lm',NAVY),
       ('Cartesian product','one branch per loop: 210 / 242,550 / 1,997,568',NAVY),
       ('Distinct-branch filter','discard sets with fewer than m open branches',NAVY),
       ('Remove duplicates','hash table of open-branch sets',NAVY),
       ('Radiality test (union-find)','spanning tree with |N| - 1 closed branches?',TEAL),
       ('Power flow (Algorithm 1)','backward/forward sweep; non-converged = infeasible',TEAL),
       ('Exact optimum and landscape','190 / 50,751 / 407,924 radial layouts',AMBER)]
h=0.95; gap=0.28; y=9.92-h-0.05
ys=[]
for t,b,c in steps:
    box(ax,cx-bw/2,y,bw,h,t,b,c,fs=7,tfs=8); ys.append(y); y-=h+gap
for i in range(len(ys)-1): arr(ax,(cx,ys[i]-0.01),(cx,ys[i+1]+h+0.01))
ax.text(cx+bw/2+0.08,ys[5]+0.3,'no: reject',fontsize=6.5,color=RED,va='center')
save(fig,'diag_enum')

# ---------- Audit workflow ----------
fig,ax=canvas(7.4,4.4)  # 11.84 x 7.04
ax.set_xlim(0,12.9)
box(ax,0.2,5.6,3.4,1.25,'1. Identify','OpenAlex search\nopen-access, base case',GREY,fs=7)
box(ax,4.2,5.6,3.4,1.25,'2. Include','layout and loss printed\nbase loss within 1%',GREY,fs=7)
box(ax,8.2,5.6,3.4,1.25,'3. Extract','8 sources, 28 results\n(20 proposed, 8 cited)',GREY,fs=7)
arr(ax,(3.62,6.2),(4.18,6.2)); arr(ax,(7.62,6.2),(8.18,6.2))
box(ax,3.6,3.85,4.6,1.3,'4. Re-simulate','Baran-Wu numbering, radiality test,\nAlgorithm 1, compare with exact optimum',NAVY,fs=7)
arr(ax,(9.9,5.58),(8.22,4.5),rad=-0.25)
labels=[('Loss > 1.5% below\nexact optimum?','Impossible'),('Layout not a\nspanning tree?','Non-radial'),('Two losses for\nsame layout?','Inconsistent'),('|recomputed - reported|\n> 1.5%?','Mismatch')]
x0=0.2; dw=2.2; st=2.75
for i,(q,v) in enumerate(labels):
    xx=x0+i*st
    ax.add_patch(FancyBboxPatch((xx,1.9),dw,1.25,boxstyle='round,pad=0.02,rounding_size=0.3',fc='white',ec=NAVY,lw=1.2))
    ax.text(xx+dw/2,2.52,q,ha='center',va='center',fontsize=6.4)
    ax.add_patch(FancyBboxPatch((xx+0.1,0.35),dw-0.2,0.7,boxstyle='round,pad=0.02,rounding_size=0.15',fc=FILL[RED],ec=RED,lw=1.2))
    ax.text(xx+dw/2,0.7,v,ha='center',va='center',fontsize=7.5,fontweight='bold',color=RED)
    arr(ax,(xx+dw/2,1.88),(xx+dw/2,1.07),col=RED); ax.text(xx+dw/2+0.08,1.45,'yes',fontsize=6.5,color=RED)
    if i<3: arr(ax,(xx+dw+0.03,2.52),(xx+st-0.03,2.52)); ax.text(xx+dw+0.27,2.62,'no',fontsize=6.5,ha='center')
arr(ax,(4.5,3.83),(1.3,3.17),rad=0.12)
xr=x0+3*st+dw+0.15
ax.add_patch(FancyBboxPatch((xr+0.35,2.17),1.45,0.7,boxstyle='round,pad=0.02,rounding_size=0.15',fc='#DDEFD9',ec='#2E6B2E',lw=1.2))
ax.text(xr+1.07,2.52,'Reproduced',ha='center',va='center',fontsize=7.5,fontweight='bold',color='#2E6B2E')
arr(ax,(xr-0.12,2.52),(xr+0.33,2.52),col='#2E6B2E'); ax.text(xr+0.1,2.62,'no',fontsize=6.5,color='#2E6B2E',ha='center')
save(fig,'diag_audit')

# ---------- Benchmark protocol ----------
fig,ax=canvas(6.6,3.3)  # 10.56 x 5.28
box(ax,0.2,3.4,2.4,1.7,'Feeders','16-, 33-, 69-bus\nsame loop encoding\nand power flow',GREY,fs=7)
box(ax,2.95,3.4,2.4,1.7,'Optimisers','GA, PSO, DE, SHADE\nGWO, GTO, IGTOA, LLS\npopulation 30',NAVY,fs=7)
box(ax,5.7,3.4,2.4,1.7,'Budgets','low: 300 / 1,000 / 3,000\nhigh: 1,500 / 5,000 /\n15,000 evaluations',NAVY,fs=7)
box(ax,8.45,3.4,1.95,1.7,'Seeds','30 per case\nPCG64,\n1000s + 7',NAVY,fs=7)
box(ax,0.2,0.9,3.1,1.9,'Main benchmark','3 x 8 x 2 x 30\n= 1,440 runs\nbest loss, gap to optimum,\nevaluations to optimum',TEAL,fs=7)
box(ax,3.7,0.9,3.1,1.9,'Additional runs','720 convergence traces\n(determinism check)\n840 population-size runs\n(N = 10, 50)',TEAL,fs=7)
box(ax,7.2,0.9,3.2,1.9,'Statistics','Wilson 95% CI of success\nFriedman test\nHolm-Wilcoxon, Vargha-\nDelaney A12, Fisher exact',AMBER,fs=7)
for xx in [1.4,4.15,6.9,9.42]: ax.plot([xx,xx],[3.38,3.1],color=GREY,lw=1.3)
ax.plot([1.4,9.42],[3.1,3.1],color=GREY,lw=1.3)
arr(ax,(1.75,3.1),(1.75,2.82)); arr(ax,(5.25,3.1),(5.25,2.82))
arr(ax,(6.82,1.85),(7.18,1.85),col=TEAL); arr(ax,(1.75,0.88),(8.8,0.88),col=TEAL,rad=0.12)
ax.text(5.28,0.12,'every fitness call counts towards the budget, including repeated and non-radial layouts',ha='center',fontsize=6.8,style='italic',color=GREY)
save(fig,'diag_bench')

# ---------- Graphical abstract (separate file) ----------
fig,ax=canvas(8.0,3.6)  # 12.8 x 5.76
box(ax,0.2,1.2,3.7,4.0,'Problem','Published DNR results on\nstandard feeders cannot be\nchecked: no exact reference,\nunequal budgets, few seeds',GREY,fs=8)
box(ax,4.55,1.2,3.7,4.0,'Approach','Exhaustive enumeration\n190 / 50,751 / 407,924 layouts\nAudit of 28 published results\n8 optimisers, 1,440 runs\nequal evaluation budgets',NAVY,fs=8)
box(ax,8.9,1.2,3.7,4.0,'Findings','Exact optima 285.72 / 139.55\n/ 99.62 kW\n15 of 28 results reproduced\n4 impossible, 2 non-radial\nLLS: optimum in all 180 runs\n(both budgets)',TEAL,fs=8)
arr(ax,(3.92,3.2),(4.53,3.2)); arr(ax,(8.27,3.2),(8.88,3.2))
ax.add_patch(FancyBboxPatch((0.2,0.05),12.4,0.8,boxstyle='round,pad=0.02,rounding_size=0.15',fc=FILL[AMBER],ec=AMBER,lw=1.3))
ax.text(6.4,0.45,'Exact optima expose irreproducible results in distribution network reconfiguration',ha='center',va='center',fontsize=9,fontweight='bold',color='#5a3a08')
save(fig,'graphical_abstract')
print('ok')
