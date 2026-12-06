#!/usr/bin/env python3
"""Reference-height realized biomass-weighted FD, fixed BioCON 16 species."""
import collections,json,math
from pathlib import Path
import numpy as np
import biocon_16spp_biomass_allocation as parent
import biocon_gift31_height_adapter as gift
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/biocon_reference_height_fd_20261206_v0_1.json"
SPECIES=tuple(s for g in parent.GNAMES for s in parent.GROUPS[g])
G=np.repeat(np.arange(4),4)
CROSSWALK={"Agropyron repens":"Elymus repens","Koeleria cristata":"Koeleria macrantha",
"Andropogon gerardi":"Andropogon gerardii","Petalostemum villosum":"Dalea villosa"}
NAMES=("B_total","Q","G","Q_within","Q_between","CWM_height","scored_mass","scored_fraction")
CHECK=parent.require

def source_trait():
    query={s:CROSSWALK.get(s,s).casefold() for s in SPECIES}
    CHECK(len(set(query.values()))==16,"nonunique source crosswalk")
    ht,info=gift.trait_map(set(query.values()))
    roster=[i for i,s in enumerate(SPECIES) if query[s] in ht]
    vals=[ht[query[SPECIES[i]]] for i in roster]
    counts={g:int(sum(G[i]==j for i in roster)) for j,g in enumerate(parent.GNAMES)}
    meta={"crosswalk":CROSSWALK,"target_names":query,"n_scored":len(roster),"scored_names":[SPECIES[i] for i in roster],
          "unscored_names":[s for i,s in enumerate(SPECIES) if i not in roster],"scored_counts_by_guild":counts,"GIFT":info}
    return roster,vals,meta

def source_mass():
    captured=[];old=parent.calculate
    def capture(x,indices):
        canonical=np.concatenate([np.asarray(x,float)[i] for i in indices])
        result=old(x,indices)
        CHECK(len(canonical)==16 and abs(canonical.sum()-result[0][0])<1e-8,"source species capture")
        captured.append(canonical)
        return result
    parent.calculate=capture
    try:rows,ctx,info=parent.source()
    finally:parent.calculate=old
    CHECK(len(rows)==len(captured)==1150,"parent source count")
    rings,years,D,L,_=parent.prepare(rows,ctx)
    prev=json.loads(parent.OUT.read_text())
    expected=prev["N_effects"]["all"]["all_rings"]
    error=max(abs(D[:,:,i].mean()-expected[k]["mean_N_enriched_minus_ambient"]) for i,k in enumerate(parent.NAMES))
    CHECK(error<1e-8 and years==list(range(1998,2022)),"parent replay")
    return [dict(r,mass=x) for r,x in zip(rows,captured)],ctx,info,float(error)

def endpoint(x,roster,h):
    z=x[roster];B=float(x.sum());S=float(z.sum())
    CHECK(S>0 and B>0,"zero covered-roster mass in qualified original record")
    p=z/S;D=np.abs(h[:,None]-h[None,:]);g=G[roster];same=g[:,None]==g[None,:]
    W=p[:,None]*p[None,:]*D;Q=float(W.sum());q1=float(W[same].sum());q2=float(W[~same].sum())
    even=float(1-p@p)
    CHECK(abs(Q-q1-q2)<1e-12 and Q<=even+1e-12,"Rao partition")
    return np.array([B,Q,even,q1,q2,p@h,S,S/B])

def grid(rows,ctx,roster,h):
    buckets=collections.defaultdict(list);coverage=collections.defaultdict(list)
    for r in rows:
        v=endpoint(r["mass"],roster,h)
        buckets[(r["ring"],r["year"],r["n"])].append(v);coverage[r["n"]].append(v[-1])
    rings=sorted(ctx);A=np.empty((6,24,2,len(NAMES)))
    for i,r in enumerate(rings):
        for j,y in enumerate(parent.YEARS):
            for k,n in enumerate(("Namb","Nenrich")):
                b=buckets[(r,y,n)];CHECK(len(b)>=2,"common-year arm support")
                A[i,j,k]=np.mean(b,axis=0)
    d=A[:,:,1]-A[:,:,0]
    CHECK(np.max(np.abs(d[:,:,1]-d[:,:,3]-d[:,:,4]))<1e-12,"contrast partition")
    cov={n:{"n":len(v),"min_median_max":np.quantile(v,[0,.5,1]).tolist(),"n_below_70pct":int(np.sum(np.array(v)<.7-1e-12))} for n,v in coverage.items()}
    return rings,A,d,cov

def interval(x,ctx,rings,seed=20261206):
    # x is one longitudinal mean per original ring. Descriptive only.
    rng=np.random.default_rng(seed)
    ii=[np.array([i for i,r in enumerate(rings) if ctx[r]==c]) for c in ("Camb","Cenrich")]
    CHECK([len(i) for i in ii]==[3,3],"ring design")
    draw=[rng.choice(i,(10000,3),replace=True) for i in ii]
    boot=(x[draw[0]].mean(axis=1)+x[draw[1]].mean(axis=1))/2
    return np.quantile(boot,[.025,.975],axis=0).T
