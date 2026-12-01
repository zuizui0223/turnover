#!/usr/bin/env python3
"""Fixed year-4 NutNet hierarchy and independent donor transfer.
Original Figshare v4, aggregate output only; cover is not biomass.
"""
from __future__ import annotations
import collections,csv,hashlib,io,json,math,urllib.request
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nutnet72_cover_hierarchy_20261201_v0_1.json"
PINS={
 "cover":(52508654,374626,"2ab0e3bac17f0766265a4fdf23992fce","33135011701f0f8652bc070e8e2808e08017e8fb989ac520867061837abf2a1a"),
 "meta":(52508528,5568,"4a82219fc2799b285c7fe4e56a229bdb","b69703ad3ebfe0924b40c0449ad1d96ce47eccfd6af68e15f8dba051d7799f20")}
HDR=["","site_code","block","plot","trt","year_trt","year","richness","functional_group","local_provenance","standard_taxon","max_cover"]
NATIVE=("GRASS","GRAMINOID","FORB","LEGUME","WOODY","CACTUS","UNKNOWN")
GROUPS=("GRAMINOID","FORB","LEGUME","WOODY","CACTUS","UNKNOWN")
KEYS=("total_cover","richness","H_label","H_group","H_within","effective_labels","effective_groups","top_share","graminoid_cover","graminoid_share","H_binary")+tuple("cover_"+g for g in GROUPS)
DECOMP=("weighted_within_change","common_share_reweighting","common_conditional_change","support_entry_exit")
SEED=20261201
BOOT=10000
PERM=19999
def need(ok,msg):
    if not ok:raise ValueError(msg)
