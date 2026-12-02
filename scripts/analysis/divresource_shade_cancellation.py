#!/usr/bin/env python3
"""Fixed DivResource roster-level nutrient contrast cancellation, by shade."""
import json
from pathlib import Path
import numpy as np
import divresource_fixed_roster_biomass_hierarchy as parent
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/divresource_shade_cancellation_20261202_v0_1.json"

def check(ok,msg): parent.check(ok,msg)
def measures(rows):
    d=np.array([r["d"] for r in rows],float)
    pools=sorted(set(r["pool"] for r in rows))
    g=d[:,1:3]; total=g.sum(axis=1)
    check(np.max(np.abs(total-d[:,0]))<1e-8,"mass identity")
    by=[np.array([i for i,r in enumerate(rows) if r["pool"]==p]) for p in pools]
    check(len(set(map(len,by)))==1,"equal pool roster support required")
    abs_group=np.abs(g).sum(axis=1)
    S=float(abs_group.mean());T=float(np.abs(total).mean())
    V=float(np.mean([abs(total[ii].mean()) for ii in by]));U=float(abs(total.mean()))
    check(S+1e-8>=T and T+1e-8>=V and V+1e-8>=U,"triangle inequality")
    L,P,Q=S-T,T-V,V-U
    check(abs(S-U-L-P-Q)<1e-8,"nested identity")
    use=abs_group>1e-12
    ratio=lambda a,b:float(a/b) if b>1e-12 else None
    return {"n_roster_contrasts":len(rows),"n_pools":len(pools),
            "S_mean_abs_group_contrasts":S,"T_mean_abs_total_contrast":T,"V_mean_abs_pool_mean_total":V,"U_abs_grand_mean_total":U,
            "local_cancel_mass":L,"within_pool_roster_pooling_cancel_mass":P,"between_pool_cancel_mass":Q,
            "local_fraction_of_abs_group_contrast":ratio(L,S),"local_fraction_of_all_hidden_amplitude":ratio(L,S-U),
            "grand_mean_group_cancel_fraction":ratio(float(np.abs(g.mean(axis=0)).sum())-U,float(np.abs(g.mean(axis=0)).sum())),
            "median_roster_cancellation":float(np.median(1-np.abs(total[use])/abs_group[use])) if use.any() else None,
            "n_zero_denominator":int((~use).sum()),
            "grass_up_forb_down":int(np.sum((g[:,0]>0)&(g[:,1]<0))),
            "opposite_mass_signs":int(np.sum(g[:,0]*g[:,1]<0)),
            "B_up_H_species_down":int(np.sum((d[:,0]>0)&(d[:,5]<0))),
            "mean_B":float(total.mean()),"mean_grass":float(g[:,0].mean()),"mean_forb":float(g[:,1].mean()),
            "mean_H_species":float(d[:,5].mean()),"mean_H_group":float(d[:,6].mean())}

def fixture(pool,g):
    return {"pool":pool,"d":np.array([sum(g),*g,0,0,0,0,0,0,0,0,0])}
def replay(primary,pairs):
    old=json.loads(parent.OUT.read_text())
    p=old["primary_4_species"];q=old["secondary_2_species"]
    comps=[(primary,p["all"]),(pairs,q["all"])]
    comps += [([r for r in primary if r["shade"]==int(s)],v) for s,v in p["by_shade"].items()]
    comps += [([r for r in primary if r["pool"]==v["pool"] and r["shade"]==v["shade"]],v) for v in p["by_pool_shade"]]
    comps += [([r for r in pairs if r["group_type"]==g],v) for g,v in q["by_group_type"].items()]
    comps += [([r for r in pairs if r["pool"]==v["pool"] and r["shade"]==v["shade"] and r["group_type"]==v["group_type"]],v) for v in q["by_pool_shade_group_type"]]
    err=0.
    for rows,ref in comps:
        now=parent.summarize(rows)
        check(now["n_matched_strata"]==ref["n_matched_strata"],"parent support mismatch")
        for k in ("mean_N0","mean_N1","mean_fertilized_minus_unfertilized"):
            for f in parent.KEYS:err=max(err,abs(now[k][f]-ref[k][f]))
        for k in ("opposing_grass_forb_mass_sign_strata","positive_strata","negative_strata"):
            check(now[k]==ref[k],"parent sign count mismatch")
    check(err<1e-8,"parent numeric replay mismatch")
    return {"n_parent_summaries":len(comps),"max_abs_error":err}

def cohort(rows,n):
    result={}
    for s in (0,1):
        r=[x for x in rows if x["shade"]==s]
        check(len(r)==n,"fixed shade cohort count")
        result[str(s)]={"pooled":measures(r),"by_pool":{p:measures([x for x in r if x["pool"]==p]) for p in ("A","B")}}
    diffs={}
    for p in ("pooled","A","B"):
        a,b=[result[str(s)]["pooled"] if p=="pooled" else result[str(s)]["by_pool"][p] for s in (0,1)]
        keys=("local_fraction_of_abs_group_contrast","local_fraction_of_all_hidden_amplitude","local_cancel_mass","mean_B","mean_H_species","mean_H_group")
        diffs[p]={k:b[k]-a[k] if a[k] is not None and b[k] is not None else None for k in keys}
    k="local_fraction_of_abs_group_contrast"
    result["shade_minus_unshaded"]=diffs
    result["directional_criterion_all_three_positive"]=all(v[k] is not None and v[k]>0 for v in diffs.values())
    return result

def run():
    a=[fixture("A",(5,-5)),fixture("B",(5,-5))]
    b=[fixture("A",(5,0)),fixture("A",(-5,0))]
    c=[fixture("A",(5,0)),fixture("B",(-5,0))]
    check(measures(a)["local_cancel_mass"]==10 and measures(b)["within_pool_roster_pooling_cancel_mass"]==5 and measures(c)["between_pool_cancel_mass"]==5,"synthetic cancellation fixture")
    primary,pairs,audit=parent.source()
    rep=replay(primary,pairs)
    mixed=[r for r in pairs if r["group_type"]=="mixed_group"]
    single=[r for r in pairs if r["group_type"]=="single_group"]
    check((len(primary),len(pairs),len(mixed),len(single))==(4,24,16,8),"cohort gate")
    output={"primary_4_species":cohort(primary,2),"secondary_2_species_cross_group":cohort(mixed,8),
            "structural_2_species_single_group":cohort(single,4),"all_2_species":cohort(pairs,12)}
    for s in ("0","1"):
        check(abs(output["structural_2_species_single_group"][s]["pooled"]["local_cancel_mass"])<1e-8,"single guild structural zero")
    return {"status":"DIVRESOURCE_SHADE_CANCELLATION_COMPLETE","source_audit":audit,"parent_replay":rep,
            "results":output,"one_field_two_pools":True,"population_inference":False,"raw_source_rows_exported":False}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","failure_class":type(e).__name__,"reason":str(e)[:200]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    # only aggregate outputs
    print(json.dumps(j))
    if j["status"]!="DIVRESOURCE_SHADE_CANCELLATION_COMPLETE":raise SystemExit(1)
