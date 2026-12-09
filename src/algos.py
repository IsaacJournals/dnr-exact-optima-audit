import numpy as np, math
PEN=1e6
class Problem:
    """Loop encoding: x in [0,1)^m, gene j selects which branch of fundamental loop j is open."""
    def __init__(s,d,budget):
        s.d=d; s.lp=d['lp']; s.m=len(s.lp); s.budget=budget; s.n=0; s.cache={}; s.best=math.inf; s.hist=[]; s.invalid=0; s.first_hit=None
    def decode(s,x):
        x=np.clip(x,0,1-1e-12); return frozenset(s.lp[j][int(x[j]*len(s.lp[j]))] for j in range(s.m))
    def f(s,x):
        if s.n>=s.budget: raise StopIteration
        s.n+=1; o=s.decode(x)
        if o in s.cache: v=s.cache[o]
        else:
            import dnr
            v=PEN
            if len(o)==s.m:
                cl=[k for k in range(s.d['L']) if k not in o]
                if dnr.is_tree(s.d,cl):
                    r=dnr.pf(s.d,cl)
                    if r: v=r[0]
            s.cache[o]=v
        if v>=PEN: s.invalid+=1
        if v<s.best: s.best=v; s.bestopen=sorted(k+1 for k in o)
        if s.first_hit is None and s.target is not None and v<=s.target+0.01: s.first_hit=s.n
        return v

def init(rng,N,m,chaos=False):
    if not chaos: return rng.random((N,m))
    # circle chaotic map (a=0.5,b=0.2) as in the base paper, corrected so values stay in [0,1)
    X=np.empty((N,m)); z=rng.random(m)
    for i in range(N):
        z=np.mod(z+0.2-(0.5/(2*np.pi))*np.sin(2*np.pi*z),1.0); X[i]=z
    return X

def evalpop(P,X): return np.array([P.f(x) for x in X])

def GA(P,rng,N=30):
    X=init(rng,N,P.m); F=evalpop(P,X)
    while True:
        def tour():
            i,j=rng.integers(N,size=2); return X[i] if F[i]<F[j] else X[j]
        C=[]
        for _ in range(N):
            a,b=tour(),tour(); mask=rng.random(P.m)<0.5; c=np.where(mask,a,b)
            mut=rng.random(P.m)<1/P.m; c[mut]=rng.random(mut.sum()); C.append(c)
        C=np.array(C); FC=evalpop(P,C)
        k=np.argmin(F); C[np.argmax(FC)]=X[k]; FC[np.argmax(FC)]=F[k]  # elitism
        X,F=C,FC

def PSO(P,rng,N=30,w=0.729,c1=1.49445,c2=1.49445):
    X=init(rng,N,P.m); V=np.zeros_like(X); F=evalpop(P,X); PB=X.copy(); PF=F.copy()
    while True:
        g=PB[np.argmin(PF)]
        V=w*V+c1*rng.random(X.shape)*(PB-X)+c2*rng.random(X.shape)*(g-X); V=np.clip(V,-0.5,0.5)
        X=np.clip(X+V,0,1-1e-12); F=evalpop(P,X); b=F<PF; PB[b]=X[b]; PF[b]=F[b]

def DE(P,rng,N=30,Fm=0.5,CR=0.9):
    X=init(rng,N,P.m); F=evalpop(P,X)
    while True:
        for i in range(N):
            a,b,c=X[rng.choice([j for j in range(N) if j!=i],3,replace=False)]
            v=np.mod(a+Fm*(b-c),1.0); jr=rng.integers(P.m); mask=rng.random(P.m)<CR; mask[jr]=True
            u=np.where(mask,v,X[i]); fu=P.f(u)
            if fu<=F[i]: X[i],F[i]=u,fu

