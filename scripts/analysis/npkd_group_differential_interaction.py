#!/usr/bin/env python3
"""NPK-D reported-numeric functional group contrasts, no missing-to-zero fill.
Aggregate-only source accounting; not plot/block-matched allocation.
"""
from __future__ import annotations
import collections, importlib.util, io, json, math, re
from pathlib import Path
import numpy as np
import openpyxl
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/npkd_group_differential_interaction_20261130_v0_1.json"
GROUPS=("graminoids","forbs","legumes","woody")
C=((0,0),(1,0),(0,1),(1,1))
ARM=("control","nutrient","drought","joint")
NBOOT=10000
SEED=20261130

def require(x,msg):
    if not x:raise ValueError(msg)

def load_parent():
    p=ROOT/"scripts/analysis/npkd_site_marginal_interaction_transfer.py"
    s=importlib.util.spec_from_file_location("parent_npkd",p)
    require(s is not None and s.loader is not None,"parent source module unavailable")
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def source():
    m=load_parent()
    rows,by,support=m.read_total(m.get("total"))
    parent=json.loads((ROOT/"results/npkd_site_marginal_interaction_transfer_20261129_v0_1.json").read_text())
    i=m.interaction(rows);p=m.predict(rows)
    require(len(rows)==26 and support["original_records"]==491,"parent total cohort changed")
    for k in ("log_interaction","additive_interaction_original_mass_units"):
        require(abs(i[k]["site_equal_mean"]-parent["site_interactions"][k]["site_equal_mean"])<1e-10,"parent interaction replay changed")
    for k in ("intercept_vs_null","AI_vs_null","AI_vs_intercept"):
        require(abs(p[k]["gain"]-parent["prediction"][k]["gain"])<1e-10,"parent prediction replay changed")
    b=openpyxl.load_workbook(io.BytesIO(m.get("group")),read_only=True,data_only=True)
    require(set(GROUPS)<=set(b.sheetnames),"original group workbook sheets missing")
    values=collections.defaultdict(list)
    unresolved=collections.Counter()
    meta={}
    valid_sites={r["site"] for r in rows}
    def canon(x):return re.sub(r"[\s.,_-]+","",x.casefold(),flags=re.ASCII)
    canonical={canon(k):k for k in valid_sites}
    require(len(canonical)==26 and all(canonical),"format-only total site key collision or empty key")
    # Source key dictionary verified in identifier-only CI #46444252758.
    suffix_re=re.compile(r"^(.+?)[.,](ar|au|cn|de|es|it|nl|us|za)$",re.I)
    countries=collections.defaultdict(set)
    matched_by_country_suffix=set()
    for g in GROUPS:
        s=b[g];rr=list(s.values);h=list(rr[0]);keys=[]
        for j,c in enumerate(("biom_c","biom_n","biom_d","biom_nd")):
            require(h.count(c)==1,"original group mass column not unique")
            k=h.index(c);sites=[u for u in range(k) if h[u]=="site_code"]
            require(bool(sites),"missing literal preceding site code")
            keys.append((sites[-1],k,j))
        stats=collections.Counter();tokens=collections.Counter();matched_by_arm=collections.Counter();keyed_by_arm=collections.Counter()
        unknown=set()
        for r in rr[1:]:
            for i,k,j in keys:
                site=str(r[i]).strip() if r[i] is not None else ""
                token=str(r[k]).strip() if r[k] is not None else ""
                if not site and not token:continue
                # Literal unknown/nonnumeric values are not imputed. Count their
                # source shapes, not any numeric individual values.
                try:z=m.number(r[k],g+"."+h[k])
                except ValueError:
                    z=None
                    tokens["".join("d" if ch.isdigit() else ch for ch in token)[:40]]+=1
                if not site:
                    stats["mass_record_without_site_key"]+=1
                    continue
                if site in valid_sites:stats["exact_site_code_matches"]+=1
                elif canon(site) in canonical:
                    stats["format_only_site_code_matches"]+=1
                    site=canonical[canon(site)]
                else:
                    alias=suffix_re.fullmatch(site)
                    stem=canon(alias.group(1)) if alias else None
                    if alias is not None and stem in canonical:
                        stats["country_suffix_site_stem_matches"]+=1
                        site=canonical[stem]
                        countries[site].add(alias.group(2).lower())
                        matched_by_country_suffix.add(site)
                    else:
                        stats["records_with_unmatched_site_code"]+=1;unknown.add(site);continue
                keyed_by_arm[j]+=1
                if z is None:
                    stats["unresolved_keyed_mass"]+=1
                    unresolved[(site,j)]+=1
                    continue
                require(z>=0 and math.isfinite(z),"negative/nonfinite group mass")
                values[(site,j,g)].append(z)
                stats["valid_numeric_matched_records"]+=1
                if z==0:stats["explicit_numeric_zero"]+=1
                matched_by_arm[j]+=1
        meta[g]={"source_sheet_body_rows":len(rr)-1,"record_status":dict(stats),
                 "unresolved_nonnumeric_token_shapes":dict(tokens),"unmatched_site_code_count":len(unknown),
                 "numeric_records_by_arm":[matched_by_arm[j] for j in range(4)],
                 "all_keyed_matched_records_by_arm":[keyed_by_arm[j] for j in range(4)]}
    b.close()
    require(all(len(cs)==1 for cs in countries.values()),"conflicting original country suffixes for matched site stem")
    support["country_suffix_unique_stem_matched_sites"]=len(matched_by_country_suffix)
    support["literal_and_format_only_crosswalk_initial_HOLD_preserved"]=True
    return rows,by,values,unresolved,meta,support

