# Two discrete metaheuristics on the integer loop encoding (gene j = position in loop list L_j).
import numpy as np
def _x(P,g): return (np.asarray(g)+0.5)/np.array([len(l) for l in P.lp])
def IGA(P,rng,N=30):
    """Integer-coded GA: binary tournament, uniform crossover, per-gene mutation 1/m
    (half neighbour step +-1 along the path-ordered loop, half random reset), single elitism."""
    K=np.array([len(l) for l in P.lp]); m=P.m
    X=np.array([rng.integers(K) for _ in range(N)]); F=np.array([P.f(_x(P,g)) for g in X])
    while True:
        C=[]
        for _ in range(N):
            i,j=rng.integers(N,size=2); a=X[i] if F[i]<F[j] else X[j]
            i,j=rng.integers(N,size=2); b=X[i] if F[i]<F[j] else X[j]
            c=np.where(rng.random(m)<0.5,a,b).copy()
            for t in np.where(rng.random(m)<1/m)[0]:
                c[t]=(c[t]+rng.choice([-1,1]))%K[t] if rng.random()<0.5 else rng.integers(K[t])
            C.append(c)
        C=np.array(C); FC=np.array([P.f(_x(P,g)) for g in C])
        k=np.argmin(F); w=np.argmax(FC); C[w]=X[k]; FC[w]=F[k]; X,F=C,FC
def TS(P,rng,ns=10,tenure=7):
    """Tabu search: each iteration samples ns single-loop moves, moves to the best non-tabu one
    (aspiration if it beats the best so far), and forbids returning to the old branch of that loop for `tenure` iterations."""
    K=np.array([len(l) for l in P.lp]); m=P.m
    g=rng.integers(K); f=P.f(_x(P,g)); best=f; tabu={}; it=0
    while True:
        it+=1; cand=[]
        for _ in range(ns):
            j=rng.integers(m); c=rng.integers(K[j])
            if c==g[j]: continue
            h=g.copy(); h[j]=c; fh=P.f(_x(P,h))
            if tabu.get((j,c),0)>it and fh>=best: continue
            cand.append((fh,j,c,h))
        if not cand: continue
        fh,j,c,h=min(cand,key=lambda t:t[0]); tabu[(j,g[j])]=it+tenure; g,f=h,fh; best=min(best,f)
def LLSB(P,rng,N=None):
    """LLS whose first start is the base configuration (every tie branch open); later restarts are random, as in LLS."""
    import numpy as np
    first=True
    while True:
        if first:
            x=np.array([(P.lp[j].index(P.ties[j])+0.5)/len(P.lp[j]) for j in range(P.m)]); first=False
        else: x=rng.random(P.m)
        fx=P.f(x); improved=True
        while improved:
            improved=False
            for j in rng.permutation(P.m):
                for c in rng.permutation(len(P.lp[j])):
                    y=x.copy(); y[j]=(c+0.5)/len(P.lp[j]); fy=P.f(y)
                    if fy<fx-1e-9: x,fx,improved=y,fy,True