def SHADE(P,rng,N=30,H=10):
    X=init(rng,N,P.m); F=evalpop(P,X); MF=np.full(H,.5); MC=np.full(H,.5); k=0; A=[]
    while True:
        SF,SC,dF=[],[],[]
        for i in range(N):
            r=rng.integers(H); cr=np.clip(rng.normal(MC[r],.1),0,1)
            f=0
            while f<=0: f=MC[r]*0+MF[r]+0.1*math.tan(math.pi*(rng.random()-.5))
            f=min(f,1)
            p=max(2,int(rng.uniform(2/N,0.2)*N)); pb=X[rng.choice(np.argsort(F)[:p])]
            r1=X[rng.choice([j for j in range(N) if j!=i])]
            pool=list(X)+A; r2=pool[rng.integers(len(pool))]
            v=np.mod(X[i]+f*(pb-X[i])+f*(r1-r2),1.0); jr=rng.integers(P.m); mask=rng.random(P.m)<cr; mask[jr]=True
            u=np.where(mask,v,X[i]); fu=P.f(u)
            if fu<F[i]: A.append(X[i].copy()); SF.append(f); SC.append(cr); dF.append(F[i]-fu)
            if fu<=F[i]: X[i],F[i]=u,fu
        while len(A)>N: A.pop(rng.integers(len(A)))
        if SF:
            w=np.array(dF)/sum(dF); SF=np.array(SF); MC[k]=np.sum(w*np.array(SC)); MF[k]=np.sum(w*SF**2)/np.sum(w*SF); k=(k+1)%H

def GWO(P,rng,N=30,T=None):
    X=init(rng,N,P.m); F=evalpop(P,X); T=T or P.budget//N; t=0
    while True:
        idx=np.argsort(F); Al,Be,De=X[idx[0]],X[idx[1]],X[idx[2]]; a=2*max(0.0,1-t/T); t+=1
        Xn=np.zeros_like(X)
        for L in (Al,Be,De):
            A=2*a*rng.random(X.shape)-a; C=2*rng.random(X.shape); Xn+=L-A*abs(C*L-X)
        X=np.clip(Xn/3,0,1-1e-12); F=evalpop(P,X)

def GTO(P,rng,N=30,chaos=False,p=0.03,Beta=3,W=0.8):
    """Abdollahzadeh et al. 2021 (Int J Intell Syst 36:5887). chaos=True gives the IGTOA variant (circle-map initialisation)."""
    X=init(rng,N,P.m,chaos); F=evalpop(P,X); T=P.budget//(2*N); t=0
    while True:
        t+=1; i0=np.argmin(F); Sb=X[i0].copy()
        Fc=math.cos(2*rng.random())+1; C=Fc*max(0.0,1-t/T); L=C*(2*rng.random()-1)
        GX=X.copy()
        for i in range(N):
            if rng.random()<p: GX[i]=rng.random(P.m)
            elif rng.random()>=0.5:
                Z=rng.uniform(-C,C,P.m); H=Z*X[i]; GX[i]=(rng.random()-C)*X[rng.integers(N)]+L*H
            else:
                r=X[rng.integers(N)]; GX[i]=X[i]-L*(L*(X[i]-r)+rng.random()*(X[i]-r))
        GX=np.mod(GX,1.0); G=evalpop(P,GX); b=G<F; X[b]=GX[b]; F[b]=G[b]
        Sb=X[np.argmin(F)].copy(); GX=X.copy()
        for i in range(N):
            if C>=W:
                g=2**L; M=(abs(np.mean(X,0))**g)**(1/g); GX[i]=L*M*(X[i]-Sb)+X[i]
            else:
                Q=2*rng.random()-1; E=rng.normal(size=P.m) if rng.random()>=0.5 else rng.normal()
                GX[i]=Sb-(Sb*Q-X[i]*Q)*Beta*E
        GX=np.mod(GX,1.0); G=evalpop(P,GX); b=G<F; X[b]=GX[b]; F[b]=G[b]

def IGTOA(P,rng,N=30): return GTO(P,rng,N,chaos=True)

def LLS(P,rng,N=None):
    """Loop local search: random radial start, first-improvement over single-loop switch moves, restart at local optimum."""
    while True:
        x=rng.random(P.m); fx=P.f(x); improved=True
        while improved:
            improved=False
            for j in rng.permutation(P.m):
                for c in rng.permutation(len(P.lp[j])):
                    y=x.copy(); y[j]=(c+0.5)/len(P.lp[j]); fy=P.f(y)
                    if fy<fx-1e-9: x,fx,improved=y,fy,True
ALGOS={'GA':GA,'PSO':PSO,'DE':DE,'SHADE':SHADE,'GWO':GWO,'GTO':GTO,'IGTOA':IGTOA,'LLS':LLS}
