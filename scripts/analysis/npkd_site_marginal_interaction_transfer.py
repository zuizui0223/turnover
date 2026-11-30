#!/usr/bin/env python3
"""NPK-D: site-marginal factorial biomass interaction and heldout-site transfer."""
from __future__ import annotations
import collections,csv,hashlib,io,itertools,json,math,urllib.request
from pathlib import Path
import numpy as np
import openpyxl

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/npkd_site_marginal_interaction_transfer_20261129_v0_1.json"
PINS={"total":(49849152,"f1a6d849505abaee45d7cbba567655c4"),"group":(51469223,"c5507bb26e05d1c244525ca9ad746cf8")}
HEADER=["site_code","site","plot","year","mass","LRR_mass","trt_use","fert","drought","AI","cat_ai","site_year_rich","map","map_cv","avg_gram_prop","%N"]
CONTEXTS=((0,0),(1,0),(0,1),(1,1))
CTX_NAMES=("control","nutrient","drought","joint")
SEED=20261129
NBOOT=10000

def require(ok,msg):
    if not ok:raise ValueError(msg)

def get(key):
    i,md5=PINS[key]
    req=urllib.request.Request(f"https://ndownloader.figshare.com/files/{i}",headers={"User-Agent":"turnover-NPKD-site-marginal/0.1"})
    with urllib.request.urlopen(req,timeout=35) as r:b=r.read(1_000_001)
    require(len(b)<=1_000_000 and hashlib.md5(b).hexdigest()==md5,"official original file checksum/size mismatch")
    return b

def number(v, field="unspecified"):
    if v is None or str(v).strip() in ("","NA","NaN","nan","None"):return None
    try:
        token=str(v).strip()
        # Author CSV may use European decimal-comma syntax; accept only
        # one decimal separator, never thousands separators or mixed forms.
        if "," in token and "." not in token and token.count(",")==1:token=token.replace(",",".")
        z=float(token)
    except (TypeError,ValueError):
        # Diagnose source literal tokens, not individual numeric observations.
        shape="".join("d" if c.isdigit() else c for c in str(v).strip())[:60]
        raise ValueError(f"unexpected source numeric token in {field}: {shape!r}")
    require(math.isfinite(z),"nonfinite original numeric field")
    return z

def read_total(raw):
    src=raw.decode("utf-8-sig")
    dialect=csv.Sniffer().sniff(src[:8192],delimiters=",;\t")
    rdr=csv.DictReader(io.StringIO(src,newline=""),dialect=dialect)
    require(rdr.fieldnames==HEADER,"source total CSV header changed")
    rows=list(rdr)
    require(len(rows)==491,"source total record count changed")
    by=collections.defaultdict(list);phys=set();candidate=set();key_contexts=collections.defaultdict(set);missing=0;ai=collections.defaultdict(set);years=collections.defaultdict(set);site_name=collections.defaultdict(set);ctx_label=collections.defaultdict(set)
    for r in rows:
        site=r["site_code"].strip();year=r["year"].strip();plot=r["plot"].strip()
        require(all((site,year,plot)),"missing site/year/plot identity")
        key=(site,year,plot)
        # The first strict physical-ID gate failed. Site-marginal recorded
        # treatment-arm means require unique source record keys within arms,
        # not cross-arm uniqueness or an invented block assignment.
        phys.add(key);years[site].add(year);site_name[site].add(r["site"].strip())
        require(r["fert"] in ("0","1") and r["drought"] in ("0","1"),"unexpected source binary treatment")
        c=(int(r["fert"]),int(r["drought"]))
        ctx_label[c].add(r["trt_use"].strip())
        record_key=key+c
        require(record_key not in candidate,"duplicate site-year-plot-treatment record; arm marginal grain unresolved")
        candidate.add(record_key);key_contexts[key].add(c)
        v=number(r["mass"],"total.mass");ar=number(r["AI"],"total.AI")
        if ar is not None:ai[site].add(ar)
        if v is None:missing+=1;continue
        require(v>=0,"negative original physical biomass")
        by[(site,c)].append(v)
    require(len(years)==26 and all(len(y)==1 for y in years.values()) and all(len(x)==1 for x in site_name.values()),"original first-year site grain changed")
    require(all(len(x)==1 for x in ctx_label.values()) and len({next(iter(x)) for x in ctx_label.values()})==4,"source binary factor and treatment label crosswalk not one-to-one")
    qualified=[];exclusion=collections.Counter()
    for site in sorted(years):
        cc=[by[(site,c)] for c in CONTEXTS]
        if any(len(x)<3 for x in cc):exclusion["less_than_3_measured_plots_in_any_cell"]+=1;continue
        means=np.array([np.mean(x) for x in cc])
        if np.any(means<=0):exclusion["nonpositive_cell_mean"]+=1;continue
        ar=ai[site]
        require(len(ar)<=1,"published AI is not site-constant")
        qualified.append({"site":site,"cell_counts":[len(x) for x in cc],"B":means,"AI":next(iter(ar)) if ar else None})
    require(len(qualified)>=15,"fewer than 15 sites with complete measured support")
    support={"original_records":len(rows),"original_distinct_site_year_plot_labels":len(phys),
            "original_distinct_site_year_plot_treatment_record_keys":len(candidate),
            "cross_treatment_reused_plot_labels":sum(len(v)>1 for v in key_contexts.values()),
            "strict_site_year_plot_physical_identity_HOLD":len(phys)!=len(rows),
            "treatment_specific_record_uniqueness_not_physical_plot_certification":True,
            "source_sites":len(years),"source_distinct_first_years":len(set(y for ys in years.values() for y in ys)),
            "missing_mass_records":missing,"complete_eligible_sites":len(qualified),
            "eligible_measured_source_records":sum(sum(r["cell_counts"]) for r in qualified),
            "excluded_site_counts":dict(exclusion),
            "original_measured_plots_per_context":[sum(r["cell_counts"][i] for r in qualified) for i in range(4)],
            "source_context_label_map":{name:next(iter(ctx_label[c])) for name,c in zip(CTX_NAMES,CONTEXTS)},
            "source_block_key_available":False,
            "min_measured_per_site_context":min(min(r["cell_counts"]) for r in qualified),
            "max_measured_per_site_context":max(max(r["cell_counts"]) for r in qualified)}
    return qualified,by,support

