#!/usr/bin/env python3
"""Fixed source replay and nested cancellation of N treatment contrasts."""
import json
from pathlib import Path
import numpy as np
import biocon_16spp_biomass_allocation as parent

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/biocon_ring_year_cancellation_20261201_v0_1.json"

def measures(d):
    # shape rings x years x four groups
    total=d.sum(axis=-1)
    abs_group=np.abs(d).sum(axis=-1)
    S=float(abs_group.mean()); T=float(np.abs(total).mean())
    V=float(np.abs(total.mean(axis=1)).mean()); U=float(abs(total.mean()))
    parent.require(S+1e-8>=T and T+1e-8>=V and V+1e-8>=U,"triangle inequality")
    local,temporal,between=S-T,T-V,V-U
    parent.require(abs(S-U-local-temporal-between)<1e-8,"decomposition identity")
    ratio=lambda a,b:float(a/b) if b>1e-12 else None
    c3,leg=d[:,:,0],d[:,:,2]
    opp=(c3*leg<0)
    pair=2*np.minimum(np.abs(c3),np.abs(leg))*opp
    parent.require(np.all(pair<=abs_group-np.abs(total)+1e-8),"pair lower bound")
    valid=abs_group>1e-12
    return {
      "S_mean_abs_group_contrasts":S,"T_mean_abs_total_contrast":T,
      "V_mean_abs_ring_mean_total":V,"U_abs_grand_mean_total":U,
      "local_cancel_mass":local,"within_ring_year_pooling_cancel_mass":temporal,
      "between_ring_pooling_cancel_mass":between,
      "local_fraction_of_abs_group_contrast":ratio(local,S),
      "local_fraction_of_all_hidden_amplitude":ratio(local,S-U),
      "median_cell_cancellation":float(np.median(1-np.abs(total[valid])/abs_group[valid])) if valid.any() else None,
      "n_zero_denominator_cells":int((~valid).sum()),
      "n_cells":int(total.size),
      "n_C3_up_legume_down":int(((c3>0)&(leg<0)).sum()),
      "n_C3_legume_opposite":int(opp.sum()),
      "C3_legume_pair_lower_bound_of_local_cancellation":ratio(float(pair.mean()),local),
    }

def summarize(D,rings,ctx):
    idx=[parent.NAMES.index("mass_"+g) for g in parent.GNAMES]
    d=D[:,:,idx]
    parent.require(parent.GNAMES==("C3","C4","legume","forb"),"group order changed")
    parent.require(np.max(np.abs(D[:,:,0]-d.sum(axis=-1)))<1e-8,"parent total identity")
    m=measures(d)
    ringvals=[measures(d[i:i+1])["local_fraction_of_abs_group_contrast"] for i in range(len(rings))]
    m["ring_local_cancellation_range"]=[float(min(ringvals)),float(max(ringvals))] if all(x is not None for x in ringvals) else None
    m["n_rings_local_over_half_abs_group"] = int(sum(x is not None and x>.5 for x in ringvals))
    m["n_cells_B_up_Hspecies_down"]=int(np.sum((D[:,:,0]>0)&(D[:,:,1]<0)))
    rng=np.random.default_rng(20261201)
    groups=[np.array([i for i,r in enumerate(rings) if ctx[r]==c]) for c in ("Camb","Cenrich")]
    draws=np.concatenate([rng.choice(g,(10000,len(g)),replace=True) for g in groups],axis=1)
    # Direct vectorized recomputation of nonlinear ratios on resampled rings.
    b=d[draws]; totals=b.sum(axis=-1)
    s=np.abs(b).sum(axis=-1).mean(axis=(1,2))
    t=np.abs(totals).mean(axis=(1,2))
    u=np.abs(totals.mean(axis=(1,2)))
    def interval(num,den):
        good=den>1e-12
        return {"valid_draws":int(good.sum()),"interval":np.quantile(num[good]/den[good],[.025,.975]).tolist() if good.any() else None}
    m["descriptive_ring_resample_local_over_S"]=interval(s-t,s)
    m["descriptive_ring_resample_local_over_all_hidden"]=interval(s-t,s-u)
    m["local_majority_of_hidden_amplitude"]=m["local_fraction_of_all_hidden_amplitude"] is not None and m["local_fraction_of_all_hidden_amplitude"]>.5
    return m

def run():
    # Known truth: simultaneous offset, pure temporal offset and pure ring offset.
    a=np.array([[[5,0,-5,0],[5,0,-5,0]]],float)
    b=np.array([[[5,0,0,0],[-5,0,0,0]]],float)
    c=np.array([[[5,0,0,0]], [[-5,0,0,0]]],float)
    parent.require(measures(a)["local_cancel_mass"]==10 and measures(b)["within_ring_year_pooling_cancel_mass"]==5 and measures(c)["between_ring_pooling_cancel_mass"]==5,"fixture failure")
    rows,ctx,info=parent.source()
    rings,years,D,L,detail=parent.prepare(rows,ctx)
    prev=json.loads(parent.OUT.read_text())
    parent.require(len(rows)==1150 and years==list(range(1998,2022)) and D.shape==(6,24,len(parent.NAMES)),"parent support changed")
    expected=prev["N_effects"]["all"]["all_rings"]
    err=max(abs(D[:,:,i].mean()-expected[k]["mean_N_enriched_minus_ambient"]) for i,k in enumerate(parent.NAMES))
    parent.require(err<1e-8,"parent mean replay mismatch")
    from collections import Counter
    counts=Counter(r["pid"] for r in rows)
    fixed=[r for r in rows if counts[r["pid"]]==len(years)]
    rr,yy,DD,LL,_=parent.prepare(fixed,ctx,years)
    parent.require(len(set(r["pid"] for r in fixed))==46 and yy==years and rr==rings,"parent complete roster changed")
    return {"status":"BIOCON_RING_YEAR_CANCELLATION_COMPLETE","source_support":info,"parent_mean_max_abs_error":float(err),
            "n_years":len(years),"n_rings":len(rings),"all":summarize(D,rings,ctx),
            "complete_46_plot_sensitivity":summarize(DD,rr,ctx),"scope":"one original field; descriptive nested treatment contrast cancellation, not active compensation or FD causation",
            "no_raw_records_exported":True}

if __name__=="__main__":
    try: j=run()
    except Exception as e: j={"status":"SOURCE_OR_DESIGN_HOLD","error":str(e)[:200]}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(j,indent=2)+"\n")
    print(json.dumps(j))
    if j["status"]!="BIOCON_RING_YEAR_CANCELLATION_COMPLETE":raise SystemExit(1)
