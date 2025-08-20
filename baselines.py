
from copy import deepcopy
from utils import dist
from dmora_core import compute_nu_i, compute_sinr_db_with_interference
def dcsp_match(ues, bs_info, params):
    bs = deepcopy(bs_info)
    for b in bs: b['RRB_avail']=b['RRB_total']; b['CRU_avail']={s:b['cru'][s] for s in b['cru']}
    for u in ues: u.assigned=None
    proposals={}
    for u in ues:
        cands=[b for b in bs if dist((u.x,u.y),(b['x'],b['y']))<=params['coverage_radius']]
        if not cands: continue
        chosen=min(cands,key=lambda b:(b['RRB_total']-b['RRB_avail'])/max(1,b['RRB_total']))
        proposals.setdefault(chosen['id'],[]).append(u.id)
    for b in bs:
        for uid in proposals.get(b['id'],[]):
            u=next(x for x in ues if x.id==uid)
            sinr=compute_sinr_db_with_interference(u,b,ues,params['Pt_dbm'],params['Noise_dbm'],params['PL_const'],params['PL_coeff'],params['Wsub'])
            nu=compute_nu_i(u.wu,sinr,params['Wsub'])
            if b['RRB_avail']>=nu and b['CRU_avail'][u.service]>=u.cru_need:
                u.assigned=b['id']; b['RRB_avail']-=nu; b['CRU_avail'][u.service]-=u.cru_need
    return {u.id:u.assigned for u in ues}, bs

def nonco_match(ues, bs_info, params):
    bs=deepcopy(bs_info)
    for b in bs: b['RRB_avail']=b['RRB_total']; b['CRU_avail']={s:b['cru'][s] for s in b['cru']}
    for u in ues: u.assigned=None
    for u in ues:
        best=None; best_s=-1e9
        for b in bs:
            if dist((u.x,u.y),(b['x'],b['y']))>params['coverage_radius']: continue
            sinr=compute_sinr_db_with_interference(u,b,ues,params['Pt_dbm'],params['Noise_dbm'],params['PL_const'],params['PL_coeff'],params['Wsub'])
            if sinr>best_s: best_s=sinr; best=b
        if best:
            nu=compute_nu_i(u.wu,best_s,params['Wsub'])
            if best['RRB_avail']>=nu and best['CRU_avail'][u.service]>=u.cru_need:
                u.assigned=best['id']; best['RRB_avail']-=nu; best['CRU_avail'][u.service]-=u.cru_need
    return {u.id:u.assigned for u in ues}, bs