def summarize(x,draw=None):
    x=np.asarray(x,float)
    require(len(x)>0 and np.isfinite(x).all(),"nonfinite descriptive vector")
    out={"mean":float(x.mean()),"median":float(np.median(x)),"min_max":[float(x.min()),float(x.max())],
         "positive_sites":int((x>1e-12).sum()),"negative_sites":int((x< -1e-12).sum()),
         "zero_sites":int((np.abs(x)<=1e-12).sum())}
    if draw is not None:out["paired_site_mean_95_interval"]=np.quantile(x[draw].mean(axis=1),[.025,.975]).tolist()
    return out

def study(rows,by,v,strict):
    """Observed numeric records: not an unconditional plant biomass estimate."""
    chosen=[];exclusions=collections.Counter()
    for r in rows:
        s=r["site"]
        g=[[v.get((s,j,k),[]) for j in range(4)] for k in GROUPS[:2]]
        if any(len(x)<3 for k in g for x in k):
            exclusions["fewer_than_3_numeric_in_any_group_arm"]+=1;continue
        if strict and any(len(g[k][j])!=len(by[(s,C[j])]) for k in range(2) for j in range(4)):
            exclusions["numeric_count_not_equal_total_in_every_arm"]+=1;continue
        B=np.asarray([[np.mean(x) for x in k] for k in g])
        if np.any(B<=0):
            exclusions["nonpositive_group_mean"]+=1;continue
        chosen.append((r,B))
    n=len(chosen)
    out={"n_sites":n,"excluded_site_counts":dict(exclusions),
         "exact_count_sensitivity":strict,"minimum_numeric_records_per_group_arm":3,
         "unconditional_share_inferred":False,"group_record_counts_equal_total_all_arms_required":strict}
    if n<5:
        out["status"]="INSUFFICIENT_SUPPORT_FOR_DESCRIPTIVE_CONTRAST";return out
    A=np.log(np.asarray([B for r,B in chosen]))
    T=np.log(np.asarray([r["B"] for r,B in chosen]))
    def factors(x):
        return {"log_interaction":x[...,3]-x[...,1]-x[...,2]+x[...,0],
                "log_nutrient_without_drought":x[...,1]-x[...,0],
                "log_nutrient_with_drought":x[...,3]-x[...,2],
                "log_drought_without_nutrient":x[...,2]-x[...,0],
                "log_drought_with_nutrient":x[...,3]-x[...,1],
                "log_joint_vs_control":x[...,3]-x[...,0]}
    vals=factors(A);tot=factors(T)
    draw=np.random.default_rng(SEED).integers(0,n,(NBOOT,n)) if n>=15 else None
    result={}
    for k,vv in vals.items():
        result[k]={}
        for label,x in (("graminoids",vv[:,0]),("forbs",vv[:,1]),("graminoids_minus_forbs",vv[:,0]-vv[:,1]),("same_site_total",tot[k])):
            st=summarize(x,draw)
            st["geometric_relative_change_percent"]=100*math.expm1(st["mean"])
            if draw is not None:st["geometric_relative_change_95_interval_percent"]=[100*math.expm1(z) for z in st["paired_site_mean_95_interval"]]
            result[k][label]=st
    out.update({"status":"PAIRED_SITE_REPORTED_NUMERIC_CONTRAST_COMPLETE" if n>=15 else "SMALL_SUPPORT_DESCRIPTIVE_ONLY",
                "bootstrap_draws":NBOOT if draw is not None else 0,
                "log_contrasts":result,
                "opposite_sign_group_log_interaction_sites":int(np.sum(vals["log_interaction"][:,0]*vals["log_interaction"][:,1]<0)),
                "positive_differential_interaction_sites":result["log_interaction"]["graminoids_minus_forbs"]["positive_sites"]})
    return out

