
import math, numpy as np
def dbm_to_mw(dbm): return 10**(dbm/10.0)
def mw_to_dbm(mw): return 10*math.log10(mw)
def pathloss_db(d_m, PL_const=128.1, PL_coeff=37.6):
    d_km = max(d_m/1000.0, 0.001)
    return PL_const + PL_coeff * math.log10(d_km)
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