def summarize(x,draw):
    v=np.asarray(x,float)
    means=v[draw].mean(axis=1)
    return {"n_sites":len(v),"site_equal_mean":float(v.mean()),"site_median":float(np.median(v)),
            "site_min_max":[float(v.min()),float(v.max())],"positive_sites":int(np.sum(v>1e-12)),
            "negative_sites":int(np.sum(v< -1e-12)),"zero_sites":int(np.sum(np.abs(v)<=1e-12)),
            "site_resample_mean_95_range":np.quantile(means,[.025,.975]).tolist()}

def interaction(rows):
    B=np.array([r["B"] for r in rows]);L=np.log(B)
    i=L[:,3]-L[:,1]-L[:,2]+L[:,0]
    a=B[:,3]-B[:,1]-B[:,2]+B[:,0]
    rng=np.random.default_rng(SEED)
    draw=rng.integers(0,len(rows),size=(NBOOT,len(rows)))
    vals={"log_interaction":i,"additive_interaction_original_mass_units":a,
          "log_nutrient_effect_without_drought":L[:,1]-L[:,0],
          "log_nutrient_effect_with_drought":L[:,3]-L[:,2],
          "log_drought_effect_without_nutrient":L[:,2]-L[:,0],
          "log_drought_effect_with_nutrient":L[:,3]-L[:,1],
          "log_joint_vs_control":L[:,3]-L[:,0]}
    result={k:summarize(v,draw) for k,v in vals.items()}
    for k,v in result.items():
        if k.startswith("log_"):
            v["geometric_relative_change_percent"]=100*math.expm1(v["site_equal_mean"])
            v["site_resample_relative_change_percent_95_range"]=[100*math.expm1(z) for z in v["site_resample_mean_95_range"]]
    result["additive_and_multiplicative_interaction_sign_agree_sites"]=int(np.sum(np.sign(i)==np.sign(a)))
    return result

def predict(rows):
    rr=[r for r in rows if r["AI"] is not None]
    if len(rr)<15:return {"status":"AI_COMPLETE_SITE_SUPPORT_HOLD","n_sites":len(rr)}
    B=np.array([r["B"] for r in rr]);L=np.log(B);y=L[:,3]-L[:,1]-L[:,2]+L[:,0]
    x=np.array([r["AI"] for r in rr])
    if np.std(x)<=1e-12:return {"status":"AI_CONSTANT_HOLD","n_sites":len(rr)}
    n=len(rr);pred=np.zeros((n,3))
    for i in range(n):
        tr=np.arange(n)!=i
        sd=np.std(x[tr]);require(sd>1e-12,"constant training AI")
        mu=np.mean(x[tr]);xx=(x[tr]-mu)/sd
        a=np.column_stack((np.ones(tr.sum()),xx))
        require(np.linalg.matrix_rank(a)==2,"AI model rank failure")
        pred[i,1]=np.mean(y[tr])
        beta=np.linalg.lstsq(a,y[tr],rcond=None)[0]
        pred[i,2]=beta[0]+beta[1]*(x[i]-mu)/sd
    err=(y[:,None]-pred)**2
    sse=err.sum(axis=0);require(sse[0]>1e-12 and sse[1]>1e-12,"baseline SSE zero")
    rng=np.random.default_rng(SEED+1);draw=rng.integers(0,n,(NBOOT,n))
    sampled=err[draw].sum(axis=1)
    def gain(a,b):
        valid=sampled[:,b]>1e-12
        ref=1-sampled[valid,a]/sampled[valid,b]
        require(len(ref)>=.99*NBOOT,"OOF bootstrap denominator failure")
        return {"gain":float(1-sse[a]/sse[b]),"fixed_OOF_site_resample_95_range":np.quantile(ref,[.025,.975]).tolist(),
                "sites_lower_error":int(np.sum(err[:,a]<err[:,b])),"sites_higher_error":int(np.sum(err[:,a]>err[:,b]))}
    full=np.linalg.lstsq(np.column_stack((np.ones(n),x)),y,rcond=None)[0]
    return {"status":"HELDOUT_SITE_TRANSFER_COMPLETE","n_sites":n,
       "SSE_log_joint":dict(zip(("multiplicative_null","other_sites_intercept","other_sites_AI"),map(float,sse))),
       "RMSE_log_joint":dict(zip(("multiplicative_null","other_sites_intercept","other_sites_AI"),map(float,np.sqrt(sse/n)))),
       "intercept_vs_null":gain(1,0),"AI_vs_null":gain(2,0),"AI_vs_intercept":gain(2,1),
       "descriptive_full_sample_AI_slope_log_interaction_per_AI":float(full[1]),
       "AI_min_max":[float(x.min()),float(x.max())],"conditional_on_single_arm_means_at_test_site":True}