def accounting(rows,by,v,unresolved):
    # No row-wise join. Check aggregate numerical closure using reported sums.
    armcounts=collections.Counter()
    armpasses=collections.Counter()
    sitepass=[];miss_groups=collections.Counter()
    relative=[];minmax=[]
    for r in rows:
        s=r["site"];ok=True;gr=[];tot=[]
        for j,c in enumerate(C):
            x=[v.get((s,j,k),[]) for k in GROUPS]
            n=len(by[(s,c)])
            t=sum(by[(s,c)])
            a=np.array([sum(z) for z in x])
            err=float(a.sum()-t)
            lim=.05*(n+sum(len(z) for z in x))+1e-6*abs(t)
            if t>0 and sum(len(z) for z in x)>0:relative.append(err/t)
            if any(len(z)>n for z in x):armcounts["any_group_count_exceeds_total"]+=1
            if unresolved[(s,j)]:armcounts["has_unresolved_keyed_mass"]+=1
            if abs(err)<=lim:armcounts["mass_closure_only"]+=1
            passes=(all(len(z)<=n for z in x) and np.any(a>0) and not unresolved[(s,j)] and abs(err)<=lim)
            if passes:
                armpasses[ARM[j]]+=1
                for k,z in zip(GROUPS,x):
                    if not z:miss_groups[k]+=1
            else:ok=False
            gr.append(a/n);tot.append(t/n)
        if ok:sitepass.append((np.array(gr),np.asarray(tot)))
    n=len(sitepass)
    out={"n_site_arms":4*len(rows),"arm_diagnostics":dict(armcounts),
         "qualified_arms_by_context":dict(armpasses),"qualified_arm_count":sum(armpasses.values()),
         "qualified_arms_without_numeric_records_by_group":dict(miss_groups),
         "all_four_arms_closure_sites":n,
         "matched_numeric_arm_relative_reported_sum_minus_total_quantiles":np.quantile(relative,[0,.25,.5,.75,1]).tolist() if relative else None,
         "n_arms_with_any_matched_numeric_record":len(relative),
         "unconditional_allocation_certified":False,
         "no_inference_of_absence_from_unreported_rows":True}
    if n<5:
        out["status"]="INSUFFICIENT_ALL_ARM_MASS_CLOSURE_SUPPORT";return out
    G=np.array([x for x,y in sitepass]);T=np.array([y for x,y in sitepass])
    d=G[:,3,:]-G[:,1,:]-G[:,2,:]+G[:,0,:]
    dt=T[:,3]-T[:,1]-T[:,2]+T[:,0];residual=dt-d.sum(axis=1)
    draw=np.random.default_rng(SEED+1).integers(0,n,(NBOOT,n)) if n>=15 else None
    means={k:summarize(d[:,i],draw) for i,k in enumerate(GROUPS)}
    means.update({"total":summarize(dt,draw),"unclassified_residual":summarize(residual,draw)})
    den=np.abs(d).sum(axis=1);use=den>1e-12
    cd=1-np.abs(d[use].sum(axis=1))/den[use]
    out.update({"status":"ACCOUNTING_EQUIVALENT_DESCRIPTIVE_COMPLETE","group_additive_interaction_g_m2_equivalent":means,
                "opposite_sign_G_F_additive_interaction_sites":int(np.sum(d[:,0]*d[:,1]<0)),
                "cancellation_defined_sites":int(use.sum()),"cancellation_fraction":summarize(cd) if len(cd) else None,
                "group_absolute_interaction_sum_median":float(np.median(den))})
    GF=G[:,:,:2].sum(axis=2)
    pos=np.all(GF>0,axis=1)
    out["share_defined_sites"]=int(pos.sum())
    if pos.sum()>=5:
        a=G[pos,:,0]/GF[pos]
        q=a[:,3]-a[:,1]-a[:,2]+a[:,0]
        bdraw=np.random.default_rng(SEED+2).integers(0,len(q),(NBOOT,len(q))) if len(q)>=15 else None
        out["reported_G_share_among_G_F_additive_interaction_pp"]=summarize(100*q,bdraw)
    return out

def run():
    r,by,v,u,meta,s=source()
    return {"status":"GROUP_REPORTED_RECORDS_AND_ACCOUNTING_COMPLETE","source_version":"10.6084/m9.figshare.27249012.v1",
            "source_total_replayed":True,"source_support":s,"group_source_metadata":meta,
            "primary_reported_numeric_records":study(r,by,v,False),"equal_count_sensitivity":study(r,by,v,True),
            "aggregate_source_mass_accounting":accounting(r,by,v,u),
            "strict_plot_block_allocation_HOLD":True,"exact_string_group_site_crosswalk_HOLD":True,"format_only_unique_site_crosswalk":True,"nd_meaning_unresolved":True,
            "no_zero_fill":True,"no_CE_SE_FD_effect":True,"raw_rows_exported":False}

if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_CALCULATION_HOLD","error_type":type(e).__name__,"reason":str(e)[:200] if isinstance(e,ValueError) else "source/parser gate"}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(j,ensure_ascii=False))
    if j["status"]!="GROUP_REPORTED_RECORDS_AND_ACCOUNTING_COMPLETE":raise SystemExit(1)
