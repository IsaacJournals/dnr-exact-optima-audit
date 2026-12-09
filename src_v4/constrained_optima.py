# Exact optima under a minimum-voltage limit, taken from the saved enumeration (no new power flows).
import numpy as np, json
out={}
for f in ['16','33','69']:
    d=np.load(f'landscape_{f}.npz'); L,V,O=d['loss'],d['vmin'],d['opens']; ok=~np.isnan(L)
    res={'converged':int(ok.sum()),'max_vmin':float(np.nanmax(V))}
    for th in [0.90,0.93,0.94,0.95]:
        m=ok&(V>=th)
        if m.sum()==0: res[str(th)]=dict(feasible=0); continue
        j=np.where(m)[0][np.argmin(L[m])]
        res[str(th)]=dict(feasible=int(m.sum()),opt_kW=round(float(L[j]),2),vmin=round(float(V[j]),4),open=O[j].tolist())
    out[f]=res
json.dump(out,open('constrained_optima.json','w'),indent=1); print(json.dumps(out,indent=1))
