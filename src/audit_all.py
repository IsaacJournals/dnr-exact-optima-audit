import sys,csv; sys.path.insert(0,'.')
import feeders,dnr
OPT={'33':139.55,'69':99.62}
D={'33':feeders.load('33'),'69':feeders.load('69')}
# source, role(proposed/cited), feeder, layout, reported kW
E=[('Rajalakshmi et al. 2026 (IGTOA)','proposed','33',[7,14,28,32,37],131.43),
('Rajalakshmi et al. 2026 (IGTOA)','proposed','69',[13,43,56,61,69],94.37),
('AJOL NJTD','proposed','33',[7,9,14,32,37],139.56),('AJOL NJTD','proposed','69',[10,14,58,63,70],104.91),
('IJATEE 2021','proposed','33',[7,9,14,32,37],96.18),
('ASTESJ case 1','proposed','33',[7,9,14,16,27],154.2636),('ASTESJ case 2','proposed','33',[7,9,14,16,28],150.2211),('ASTESJ case 4','proposed','33',[7,9,14,17,28],146.3066),
('ASTESJ case 1','proposed','69',[14,18,56,64,69],119.6465),('ASTESJ case 2','proposed','69',[15,42,57,64,71],119.6465),('ASTESJ case 3','proposed','69',[13,18,58,63,69],106.7573),('ASTESJ case 4','proposed','69',[13,20,57,63,69],106.7085),
('DergiPark','proposed','33',[14,33,35,36,37],145.96),('DergiPark','proposed','69',[14,69,70,72,73],99.594),
('IJPEDS 2025 SSA','proposed','33',[28,11,32,14,7],132.43),('IJPEDS 2025 WOA','proposed','33',[28,14,33,32,9],139.56),
('IJPEDS 2025 SSA','proposed','69',[7,60,16,10,12],95.8),('IJPEDS 2025 WOA','proposed','69',[62,18,54,12,69],104.396),
('IJPEDS 2025 table: BPSO','cited','33',[7,10,28,14,32],140.5),('IJPEDS 2025 table: GSA','cited','33',[7,14,28,9,32],134.6),('IJPEDS 2025 table: FA','cited','33',[7,14,9,32,28],139.98),('IJPEDS 2025 table: ACO','cited','33',[7,9,13,14,32],139.5),
('IJPEDS 2025 table: BTLBO','cited','69',[12,60,15,6,10],154.326),('IJPEDS 2025 table: GWO','cited','69',[58,12,61,69,70],99.82),('IJPEDS 2025 table: WOA','cited','69',[12,13,55,61,69],99.94),
('IJECE 2020 RRA','proposed','69',[69,70,14,57,61],98.5875),('IJECE 2020 table: HAS','cited','69',[69,70,14,56,61],105.19),
('BJESR 2024 WO','proposed','33',[7,9,14,32,37],139.551)]
rows=[]
for s,role,f,o,rep in E:
    d=D[f]; oo=[v-1 for v in o]; cl=[k for k in range(d['L']) if k not in oo]
    rad=dnr.is_tree(d,cl); r=dnr.pf(d,cl) if rad else None
    true=round(r[0],2) if r else None
    if not rad: v='NON-RADIAL'
    elif rep<OPT[f]*(1-0.015): v='IMPOSSIBLE (below exact optimum)'
    elif true is None: v='NO POWER-FLOW SOLUTION'
    elif abs(rep-true)/true<=0.015: v='REPRODUCED'
    else: v='MISMATCH'
    if s=='IJATEE 2021': v='INCONSISTENT (96.18 vs 139.98 kW in same paper)'
    if s=='AUJST': v='UNCLEAR (non-standard base data, 211.02 kW)'
    rows.append(dict(source=s,role=role,feeder=f,open=' '.join(map(str,o)),reported_kW=rep,recomputed_kW=true,exact_opt_kW=OPT[f],verdict=v))
with open('audit_results.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
import collections
for r in rows: print(r['source'][:28].ljust(28),r['feeder'],r['reported_kW'],r['recomputed_kW'],r['verdict'])
print(collections.Counter(r['verdict'] for r in rows), len(rows))
