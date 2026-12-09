import sys,json,numpy as np,warnings; sys.path.insert(0,'.'); warnings.filterwarnings('ignore')
import feeders,dnr,pandapower as pp
OPT={'16':[7,8,16],'33':[7,9,14,32,37],'69':[14,57,61,69,70]}
FN={'16':'case16ci.m','33':'case33bw.m','69':'case69.m'}
ex={}
for f in ['16','33','69']:
    d=feeders.load(f); L=d['L']; base,bus,br,kw,s=dnr.load(FN[f])
    Pd=bus[:,2].sum()*(1 if kw else 1000); Qd=bus[:,3].sum()*(1 if kw else 1000)  # kW
    if not kw: Pd=bus[:,2].sum()*1000; Qd=bus[:,3].sum()*1000
    lp=[[k+1 for k in l] for l in d['lp']]
    # branch table (MATPOWER order) with ohm values
    Zb=(bus[0,9]*1e3)**2/(base*1e6)
    rows=[]
    for k in range(L):
        z=d['z'][k]*Zb
        rows.append([k+1,int(d['fb'][k])+1,int(d['tb'][k])+1,round(z.real,4),round(z.imag,4),int(d['st'][k])])
    # NR cross-check with pandapower for base and optimum
    def nr(closed):
        net=pp.create_empty_network(sn_mva=base)
        bmap={i:pp.create_bus(net,vn_kv=bus[0,9]) for i in d['nodes']}
        pp.create_ext_grid(net,bmap[d['S0']],vm_pu=1.0)
        for i in d['nodes']:
            S=d['S'][i]*base
            if abs(S)>0: pp.create_load(net,bmap[i],p_mw=S.real,q_mvar=S.imag)
        for k in closed:
            z=d['z'][k]*Zb
            pp.create_line_from_parameters(net,bmap[d['fb'][k]],bmap[d['tb'][k]],length_km=1,r_ohm_per_km=z.real,x_ohm_per_km=z.imag,c_nf_per_km=0,max_i_ka=10)
        pp.runpp(net,tolerance_mva=1e-10)
        return float(net.res_line.pl_mw.sum()*1000), float(net.res_bus.vm_pu.min())
    basecl=[k for k in range(L) if d['st'][k]==1]; optcl=[k for k in range(L) if k+1 not in OPT[f]]
    bfs_b=dnr.pf(d,basecl); bfs_o=dnr.pf(d,optcl)
    ex[f]=dict(baseMVA=base,baseKV=float(bus[0,9]),Pd_kW=float(Pd),Qd_kvar=float(Qd),nbus=len(d['nodes']),nbr=L,ties=[k+1 for k in range(L) if d['st'][k]==0],
               loops=lp,loop_sizes=[len(l) for l in lp],product=int(np.prod([len(l) for l in lp])),branches=rows,
               bfs_base=bfs_b,bfs_opt=bfs_o,nr_base=nr(basecl),nr_opt=nr(optcl))
    print(f,ex[f]['baseMVA'],ex[f]['baseKV'],round(Pd,1),round(Qd,1),ex[f]['ties'],ex[f]['loop_sizes'],ex[f]['product'],bfs_b,ex[f]['nr_base'],bfs_o,ex[f]['nr_opt'])
json.dump(ex,open('extra.json','w'))
