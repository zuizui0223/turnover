#!/usr/bin/env python3
"""Within-guild maximum-height rank sorting in the original NutNet year-4 cohort.
External GIFT v3.1 public trait source; no source observation rows exported.
"""
from __future__ import annotations
import collections, concurrent.futures, datetime, hashlib, importlib.util, json, math, re
import urllib.request, urllib.parse
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nutnet72_height_sorting_20261201_v0_1.json"
API="https://gift.uni-goettingen.de/api/extended/index3.1.php"
PAGE=10000
GROUPS=("GRAMINOID","FORB")
NBOOT=10000
SEED=20261201
KEYS=("height_rank_CWM","entropy","top_share","tall_half_share","roster_cover_fraction","full_group_cover","scored_roster_cover")

def require(ok,msg):
    if not ok:raise ValueError(msg)

def norm(s):
    return " ".join(str(s or "").replace("_"," ").casefold().strip().split())
def binomial(s):
    v=norm(s)
    return v if re.fullmatch(r"[a-z-]+ [a-z-]+",v) else None
def group(s):
    v=str(s or "").strip().upper()
    return "GRAMINOID" if v in ("GRASS","GRAMINOID") else v

def retrieve(kind,offset,**params):
    url=API+"?"+urllib.parse.urlencode({"query":kind,"startat":offset,"limit":PAGE,**params})
    req=urllib.request.Request(url,headers={"User-Agent":"turnover-NutNet-height-20261201","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=65) as r:
        raw=r.read(16000001)
    require(len(raw)<=16000000,"GIFT response exceeds page cap")
    j=json.loads(raw)
    require(isinstance(j,list) and len(j)<=PAGE,"GIFT response is not expected row list")
    return j,hashlib.sha256(raw).hexdigest()

def pages(kind,minimum,maximum,**params):
    # Public versioned API, bounded parallel chunks; no retry loops.
    out=[];digests=[];heads=set()
    for start in range(0,maximum,PAGE*3):
        offsets=list(range(start,min(start+3*PAGE,maximum),PAGE))
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            res=list(pool.map(lambda i:retrieve(kind,i,**params),offsets))
        stopped=False
        for offset,(rows,digest) in zip(offsets,res):
            if stopped:
                require(not rows,"nonempty GIFT page after terminal page")
                continue
            digests.append({"startat":offset,"n":len(rows),"sha256":digest})
            if rows:
                first=json.dumps(rows[0],sort_keys=True)
                require(first not in heads,"GIFT source repeats a page")
                heads.add(first);out.extend(rows)
            if len(rows)<PAGE:stopped=True
        if stopped:break
    else:raise ValueError("GIFT pagination did not terminate within source cap")
    require(len(out)>=minimum,"GIFT source unexpectedly incomplete")
    return out,digests

def parent():
    spec=importlib.util.spec_from_file_location("prior_nutnet",ROOT/"scripts/analysis/nutnet72_cover_hierarchy.py")
    require(spec is not None and spec.loader is not None,"parent source module missing")
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    raw={k:m.get(k) for k in ("cover","meta")}
    m.get=lambda k:raw[k]
    pairs,coords,support=m.source()
    prior=json.loads((ROOT/"results/nutnet72_cover_hierarchy_20261201_v0_1.json").read_text())
    D=np.array([r["d"] for r in pairs])
    for k in ("H_label","H_group","H_within","total_cover","richness"):
        require(abs(D[:,m.KEYS.index(k)].mean()-prior["hierarchy"]["all_site_differences"][k]["mean"])<1e-10,"prior source hierarchy changed")
    rows=m.parse(raw["cover"],m.HDR)
    return m,rows,coords,support

def original(rows):
    # Keep raw source labels intact; normalize only for exact external match.
    plot=collections.defaultdict(dict);labelgroups=collections.defaultdict(set);normlabels=collections.defaultdict(set)
    plot_arm={}
    for r in rows:
        if float(r["year_trt"])!=4:continue
        c=float(r["max_cover"])
        if c<=0:continue
        s,b,p=(r[k].strip() for k in ("site_code","block","plot"))
        a=r["trt"].strip().casefold();key=(s,b,p)
        t=r["standard_taxon"].strip();g=group(r["functional_group"])
        require(t not in plot[key],"source duplicate taxon label")
        plot[key][t]=(g,c)
        plot_arm[key]=a
        labelgroups[(s,t)].add(g)
        if binomial(t):normlabels[(s,binomial(t))].add(t)
    require(len(plot)==444 and sum(len(v) for v in plot.values())==4934,"original cohort changed")
    bad={k for k,v in labelgroups.items() if len(v)!=1}
    ambiguous={k for k,v in normlabels.items() if len(v)!=1}
    buckets=collections.defaultdict(list)
    for (s,b,p),items in sorted(plot.items()):
        buckets[(s,b,plot_arm[(s,b,p)])].append(items)
    arms={}
    for (s,b,a),pp in buckets.items():
        n=len(pp);v=collections.defaultdict(float)
        for p in pp:
            for t,(g,c) in p.items():v[(g,t)]+=c/n
        arms[(s,b,a)]=dict(v)
    require(len(arms)==432,"original 216 paired blocks not retained")
    names={binomial(t) for (s,t),gs in labelgroups.items() if len(gs)==1 and next(iter(gs)) in GROUPS and binomial(t)}
    return arms,bad,ambiguous,names

def trait_map(names):
    sp,sp_digest=pages("species",300000,600000)
    by_name=collections.defaultdict(set)
    all_ids=set()
    for r in sp:
        n=binomial(r.get("work_species"))
        i=str(r.get("work_ID") or "").strip()
        require(i,"GIFT accepted species has missing work ID")
        require(i not in all_ids,"GIFT species work ID repeated")
        all_ids.add(i)
        if n in names:by_name[n].add(i)
    ids={n:next(iter(v)) for n,v in by_name.items() if len(v)==1}
    tr,tr_digest=pages("traits",55000,150000,traitid="1.6.2",biasref=0,biasderiv=0)
    vals=collections.defaultdict(set);target=set(ids.values());invalid=0
    for r in tr:
        i=str(r.get("work_ID") or "").strip()
        if i not in target:continue
        try:z=float(r.get("trait_value"))
        except (ValueError,TypeError):invalid+=1;continue
        if math.isfinite(z) and z>0:vals[i].add(z)
        else:invalid+=1
    ht={n:next(iter(vals[i])) for n,i in ids.items() if len(vals[i])==1}
    info={"API":API,"trait_id":"1.6.2","unit":"m","aggregation":"GIFT maximum across contributing sources","biasref":0,"biasderiv":0,
          "retrieved_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"species_pages":sp_digest,"trait_pages":tr_digest,
          "accepted_species_rows":len(sp),"height_rows":len(tr),"target_original_binomials":len(names),
          "unique_exact_accepted_names":len(ids),"unambiguous_positive_heights":len(ht),
          "ambiguous_accepted_names":sum(len(v)>1 for v in by_name.values()),
          "target_work_ids_conflicting_height":sum(len(v)>1 for v in vals.values()),"target_invalid_numeric_rows":invalid,
          "live_versioned_not_immutable":True}
    return ht,info

def midranks(x):
    x=np.asarray(x,float)
    return np.array([(np.sum(x<v)+.5*(np.sum(x==v)-1))/(len(x)-1) for v in x],float)

def guild_cases(arms,bad,ambiguous,ht,g):
    cases=[];status=collections.Counter();capture=[]
    blocks=sorted({(s,b) for s,b,a in arms})
    for s,b in blocks:
        others=sorted(k for ss,k in blocks if ss==s and k!=b)
        require(len(others)==2,"independent donor support changed")
        donor=collections.defaultdict(float)
        for ob in others:
            for (gg,t),c in arms[(s,ob,"control")].items():
                if gg==g:donor[t]+=c/2
        den=sum(donor.values())
        if den<=0:status["donor_guild_not_recorded"]+=1;continue
        roster=sorted(t for t in donor if (s,t) not in bad and (s,binomial(t)) not in ambiguous and binomial(t) in ht)
        if len(roster)<2:status["donor_fewer_than_two_scored_taxa"]+=1;continue
        cover=np.array([donor[t] for t in roster],float)
        frac=cover.sum()/den
        if frac<.70-1e-12:status["donor_height_coverage_below_70pct"]+=1;continue
        h=np.array([ht[binomial(t)] for t in roster])
        if len(set(h))<2:status["constant_height_rank"]+=1;continue
        r=midranks(h);p=cover/cover.sum()
        # This roster has already been frozen by other control blocks only.
        y=[];response=[];caps=[]
        for a in ("control","npk"):
            cell=arms[(s,b,a)]
            x=np.array([cell.get((g,t),0.) for t in roster])
            total=sum(c for (gg,t),c in cell.items() if gg==g)
            if x.sum()<=0:break
            q=x/x.sum();qpos=q[q>0]
            H=-np.sum(qpos*np.log(qpos))
            capture_arm=x.sum()/total
            y.append(q)
            caps.append(capture_arm)
            response.append(np.array([q@r,H,q.max(),q[r>.5].sum(),capture_arm,total,x.sum()]))
        if len(y)!=2:status["zero_roster_cover_in_at_least_one_test_arm"]+=1;continue
        z=p*p;dom=z/z.sum()-p;height=p*(r-p@r)
        X=np.column_stack((dom,height))
        require(abs(dom.sum())<1e-10 and abs(height.sum())<1e-10,"zero-sum predictors failed")
        d=y[1]-y[0]
        require(abs(d.sum())<1e-10,"conditional response not zero sum")
        cases.append({"site":s,"d":d,"X":X,"metrics":response[1]-response[0],
          "arm0":response[0],"arm1":response[1],"donor_capture":float(frac),"n_taxa":len(roster)})
        status["qualified"]+=1
    require(sum(status.values())==216,"not all source blocks assigned status")
    return cases,dict(status)

def site_structure(cases,coords):
    sites=sorted({c["site"] for c in cases})
    ix={s:i for i,s in enumerate(sites)}
    cu={v:i for i,v in enumerate(sorted({coords[s] for s in sites}))}
    ci=np.array([cu[coords[s]] for s in sites])
    by=np.array([ix[c["site"]] for c in cases])
    counts=np.bincount(by,minlength=len(sites))
    def agg(x):
        x=np.asarray(x)
        return np.array([x[by==i].mean(axis=0) for i in range(len(sites))])
    return sites,ci,by,counts,agg

def summary(x,draw=None):
    x=np.asarray(x,float)
    z={"mean":float(x.mean()),"median":float(np.median(x)),"positive_sites":int((x>1e-12).sum()),
       "negative_sites":int((x< -1e-12).sum())}
    if draw is not None:z["coordinate_cluster_bootstrap_95_interval"]=np.quantile(draw,[.025,.975]).tolist()
    return z

def model(cases,coords,m,seed):
    sites,ci,by,counts,agg=site_structure(cases,coords)
    # Every eligible site has total training weight one. Each case loss is
    # squared Euclidean error over its independently fixed candidate roster.
    S0=[];S1=[];C=[];Y=[]
    for i,c in enumerate(cases):
        X=c["X"];y=c["d"];w=1/counts[by[i]]
        S0.append(w*(X.T@X));S1.append(w*(X.T@y))
    S0=np.array(S0);S1=np.array(S1)
    losses=np.empty((len(cases),3));coefs=[]
    for cl in sorted(set(ci)):
        tr=ci[by]!=cl;te=~tr
        A=S0[tr].sum(axis=0);B=S1[tr].sum(axis=0)
        require(np.linalg.matrix_rank(A)==2 and A[0,0]>1e-14,"training dominance and height design rank HOLD")
        a=B[0]/A[0,0];coef=np.linalg.solve(A,B)
        coefs.append([float(a),float(coef[0]),float(coef[1])])
        for i in np.flatnonzero(te):
            c=cases[i];y=c["d"];x=c["X"]
            losses[i]=[y@y, np.sum((y-a*x[:,0])**2),np.sum((y-x@coef)**2)]
    sq=agg(losses);score=sq.mean(axis=0)
    w=m.boot_weights(ci,NBOOT,seed)
    bb=m.weighted_boot(sq,w)
    def gain(a,b):
        if score[b]<=1e-12:return {"status":"zero_baseline_SSE"}
        valid=bb[:,b]>1e-12
        z=1-bb[valid,a]/bb[valid,b]
        require(len(z)>=.99*NBOOT,"reference bootstrap support")
        return {"gain":float(1-score[a]/score[b]),"fixed_OOF_coordinate_resample_95_interval":np.quantile(z,[.025,.975]).tolist(),
             "sites_lower_error":int(np.sum(sq[:,a]<sq[:,b]-1e-12))}
    coefs=np.asarray(coefs)
    return {"n_coordinate_folds":len(set(ci)),"n_sites":len(sites),"n_cases":len(cases),
       "site_equal_mean_squared_error":dict(zip(("zero","dominance","dominance_plus_height"),map(float,score))),
       "dominance_vs_zero":gain(1,0),"height_model_vs_zero":gain(2,0),"height_increment_vs_dominance":gain(2,1),
       "train_fold_coefficient_min_median_max":dict(zip(("dominance_only","dominance_joint","height_rank_joint"),np.quantile(coefs,[0,.5,1],axis=0).T.tolist())),
       "height_coefficient_positive_folds":int(np.sum(coefs[:,2]>0)),"same_target_cases_all_models":True}

def analyze(cases,status,coords,m,seed):
    if not cases:return {"status":"NO_ELIGIBLE_CASES","source_block_status":status}
    sites,ci,by,counts,agg=site_structure(cases,coords)
    n=len(set(ci));out={"source_block_status":status,"n_eligible_cases":len(cases),"n_eligible_sites":len(sites),"n_coordinate_groups":n,
        "donor_capture_min_median_max":np.quantile([c["donor_capture"] for c in cases],[0,.5,1]).tolist(),
        "donor_scored_taxa_min_median_max":np.quantile([c["n_taxa"] for c in cases],[0,.5,1]).tolist()}
    if n<5:out["status"]="INSUFFICIENT_DESCRIPTIVE_SUPPORT";return out
    x=agg([c["metrics"] for c in cases]);a=agg([c["arm0"] for c in cases]);b=agg([c["arm1"] for c in cases])
    boot=m.weighted_boot(x,m.boot_weights(ci,NBOOT,seed)) if n>=20 else None
    out.update({"status":"CONDITIONAL_HEIGHT_SORTING_COMPLETE" if n>=20 else "SMALL_SUPPORT_DESCRIPTIVE_ONLY",
      "site_equal_contrasts":{k:summary(x[:,i],None if boot is None else boot[:,i]) for i,k in enumerate(KEYS)},
      "site_equal_arm_means":{"control":dict(zip(KEYS,map(float,a.mean(axis=0)))),"npk":dict(zip(KEYS,map(float,b.mean(axis=0))))},
      "site_mean_height_entropy_correlation":float(np.corrcoef(x[:,0],x[:,1])[0,1]) if np.std(x[:,0])>0 and np.std(x[:,1])>0 else None,
      "prediction":model(cases,coords,m,seed+1) if n>=20 else {"status":"PREDICTIVE_SUPPORT_HOLD"}})
    return out

def run():
    require(np.allclose(midranks([1,1,3]),[.25,.25,1]),"rank fixture failed")
    m,raw,coords,support=parent()
    arms,bad,amb,names=original(raw)
    ht,info=trait_map(names)
    print("GIFT_SOURCE_COVERAGE",json.dumps({k:v for k,v in info.items() if not k.endswith("_pages")}),flush=True)
    result={}
    for i,g in enumerate(GROUPS):
        cases,status=guild_cases(arms,bad,amb,ht,g)
        result[g]=analyze(cases,status,coords,m,SEED+10*i)
    return {"status":"NUTNET72_HEIGHT_SORTING_COMPLETE","original_parent_support":support,"prior_hierarchy_replayed":True,
      "GIFT_source":info,"within_site_label_group_conflicts":len(bad),"within_site_normalized_binomial_ambiguities":len(amb),
      "groups":result,"external_max_height_rank_not_measured_plot_height":True,"conditional_donor_roster_not_complete_community":True,
      "same_site_other_control_donors_not_pretreatment":True,"no_causal_FD_or_competition_inference":True,"raw_source_rows_redistributed":False}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_MODEL_HOLD","failure_class":type(e).__name__,"reason":str(e)[:240] if isinstance(e,ValueError) else "source retrieval or calculation error"}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(j,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(j,ensure_ascii=False))
    if j["status"]!="NUTNET72_HEIGHT_SORTING_COMPLETE":raise SystemExit(1)
