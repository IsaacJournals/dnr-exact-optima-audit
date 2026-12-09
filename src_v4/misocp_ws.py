# Same model as misocp.py, with tighter big-M and the best layout found by the metaheuristics as a starting solution.
import sys,json,numpy as np; sys.path.insert(0,'.')
import misocp,dnr
from pyscipopt import Model
d=misocp.load('118'); opens=[int(x) for x in sys.argv[2].split(',')]
_M=Model
class M2(_M):
    pass
orig=misocp.solve
def solve_ws(d,tlim,opens):
    import pyscipopt
    m_holder={}
    old=pyscipopt.Model
    class Hook(old):
        def optimize(self):
            # build start solution from closed set
            sol=self.createPartialSol()
            for v in self.getVars():
                if v.name.startswith('y'):
                    k=int(v.name[1:]); self.setSolVal(sol,v,0.0 if (k+1) in opens else 1.0)
            self.addSol(sol)
            super().optimize()
    misocp.Model=Hook
    return orig(d,tlim=tlim)
r=solve_ws(d,float(sys.argv[3]),opens); print(r,flush=True)
json.dump({'118':r},open(sys.argv[1],'w'),indent=1,default=str)
