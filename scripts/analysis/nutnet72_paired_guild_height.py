#!/usr/bin/env python3
"""Paired guild height Rao diagnostic on identical original blocks and shared scale."""
import collections,json
from pathlib import Path
import numpy as np
import nutnet72_fd_encounter as parent
import nutnet72_height_sorting as prior
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nutnet72_paired_guild_height_20261202_v0_1.json"
GUILDS=("GRAMINOID","FORB")
CHECK=parent.CHECK

def roster(arms,bad,amb,ht,site,b,blocks,g):
    other=[ob for s,ob in blocks if s==site and ob!=b]
    CHECK(len(other)==2,"donor count")
    donor=collections.defaultdict(float)
    for ob in other:
        for (gg,t),v in arms[(site,ob,"control")].items():
            if gg==g:donor[t]+=v/2
    den=sum(donor.values())
    if den<=0:return None
    names=sorted(t for t in donor if (site,t) not in bad and (site,prior.binomial(t)) not in amb and prior.binomial(t) in ht)
    if len(names)<3:return None
    capture=sum(donor[t] for t in names)/den
    if capture<.70-1e-12:return None
    h=np.log(np.array([ht[prior.binomial(t)] for t in names],float))
    if h.max()<=h.min():return None
    p=[];cap=[]
    for a in ("control","npk"):
        cell=arms[(site,b,a)]
        x=np.array([cell.get((g,t),0.) for t in names]);tot=sum(v for (gg,t),v in cell.items() if gg==g)
        if x.sum()<=0:return None
        CHECK(tot>=x.sum()-1e-9,"cover accounting")
        p.append(x/x.sum());cap.append(float(x.sum()/tot))
    return {"h":h,"p":p,"capture":[capture,*cap]}

def metric(r,lo,hi):
    h=(r["h"]-lo)/(hi-lo)
    D=np.abs(h[:,None]-h[None,:]);return parent.measure(*r["p"],D,np.zeros(len(h),int))

def extract(arms,bad,amb,ht):
    blocks=sorted({(s,b) for s,b,a in arms});allr={g:{} for g in GUILDS}
    for site,b in blocks:
        for g in GUILDS:
            r=roster(arms,bad,amb,ht,site,b,blocks,g)
            if r is not None:allr[g][(site,b)]=r
    CHECK(tuple(len(allr[g]) for g in GUILDS)==(82,74),"parent guild cohort changed")
    return allr

def summarize(rows,coords,continents,m,mode,seed):
    if not rows:return {"status":"NO_SUPPORT","n_blocks":0}
    result={"n_blocks":len(rows),"capture_min_median_max":dict(zip(("graminoid_donor","graminoid_control","graminoid_npk","forb_donor","forb_control","forb_npk"),np.quantile([r["capture"] for r in rows],[0,.5,1],axis=0).T.tolist()))}
    vals=[r[mode] for r in rows]
    ds=np.array([[v[0][0][0],v[1][0][0],v[1][0][0]-v[0][0][0],v[0][0][1],v[1][0][1],v[1][0][1]-v[0][0][1]] for v in vals])
    result["all_Q"]=parent.summarize(rows,coords,continents,ds,("graminoid_delta_Q","forb_delta_Q","forb_minus_graminoid_delta_Q","graminoid_delta_G","forb_delta_G","forb_minus_graminoid_delta_G"),m,seed)
    cond=[r for r in rows if all(v[1] is not None for v in r[mode])]
    vv=[r[mode] for r in cond]
    cc=[]
    keys=("delta_Q","delta_D","encounter","distance")
    for a,b in vv:
        x=a[1][[0,3,4,5]];y=b[1][[0,3,4,5]];z=y-x
        CHECK(abs(z[0]-z[2]-z[3])<1e-12,"paired decomposition identity")
        cc.append([*x,*y,*z])
    result["conditional"]=parent.summarize(cond,coords,continents,cc,tuple(f"{g}_{k}" for g in ("graminoid","forb","forb_minus_graminoid") for k in keys),m,seed)
    return result

def run():
    m,raw,coords,support=prior.parent()
    meta=m.parse(m.get("meta"),["","site_code","Continent","Habitat","Latitude","Longitude","First nutrient year","Year used"])
    continents={r["site_code"].strip():r["Continent"].strip() for r in meta}
    arms,bad,amb,names=prior.original(raw);ht,trait_info=prior.trait_map(names)
    old=json.loads((ROOT/"results/nutnet72_fd_encounter_20261202_v0_1.json").read_text())
    # replay prior height-only counts and site-weighted means on identical implementation.
    errors={}
    for scope in ("combined",*GUILDS):
        a,st=parent.cases(arms,bad,amb,ht,{},scope,False)
        ref=old["results"][scope+"_height_only"]
        CHECK(st==ref["source_block_status"],"parent status counts changed")
        sites,ci,by,counts,agg=prior.site_structure(a,coords)
        now=agg([r["m"]["height"][0] for r in a]).mean(axis=0)
        exp=ref["axes"]["height"]["all_Q"]["endpoints"]
        er=max(abs(now[i]-exp[k]["mean"]) for i,k in enumerate(("delta_Q","delta_G","delta_within_Q","delta_between_Q")))
        CHECK(er<1e-10,"parent means changed")
        errors[scope]=float(er)
    allr=extract(arms,bad,amb,ht);keys=sorted(set(allr[GUILDS[0]])&set(allr[GUILDS[1]]));rows=[]
    for s,b in keys:
        a,c=[allr[g][s,b] for g in GUILDS]
        lo=min(a["h"].min(),c["h"].min());hi=max(a["h"].max(),c["h"].max())
        CHECK(hi>lo,"union trait range")
        shared=[metric(r,lo,hi) for r in (a,c)]
        separate=[metric(r,r["h"].min(),r["h"].max()) for r in (a,c)]
        CHECK(all(abs(x[0][1]-y[0][1])<1e-12 for x,y in zip(shared,separate)),"G scale invariant")
        rows.append({"site":s,"shared":shared,"separate":separate,"capture":[*a["capture"],*c["capture"]]})
    fixed=[r for r in rows if min(r["capture"][1],r["capture"][2],r["capture"][4],r["capture"][5])>=.70-1e-12]
    return {"status":"NUTNET_PAIRED_GUILD_HEIGHT_COMPLETE","original_source_support":support,"GIFT":trait_info, "parent_mean_replay_max_errors":errors,"n_height_species":len(ht),
      "n_intersect_blocks":len(rows),"primary_shared_scale":summarize(rows,coords,continents,m,"shared",20261202),
      "secondary_separate_scale":summarize(rows,coords,continents,m,"separate",20261202),
      "posttreatment_coverage_sensitivity":summarize(fixed,coords,continents,m,"shared",20261202),
      "no_raw_records_exported":True,"not_causal_guild_or_biomass_effect":True}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:250]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    print(json.dumps(j))
    if j["status"]!="NUTNET_PAIRED_GUILD_HEIGHT_COMPLETE":raise SystemExit(1)