def get(key):
    i,n,md,sha=PINS[key]
    req=urllib.request.Request(f"https://ndownloader.figshare.com/files/{i}",headers={"User-Agent":"turnover-NutNet-hierarchy/0.1","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=60) as r:b=r.read(n+1)
    need(len(b)==n and hashlib.md5(b).hexdigest()==md and hashlib.sha256(b).hexdigest()==sha,"original source checksum or size changed")
    return b
def parse(raw,header=None):
    rdr=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    if header is not None:need(rdr.fieldnames==header,"pinned CSV header mismatch")
    return list(rdr)
def num(x):
    v=float(str(x).strip());need(math.isfinite(v),"nonfinite numeric source field");return v
def entropy(p):
    p=np.asarray(p,float);z=p[p>0];return float(-np.sum(z*np.log(z)))
def h2(p):
    p=np.asarray(p,float)
    need(np.all((p>=-1e-12)&(p<=1+1e-12)),"invalid binary composition")
    p=np.clip(p,0,1)
    with np.errstate(divide="ignore",invalid="ignore"):
        return -(np.where(p>0,p*np.log(p),0)+np.where(p<1,(1-p)*np.log1p(-p),0))
def plot_endpoint(items,native=False):
    gnames=NATIVE if native else GROUPS
    x=np.array([v[1] for v in items],float)
    label=[v[0] if native or v[0]!="GRASS" else "GRAMINOID" for v in items]
    total=float(x.sum());need(total>0,"zero total cover")
    p=x/total
    q=np.array([p[np.array(label)==g].sum() for g in gnames])
    w=np.array([q[i]*entropy(p[np.array(label)==g]/q[i]) if q[i]>0 else 0. for i,g in enumerate(gnames)])
    cover=np.array([x[np.array(label)==g].sum() for g in gnames])
    Hs=entropy(p);Hg=entropy(q);Hw=float(w.sum())
    need(abs(Hs-Hg-Hw)<1e-10 and abs(cover.sum()-total)<1e-8,"plot entropy or mass-free cover identity failed")
    gram=sum(cover[i] for i,g in enumerate(gnames) if g in ("GRASS","GRAMINOID"))
    if native:return np.array([Hs,Hg,Hw])
    v=np.array([total,len(x),Hs,Hg,Hw,math.exp(Hs),math.exp(Hg),p.max(),gram,gram/total,float(h2(gram/total)),*cover])
    return v,q,w
def source():
    rr=parse(get("cover"),HDR)
    need(len(rr)==5668,"original cover record count changed")
    meta=parse(get("meta"),["","site_code","Continent","Habitat","Latitude","Longitude","First nutrient year","Year used"])
    coords={};continents={}
    for r in meta:
        s=r["site_code"].strip();need(s not in coords and s,"duplicate metadata site")
        coords[s]=(num(r["Latitude"]),num(r["Longitude"]));continents[s]=r["Continent"].strip()
    need(len(coords)==72 and len(set(coords.values()))==70,"original site/coordinate support mismatch")
    groups=collections.defaultdict(list);seen=set();plot_arm={};plot_year={}
    st=collections.Counter();domains=collections.Counter()
    for r in rr:
        yr=num(r["year_trt"])
        need(yr in (4,14),"unexpected original treatment-year domain")
        if yr!=4:continue
        st["year4_rows"]+=1
        c=num(r["max_cover"]);need(c>=0,"negative original cover")
        s,b,p=[r[k].strip() for k in ("site_code","block","plot")]
        need(s in coords and b and p,"source plot key or site unmatched")
        arm=r["trt"].strip().casefold()
        need(arm in ("control","npk"),"unexpected original treatment literal: "+arm)
        key=(s,b,p)
        need(key not in plot_arm or plot_arm[key]==arm,"source plot treatment changes")
        plot_arm[key]=arm
        year=r["year"].strip()
        need(key not in plot_year or plot_year[key]==year,"source plot calendar year changes")
        plot_year[key]=year
        if c==0:st["explicit_zero_rows"]+=1;continue
        tax=r["standard_taxon"].strip()
        need(tax and tax.lower() not in ("na","nan","none"),"positive cover with missing native taxon label")
        k=key+(tax,)
        need(k not in seen,"duplicate positive plot-taxon source key")
        seen.add(k)
        g=r["functional_group"].strip().upper()
        if g in ("","NA","NAN","NONE","NULL"):g="UNKNOWN";st["missing_group_positive_rows"]+=1
        need(g in NATIVE,"unexpected original functional-group literal: "+g)
        domains[g]+=1
        groups[key].append((g,c));st["positive_cover_rows"]+=1
    need(st["positive_cover_rows"]==4934 and len(groups)==444 and set(groups)==set(plot_arm),"fixed 4934-positive-record/444-plot source cohort changed")
    cells=collections.defaultdict(list)
    for k,items in groups.items():
        v,q,w=plot_endpoint(items)
        vn=plot_endpoint(items,native=True)
        cells[k[:2]+(plot_arm[k],)].append((v,q,w,vn))
    blocks=sorted({(s,b) for s,b,p in groups})
    sc=collections.Counter(s for s,b in blocks)
    need(len(blocks)==216 and len(sc)==72 and set(sc.values())=={3},"fixed 216-block, 3-per-site cohort changed")
    armcount=collections.Counter()
    paired=[]
    for s,b in blocks:
        both=[cells.get((s,b,a),[]) for a in ("control","npk")]
        n0,n1=map(len,both)
        need(n0==n1 and n0 in (1,2),"original paired arm count changed")
        armcount[str(n0)]+=1
        means=[]
        for arm in both:
            means.append(tuple(np.mean(np.array([x[i] for x in arm]),axis=0) for i in range(4)))
        (v0,q0,w0,nat0),(v1,q1,w1,nat1)=means
        d=v1-v0
        need(abs(d[2]-d[3]-d[4])<1e-10,"block hierarchy identity failed")
        common=(q0>0)&(q1>0)
        l0=w0[common]/q0[common];l1=w1[common]/q1[common]
        rew=float(np.sum((l0+l1)/2*(q1[common]-q0[common])))
        cond=float(np.sum((q0[common]+q1[common])/2*(l1-l0)))
        edge=float(np.sum((w1-w0)[~common]))
        decomp=np.array([d[4],rew,cond,edge])
        need(abs(d[4]-rew-cond-edge)<1e-10,"block weighted conditional entropy identity failed")
        paired.append({"site":s,"block":b,"control":v0,"npk":v1,"d":d,"native_d":nat1-nat0,"partition":decomp,
                       "entry_exit_group_count":int(np.sum((q0>0)!=(q1>0)))})
    need(armcount=={"1":210,"2":6},"source replicate structure changed")
    support={"source_version":"10.6084/m9.figshare.26412295.v4","original_file_pins":PINS,"total_source_rows":len(rr),
       "year4":dict(st),"positive_rows_by_native_group":dict(domains),"sites":72,"exact_coordinate_groups":70,
       "source_continent_count":len(set(continents.values())),"blocks":216,"plots":444,
       "blocks_by_plots_per_arm":dict(armcount),"block_pairing_verified":True,
       "pre_treatment_baseline_available":False,"plot_biomass_available":False,"plot_light_available":False,
       "source_native_label_not_always_species":True}
    return paired,coords,support
def site_arrays(pairs,coords):
    sites=sorted({r["site"] for r in pairs})
    sid={s:i for i,s in enumerate(sites)}
    ci={v:i for i,v in enumerate(sorted(set(coords.values())))}
    sitecluster=np.array([ci[coords[s]] for s in sites])
    bsite=np.array([sid[r["site"]] for r in pairs])
    def agg(x):
        x=np.asarray(x)
        return np.array([x[bsite==i].mean(axis=0) for i in range(len(sites))])
    return sites,sitecluster,bsite,agg
def boot_weights(cluster,n,seed):
    rng=np.random.default_rng(seed)
    k=len(np.unique(cluster))
    draw=rng.integers(0,k,(n,k))
    count=np.zeros((n,k),int)
    for j in range(k):count[:,j]=np.sum(draw==j,axis=1)
    return count[:,cluster]
def weighted_boot(x,w):
    return (w@x)/w.sum(axis=1)[:,None]
def summaries(x,keys,sw,cw):
    a=weighted_boot(x,sw);b=weighted_boot(x,cw)
    out={}
    for i,k in enumerate(keys):
        out[k]={"mean":float(x[:,i].mean()),"median":float(np.median(x[:,i])),
          "site_bootstrap_95_interval":np.quantile(a[:,i],[.025,.975]).tolist(),
          "coordinate_cluster_bootstrap_95_interval":np.quantile(b[:,i],[.025,.975]).tolist(),
          "positive_sites":int(np.sum(x[:,i]>1e-12)),"negative_sites":int(np.sum(x[:,i]<-1e-12))}
    return out
def holm(p):
    ix=np.argsort(p);a=np.empty(len(p));v=0
    for i,j in enumerate(ix):v=max(v,(len(p)-i)*p[j]);a[j]=min(1,v)
    return a
def paired_inference(pairs,coords):
    sites,cluster,bsite,agg=site_arrays(pairs,coords)
    D=np.array([r["d"] for r in pairs]);X=agg(D)
    sw=boot_weights(np.arange(72),BOOT,SEED)
    cw=boot_weights(cluster,BOOT,SEED+1)
    out=summaries(X,KEYS,sw,cw)
    inds=[KEYS.index(k) for k in ("H_label","H_group","H_within")]
    rng=np.random.default_rng(SEED+2);null=[]
    for start in range(0,PERM,1000):
        m=min(1000,PERM-start)
        sign=rng.choice((-1.,1.),(m,len(pairs)))
        null.append(sign@D[:,inds]/len(pairs))
    null=np.vstack(null);obs=X.mean(axis=0)[inds]
    p=(1+np.sum(np.abs(null)>=np.abs(obs)-1e-12,axis=0))/(PERM+1)
    adj=holm(p)
    for i,k in enumerate(("H_label","H_group","H_within")):
        out[k]["conditional_block_flip_p"]=float(p[i]);out[k]["holm_p_three_primary"]=float(adj[i])
    P=agg([r["partition"] for r in pairs]);N=agg([r["native_d"] for r in pairs])
    need(abs(X[:,2].mean()-X[:,3].mean()-X[:,4].mean())<1e-10,"aggregate entropy partition failed")
    need(abs(P[:,0].mean()-P[:,1:].mean(axis=0).sum())<1e-10,"aggregate within decomposition failed")
    return {"all_site_differences":out,"all_site_arm_means":{a:dict(zip(KEYS,map(float,agg([r[a] for r in pairs]).mean(axis=0)))) for a in ("control","npk")},
        "native_seven_group_sensitivity":summaries(N,("H_label","H_group","H_within"),sw,cw),
        "within_decomposition":summaries(P,DECOMP,sw,cw),
        "blocks_with_group_entry_or_exit":sum(r["entry_exit_group_count"]>0 for r in pairs),
        "bootstrap_draws":BOOT,"block_flips":PERM}
def transfer(pairs,coords):
    sites,cluster,bsite,agg=site_arrays(pairs,coords)
    ix=KEYS.index("graminoid_share");ih=KEYS.index("H_binary")
    q=np.array([np.mean([r["control"][ix] for r in pairs if r["site"]==z["site"] and r["block"]!=z["block"]]) for z in pairs])
    need(np.isfinite(q).all(),"independent donor unavailable")
    y=np.array([r["d"][ix] for r in pairs]);h=np.array([r["d"][ih] for r in pairs])
    grid=np.arange(-400,401)/100.
    scale=np.exp(grid[:,None]);qs=q[None,:]*scale/(1-q[None,:]+q[None,:]*scale)
    delta=qs-q[None,:]
    pred_y=np.zeros((len(q),3));pred_h=np.zeros_like(pred_y);theta=[];seen=np.zeros(len(q),int)
    for c in sorted(set(cluster)):
        tr=cluster[bsite]!=c;te=~tr
        need(not np.any(np.isin(bsite[tr],bsite[te])),"heldout source site leakage")
        losses=((delta[:,tr]-y[tr])**2).mean(axis=1)
        candidates=np.flatnonzero(np.isclose(losses,losses.min(),atol=1e-14,rtol=0))
        t=min(candidates,key=lambda i:(abs(grid[i]),grid[i]))
        theta.append(float(grid[t]));seen[te]+=1
        pred_y[te,1]=y[tr].mean();pred_y[te,2]=delta[t,te]
        pred_h[te,1]=h[tr].mean();pred_h[te,2]=h2(qs[t,te])-h2(q[te])
    need(np.all(seen==1),"out-of-fold coverage failure")
    cw=boot_weights(cluster,BOOT,SEED+3)
    def score(y,p):
        sq=agg((y[:,None]-p)**2)
        sse=sq.mean(axis=0);b=weighted_boot(sq,cw)
        need(sse[0]>1e-12 and sse[1]>1e-12,"invalid prediction reference")
        def gain(i,j):
            a=b[:,j]>1e-12;z=1-b[a,i]/b[a,j]
            need(len(z)>=.99*BOOT,"undefined resampled SSE")
            return {"gain":float(1-sse[i]/sse[j]),"fixed_OOF_coordinate_resample_95_interval":np.quantile(z,[.025,.975]).tolist(),
                    "sites_lower_mean_block_error":int(np.sum(sq[:,i]<sq[:,j]-1e-12))}
        nonzero=np.abs(y)>1e-12
        return {"site_equal_mean_squared_error":dict(zip(("zero","constant","reweight"),map(float,sse))),
                "reweight_vs_zero":gain(2,0),"reweight_vs_constant":gain(2,1),"constant_vs_zero":gain(1,0),
                "sign_accuracy_nonzero_blocks":{k:float(np.mean(np.sign(p[nonzero,i])==np.sign(y[nonzero]))) for i,k in enumerate(("zero","constant","reweight"))},
                "nonzero_test_blocks":int(nonzero.sum())}
    return {"n_sites":72,"n_heldout_coordinate_folds":70,"n_test_blocks":216,
       "independent_other_control_blocks_per_donor":2,"donor_is_post_treatment_contemporaneous_control_not_pretreatment":True,
       "theta_training_fold_min_median_max":np.quantile(theta,[0,.5,1]).tolist(),
       "theta_boundary_folds":int(sum(abs(t)>=4 for t in theta)),
       "donor_graminoid_share_min_median_max":np.quantile(q,[0,.5,1]).tolist(),
       "share_prediction":score(y,pred_y),"binary_entropy_prediction":score(h,pred_h),
       "no_light_or_productivity_proxy_used":True,"no_heldout_own_control_predictor":True}
def selftest():
    v,q,w=plot_endpoint([("GRASS",1.),("GRAMINOID",1.),("FORB",1.),("FORB",1.)])
    need(abs(v[2]-math.log(4))<1e-12 and abs(v[3]-math.log(2))<1e-12 and abs(v[4]-math.log(2))<1e-12,"synthetic entropy fixture failed")
    need(abs(float(h2(.5))-math.log(2))<1e-12,"binary entropy fixture failed")
    print("SYNTHETIC_HIERARCHY_PASS")
def run():
    selftest()
    pairs,coords,support=source()
    return {"status":"NUTNET72_COVER_HIERARCHY_COMPLETE","source_support":support,
            "hierarchy":paired_inference(pairs,coords),"independent_donor_transfer":transfer(pairs,coords),
            "one_network_reanalysis_not_72_independent_publications":True,
            "cover_not_biomass":True,"post_treatment_control_not_baseline":True,
            "previous_research_results_unchanged":True,"raw_observation_rows_exported":False}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_ANALYSIS_HOLD","failure_class":type(e).__name__,"reason":str(e)[:200] if isinstance(e,ValueError) else "source or numerical gate"}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(j,ensure_ascii=False))
    if j["status"]!="NUTNET72_COVER_HIERARCHY_COMPLETE":raise SystemExit(1)