def summary(d,keys,ctx,rings):
    x=d.mean(axis=1);iv=interval(x,ctx,rings)
    return {k:{"mean":float(x[:,i].mean()),"descriptive_ring_95_interval":iv[i].tolist(),
               "positive_rings":int((x[:,i]>1e-12).sum()),"negative_rings":int((x[:,i]<-1e-12).sum())} for i,k in enumerate(keys)}
def result(rows,ctx,roster,h):
    rings,A,d,cov=grid(rows,ctx,roster,h)
    if min(x["min_median_max"][1] for x in cov.values())<.70-1e-12:
        return {"status":"SCORED_MASS_SUPPORT_HOLD","coverage":cov}
    out={"status":"COMPLETE","coverage":cov}
    for name,sl in (("all",slice(None)),("early",slice(0,12)),("late",slice(12,24))):
        D=d[:,sl];L=A[:,sl]
        out[name]={"contrast":summary(D,NAMES,ctx,rings),"arm_means":{a:dict(zip(NAMES,map(float,L[:,:,i].mean(axis=(0,1))))) for i,a in enumerate(("Namb","Nenrich"))},
          "ring_year_joint_signs":{"B_up_Q_down":int(np.sum((D[:,:,0]>0)&(D[:,:,1]<0))),"B_down_Q_down":int(np.sum((D[:,:,0]<0)&(D[:,:,1]<0))),
            "B_up_Q_up":int(np.sum((D[:,:,0]>0)&(D[:,:,1]>0))),"B_down_Q_up":int(np.sum((D[:,:,0]<0)&(D[:,:,1]>0))),"n":int(D.shape[0]*D.shape[1])},
          "by_CO2":{c:dict(zip(NAMES,map(float,D[[i for i,r in enumerate(rings) if ctx[r]==c]].mean(axis=(0,1))))) for c in ("Camb","Cenrich")}}
    valid=np.all(A[:,:,:,2]>1e-12,axis=2)
    cond={"n_supported_ring_years":int(valid.sum()),"n_per_ring":valid.sum(axis=1).tolist()}
    if np.all(valid.sum(axis=1)>=20):
        # Equal ring weights over each ring's supported years.
        x=[]
        for i in range(6):
            a=A[i,valid[i],0];b=A[i,valid[i],1];u=a[:,1]/a[:,2];v=b[:,1]/b[:,2]
            e=(u+v)/2*(b[:,2]-a[:,2]);c=(a[:,2]+b[:,2])/2*(v-u);q=b[:,1]-a[:,1]
            CHECK(np.max(np.abs(q-e-c))<1e-12,"conditional decomposition")
            x.append(np.column_stack([q,v-u,e,c]).mean(axis=0))
        x=np.array(x)
        cond.update({"status":"COMPLETE","summary":summary(x[:,None,:],("restricted_delta_Q","delta_D","encounter","distance"),ctx,rings)})
    else:cond["status"]="CONDITIONAL_SUPPORT_HOLD"
    out["conditional"]=cond
    return out
def run():
    z=endpoint(np.ones(16),[0,4],np.array([0.,1.]))
    CHECK(abs(z[1]-.5)<1e-12 and z[3]==0 and abs(z[4]-.5)<1e-12,"synthetic pair")
    roster,vals,meta=source_trait()
    primary=len(roster)==16
    out={"status":"TRAIT_SOURCE_AUDIT_COMPLETE","source":meta,"primary_status":"ADMITTED" if primary else "FULL_ROSTER_HOLD","partial_status":"NOT_APPLICABLE" if primary else "PENDING","no_raw_rows_or_trait_values_exported":True}
    print("TRAIT_SUPPORT",json.dumps({"n":len(roster),"by_guild":meta["scored_counts_by_guild"],"missing":meta["unscored_names"]}),flush=True)
    if len(roster)<12 or min(meta["scored_counts_by_guild"].values())<2:
        out["partial_status"]="PARTIAL_ROSTER_SUPPORT_HOLD";return out
    h=np.log(np.asarray(vals,float));CHECK(h.max()>h.min(),"constant trait");h=(h-h.min())/(h.max()-h.min())
    rows,ctx,info,error=source_mass()
    out.update({"original_source_support":info,"parent_mean_max_error":error})
    if any(r["mass"][roster].sum()<=0 for r in rows):
        out["status"]="ZERO_SCORED_MASS_HOLD";return out
    a=result(rows,ctx,roster,h)
    if a["status"]!="COMPLETE":
        out["status"]=a["status"];out["diagnostic"]=a;return out
    counts=collections.Counter(r["pid"] for r in rows)
    fixed=[r for r in rows if counts[r["pid"]]==24]
    CHECK(len(set(r["pid"] for r in fixed))==46,"complete plot support")
    out.update({"status":"BIOCON_REFERENCE_HEIGHT_FD_COMPLETE","analysis_arm":"full_16_species" if primary else "partial_roster_sensitivity",
        "primary_status":"COMPLETE" if primary else "FULL_ROSTER_HOLD","partial_status":"COMPLETE" if not primary else "NOT_APPLICABLE",
        "results":a,"complete_46_plot_sensitivity":result(fixed,ctx,roster,h)})
    return out
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:250]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    print(json.dumps(j))
    if j["status"]=="SOURCE_OR_DESIGN_HOLD":raise SystemExit(1)
