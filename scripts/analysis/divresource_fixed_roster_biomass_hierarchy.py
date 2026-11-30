#!/usr/bin/env python3
"""Fixed-roster grass/forb biomass hierarchy, one field experiment."""
from __future__ import annotations
import collections, hashlib, importlib.util, json, math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/divresource_fixed_roster_biomass_hierarchy_20261201_v0_1.json"
KEYS=("B","grass_mass","forb_mass","grass_share","forb_share","H_species","H_group","H_within","effective_species","effective_groups","top_share","realized_richness")
def check(ok,msg):
    if not ok:raise ValueError(msg)
def load(p,name):
    s=importlib.util.spec_from_file_location(name,ROOT/p)
    check(s is not None and s.loader is not None,"source module missing")
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def H(v):
    a=np.asarray(v,float);a=a[a>0];return float(-np.sum(a*np.log(a)))
def endpoint(y,g):
    y=np.asarray(y,float);g=np.asarray(g,int)
    check(np.all(np.isfinite(y)) and np.all(y>=0) and y.sum()>0,"invalid or zero source mixture mass")
    B=float(y.sum());p=y/B
    q=np.array([p[g==1].sum(),p[g==0].sum()])
    mg=np.array([y[g==1].sum(),y[g==0].sum()])
    within=sum(q[i]*H(p[g==label]/q[i]) for i,label in enumerate((1,0)) if q[i]>0)
    hs=H(p);hg=H(q)
    check(abs(hs-hg-within)<1e-10 and abs(B-mg.sum())<1e-8,"entropy/mass partition failed")
    return np.array([B,*mg,*q,hs,hg,within,math.exp(hs),math.exp(hg),p.max(),sum(y>0)],float)
def vector(v):return dict(zip(KEYS,map(float,v)))
def source():
    a=load("scripts/analysis/divresource_2013_source_adapter.py","original")
    audit,effects=a.source_adapter()
    check(audit["source_matched_author_NE"]==64 and audit["original_species_sum_matches_BM_at_printed_precision"]==96,"parent original source identity failure")
    old=json.loads((ROOT/"results/divresource_2013_pool_transfer_v0_1.json").read_text())
    for k in ("B","NDE"):
        check(abs(effects["endpoint_results"][k]["pool_equal_gain"]-old["results"]["endpoint_results"][k]["pool_equal_gain"])<1e-10,"parent frozen scores changed")
    src=load("scripts/source/divresource_2013_original_schema.py","raw")
    raw=src.get("s008")
    check(hashlib.sha256(raw).hexdigest()==a.S5_SHA,"pinned S5 mismatch")
    rr=a.source_records(src,raw,a.H5,96)
    buckets=collections.defaultdict(list)
    for r in rr:
        n=int(r["SR"])
        if n not in (2,4):continue
        sp=tuple(sorted(x for x in a.SP if r[x]!="NA"))
        check(len(sp)==n,"original roster changed")
        y=[float(a.decimal(r[x])) for x in sp];g=[a.CLASSES[x][0] for x in sp]
        val=endpoint(y,g)
        typ="mixed_group" if len(set(g))==2 else "single_group"
        key=(r["Pool"],sp,int(r["S"]),int(r["F"]))
        buckets[key].append(val)
    primary=[];pairs=[]
    for p,sp,s,f in sorted(buckets):
        if f!=0:continue
        a0=buckets[(p,sp,s,0)];a1=buckets.get((p,sp,s,1),[])
        n=len(sp);expected=2 if n==4 else 1
        check(len(a0)==len(a1)==expected,"original matched roster treatment counts differ")
        v0=np.mean(a0,axis=0);v1=np.mean(a1,axis=0);d=v1-v0
        check(abs(d[0]-d[1]-d[2])<1e-8 and abs(d[5]-d[6]-d[7])<1e-10,"matched contrast identity failed")
        g=[a.CLASSES[x][0] for x in sp]
        row={"pool":p,"shade":s,"richness":n,"group_type":"mixed_group" if len(set(g))==2 else "single_group",
             "N0":v0,"N1":v1,"d":d}
        (primary if n==4 else pairs).append(row)
    check(len(primary)==4 and len(pairs)==24,"frozen 4+24 comparison strata changed")
    check(len(buckets)==56,"original 56 source roster-treatment cells changed")
    return primary,pairs,audit
def summarize(rows):
    d=np.array([r["d"] for r in rows]);z=d.mean(axis=0)
    a0=np.mean([r["N0"] for r in rows],axis=0)
    a1=np.mean([r["N1"] for r in rows],axis=0)
    den=np.abs(d[:,1:3]).sum(axis=1);use=den>1e-12
    netden=float(np.abs(z[1:3]).sum())
    return {"n_matched_strata":len(rows),"mean_N0":vector(a0),"mean_N1":vector(a1),"mean_fertilized_minus_unfertilized":vector(z),
            "positive_strata":dict(zip(KEYS,map(int,(d>1e-12).sum(axis=0)))),
            "negative_strata":dict(zip(KEYS,map(int,(d< -1e-12).sum(axis=0)))),
            "opposing_grass_forb_mass_sign_strata":int(np.sum(d[:,1]*d[:,2]<0)),
            "mean_stratum_cancellation":float(np.mean(1-np.abs(d[use,1]+d[use,2])/den[use])) if np.any(use) else None,
            "grand_mean_cancellation":1-abs(z[1]+z[2])/netden if netden>1e-12 else None}
def run():
    # Known truth: fixed guild weights, purely within-guild change.
    z=endpoint([1,1,1,1],[0,0,1,1]);w=endpoint([2,0,2,0],[0,0,1,1])
    check(abs(z[6]-w[6])<1e-12 and abs(w[7])<1e-12,"synthetic hierarchy fixture")
    primary,pairs,audit=source()
    check(sum(r["group_type"]=="mixed_group" for r in pairs)==16,"source mixed-group pair counts changed")
    return {"status":"DIVRESOURCE_FIXED_ROSTER_HIERARCHY_COMPLETE","source_audit":audit,"prior_source_model_replayed":True,
      "primary_4_species":{"physical_plots":16,"all":summarize(primary),
        "by_pool_shade":[{"pool":r["pool"],"shade":r["shade"],**summarize([r])} for r in primary],
        "by_shade":{str(s):summarize([r for r in primary if r["shade"]==s]) for s in (0,1)}},
      "secondary_2_species":{"physical_plots":48,"all":summarize(pairs),
         "by_group_type":{g:summarize([r for r in pairs if r["group_type"]==g]) for g in ("mixed_group","single_group")},
         "by_pool_shade_group_type":[{"pool":p,"shade":s,"group_type":g,**summarize([r for r in pairs if r["pool"]==p and r["shade"]==s and r["group_type"]==g])} for p in ("A","B") for s in (0,1) for g in ("mixed_group","single_group")]},
      "single_field_experiment":True,"no_population_CI":True,"raw_source_rows_exported":False,"not_N_only_replication":True}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","failure_class":type(e).__name__,"reason":str(e)[:160] if isinstance(e,ValueError) else "source/calculation gate"}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    print(json.dumps(j))
    if j["status"]!="DIVRESOURCE_FIXED_ROSTER_HIERARCHY_COMPLETE":raise SystemExit(1)