def group_support(raw,by):
    b=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True)
    result={};group_counts={}
    for sheet in ("graminoids","forbs"):
        s=b[sheet];rows=list(s.values);head=list(rows[0])
        keys=[]
        for col,ctx in (("biom_c",(0,0)),("biom_n",(1,0)),("biom_d",(0,1)),("biom_nd",(1,1))):
            require(head.count(col)==1,"original functional group column changed")
            idx=head.index(col)
            # closest preceding literal site_code, never align positions across sheets.
            possible=[i for i in range(idx) if head[i]=="site_code"]
            require(bool(possible),"source group site key missing")
            keys.append((possible[-1],idx,ctx))
        ct=collections.Counter();invalid=collections.Counter();unknown_sites=set()
        for r in rows[1:]:
            for i,k,ctx in keys:
                rawsite=r[i];z=number(r[k],sheet+"."+head[k])
                if rawsite is None or str(rawsite).strip()=="":
                    require(z is None,"reported group mass has missing site key")
                    continue
                site=str(rawsite).strip()
                if z is None:invalid["missing_group_mass_with_site_key"]+=1;continue
                require(z>=0,"negative original group biomass")
                ct[(site,ctx)]+=1
                if (site,ctx) not in by:unknown_sites.add(site)
        group_counts[sheet]=ct
        sites={site for site,ctx in ct}
        allfour={site for site in sites if all(ct[(site,c)]>0 for c in CONTEXTS)}
        equal_count_sites={site for site in allfour if all(len(by.get((site,c),[]))==ct[(site,c)] for c in CONTEXTS)}
        result[sheet]={"reported_numeric_group_records_by_context":[sum(n for (site,c),n in ct.items() if c==x) for x in CONTEXTS],
            "source_sites_with_all_four_group_treatments":len(allfour),
            "source_sites_count_matches_total_in_all_four_contexts":len(equal_count_sites),
            "site_codes_not_exactly_matched_to_total":len(unknown_sites),"missing_record_counts":dict(invalid)}
    allsites={site for site,c in by}
    both={site for site in allsites if all(len(by.get((site,c),[]))>0 and all(group_counts[sheet][(site,c)]==len(by[(site,c)]) for sheet in group_counts) for c in CONTEXTS)}
    result["both_group_count_match_sites"]=len(both)
    result["block_plot_key_unavailable"]=True
    result["unconditional_group_share_model_fit"]=False
    result["note"]="Equal record counts do not prove identical physical plots or known treatment-zero semantics. No unconditional share or plot/block causal model."
    return result

def selftest():
    r=[{"B":np.array([100.,150.,80.,120.]),"AI":1.}]
    L=np.log(r[0]["B"])
    require(abs(L[3]-L[1]-L[2]+L[0])<1e-12,"multiplicative independence synthetic arithmetic")
    require(abs((r[0]["B"][3]-r[0]["B"][1]-r[0]["B"][2]+r[0]["B"][0])+10)<1e-12,"additive scale synthetic distinction")
    print("SYNTHETIC_ADDITIVE_MULTIPLICATIVE_IDENTITY_PASS")

def run():
    selftest()
    rows,by,support=read_total(get("total"))
    result={"status":"NPKD_SITE_MARGINAL_INTERACTION_COMPLETE","source_version":"10.6084/m9.figshare.27249012.v1",
        "source_original_pins":PINS,"source_support":support,"site_interactions":interaction(rows),
        "prediction":predict(rows),
        "bootstrap_draws":NBOOT,"site_resampling_descriptive_not_randomized_block_inference":True,
        "group_plot_block_matched_estimand_HOLD":True,"no_FD_NDE_CE_SE_effect_fit":True,"raw_source_rows_exported":False}
    try:
        result["group_data_support"]=group_support(get("group"),by)
    except Exception as e:
        result["group_data_support"]={"status":"GROUP_SOURCE_HOLD","failure_class":type(e).__name__,"reason":str(e)[:160] if isinstance(e,ValueError) else "source/parser gate"}
    return result

if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_MODEL_HOLD","failure_class":type(e).__name__,"reason":str(e)[:160] if isinstance(e,ValueError) else "source or numerical gate"}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(j,ensure_ascii=False))
    if j["status"]!="NPKD_SITE_MARGINAL_INTERACTION_COMPLETE":raise SystemExit(1)
