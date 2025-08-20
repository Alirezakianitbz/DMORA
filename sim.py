
import random, math, json, argparse, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from dmora_core import UE, dmora_match
from baselines import dcsp_match, nonco_match

def run(mode,seed=None):
    with open('configs.json') as f: params=json.load(f)
    if mode=='fixed' and seed is not None:
        random.seed(seed); np.random.seed(seed)
    NUM_SPS=params['NUM_SPS']; BS_PER_SP=params['BS_PER_SP']
    NUM_BS=NUM_SPS*BS_PER_SP; INTER_SITE=250.0; AREA=params['AREA_SIDE']
    side=int(math.sqrt(NUM_BS))
    BS_coords=[(i*INTER_SITE,j*INTER_SITE) for i in range(side) for j in range(side)]
    bs_info=[{'id':i,'sp':i//BS_PER_SP,'x':BS_coords[i][0],'y':BS_coords[i][1],
              'cru':{s:random.randint(80,120) for s in range(params['SERVICES_PER_BS'])},
              'RRB_total':int(params['BS_BW']/params['Wsub'])} for i in range(NUM_BS)]
    def gen_ues(t):
        n=np.random.poisson(params['arrival_lambda'])
        arr=[]
        for i in range(n):
            x,y=random.uniform(0,AREA),random.uniform(0,AREA)
            s=random.randint(0,params['SERVICES_PER_BS']-1)
            wu=random.uniform(params['wu_min'],params['wu_max'])
            tu=random.randint(1,3); cru=random.randint(1,3)
            arr.append(UE(t*1000+i,x,y,s,wu,tu,cru))
        return arr
    T=params['T_slots']; Pdm=[];Pdc=[];Pnc=[]
    for t in range(T):
        ues=gen_ues(t)
        a,_=dmora_match(ues,bs_info,params); Pdm.append(sum(params['SP_UNIT_PRICE'][0]*u.cru_need for u in ues if u.assigned))
        a,_=dcsp_match(ues,bs_info,params); Pdc.append(sum(params['SP_UNIT_PRICE'][0]*u.cru_need for u in ues if u.assigned))
        a,_=nonco_match(ues,bs_info,params); Pnc.append(sum(params['SP_UNIT_PRICE'][0]*u.cru_need for u in ues if u.assigned))
    metrics={"avg_profit_DMORA":float(np.mean(Pdm)),"avg_profit_DCSP":float(np.mean(Pdc)),"avg_profit_NonCo":float(np.mean(Pnc))}
    with open(f"metrics_{mode}.json","w") as f: json.dump(metrics,f,indent=2)
    plt.figure(); xs=range(1,T+1)
    plt.plot(xs,Pdm,label="DMORA"); plt.plot(xs,Pdc,label="DCSP"); plt.plot(xs,Pnc,label="NonCo")
    plt.xlabel("Time Slot"); plt.ylabel("Profit"); plt.legend(); plt.grid(True)
    plt.title("DMORA vs Baselines ("+mode+")")
    plt.savefig(f"results_{mode}.png",dpi=120)
    return metrics

if __name__=="__main__":
    print("Fixed run:",run("fixed",42))
    print("Random run:",run("random"))
