
import math, numpy as np
from copy import deepcopy
from utils import pathloss_db, dist, dbm_to_mw

class UE:
    def __init__(self, uid, x, y, service, wu, tu, cru_need):
        self.id = uid
        self.x, self.y = x, y
        self.service = service
        self.wu = wu
        self.tu = tu
        self.cru_need = cru_need
        self.assigned = None
        self.remaining = tu
    def pos(self): return (self.x, self.y)

def compute_nu_i(wu, sinr_db, Wsub):
    sinr_lin = 10 ** (sinr_db / 10.0)
    eu = Wsub * math.log2(1.0 + sinr_lin)
    if eu <= 0: return 9999
    return max(1, int(math.ceil(wu / eu)))

def compute_sinr_db_with_interference(ue, bs, all_ues,
                                      Pt_dbm, Noise_dbm, PL_const, PL_coeff, Wsub):
    d = dist(ue.pos(), (bs['x'], bs['y']))
    pl = pathloss_db(d, PL_const, PL_coeff)
    fading = np.random.rayleigh(scale=1.0)  # Rayleigh fading
    rx_mw = dbm_to_mw(Pt_dbm - pl) * fading
    I_mw = 0.0
    for other in all_ues:
        if other.id == ue.id: continue
        d2 = dist(other.pos(), (bs['x'], bs['y']))
        pl2 = pathloss_db(d2, PL_const, PL_coeff)
        I_mw += dbm_to_mw(Pt_dbm - pl2) * np.random.rayleigh(scale=1.0)
    noise_mw = dbm_to_mw(Noise_dbm)
    sinr_lin = rx_mw / (noise_mw + I_mw + 1e-30)
    return 10.0 * math.log10(sinr_lin + 1e-30)

def dmora_match(ues, bs_info, params):
    bs = deepcopy(bs_info)
    for b in bs:
        b['RRB_avail'] = b['RRB_total']
        b['CRU_avail'] = {s: b['cru'][s] for s in b['cru']}
    Bu = {u.id: [b['id'] for b in bs if dist(u.pos(), (b['x'], b['y'])) <= params['coverage_radius']] for u in ues}
    proposed = {u.id: set() for u in ues}
    while True:
        any_prop = False; proposals = {}
        for u in ues:
            if u.assigned is not None: continue
            candidates = []
            for bid in Bu[u.id]:
                if bid in proposed[u.id]: continue
                b = next(x for x in bs if x['id']==bid)
                sinr = compute_sinr_db_with_interference(u,b,ues,
                    params['Pt_dbm'],params['Noise_dbm'],params['PL_const'],params['PL_coeff'],params['Wsub'])
                nu = compute_nu_i(u.wu,sinr,params['Wsub'])
                # QoS-aware utility
                utility = (params['alpha']*u.cru_need +
                           params['beta']*(1.0/u.tu) +
                           params['gamma']*sinr)
                if b['RRB_avail']>=nu and b['CRU_avail'][u.service]>=u.cru_need:
                    candidates.append((bid,nu,utility))
            if not candidates: continue
            bid, nu, _ = max(candidates, key=lambda x:x[2])  # choose by utility
            proposals.setdefault(bid,[]).append((u.id,nu))
            proposed[u.id].add(bid); any_prop=True
        if not any_prop: break
        for bid,plist in proposals.items():
            b = next(x for x in bs if x['id']==bid)
            for uid,nu in plist:
                u = next(x for x in ues if x.id==uid)
                if b['RRB_avail']>=nu and b['CRU_avail'][u.service]>=u.cru_need:
                    u.assigned=bid
                    b['RRB_avail']-=nu
                    b['CRU_avail'][u.service]-=u.cru_need
    return {u.id:u.assigned for u in ues}, bs
