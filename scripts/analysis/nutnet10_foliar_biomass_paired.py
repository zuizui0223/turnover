#!/usr/bin/env python3
"""Fixed-roster leaf N/P/K Rao and total biomass, paired NutNet10 plots."""
import collections as C,csv,hashlib,io,json,math,urllib.request
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nutnet10_foliar_biomass_paired_20261209_v0_1.json"
PINS={"trait":(48155680,67454,"d3e6160384edcc533bfa142ab1de05c2","dced682b868c7a394df1a4a1d91225a919f587fdaff2b517fc5a3dc7452754b8"),
"community":(48155683,499400,"f8fd777d4b39064a4eabce91ac358bb5","3caa1c8be702dc987803a07bf737bfcb881e8fc4dc59867470d8ba5eecaf54e6"),
"prior_meta":(52508528,5568,"4a82219fc2799b285c7fe4e56a229bdb","b69703ad3ebfe0924b40c0449ad1d96ce47eccfd6af68e15f8dba051d7799f20")}
AX=("Leaf N","Leaf P","Leaf K")
ARMS=("Control","NPK")
def need(ok,msg):
    if not ok:raise ValueError(msg)
def fetch(k):
    i,n,md,sh=PINS[k]
    req=urllib.request.Request("https://ndownloader.figshare.com/files/"+str(i),headers={"User-Agent":"turnover-nutnet10/0.1","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=45) as r:b=r.read(n+1)
    need(len(b)==n and hashlib.md5(b).hexdigest()==md and hashlib.sha256(b).hexdigest()==sh,"pinned bytes mismatch: "+k)
    return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"),newline="")))
def val(x):
    try:q=float(x)
    except (ValueError,TypeError):return None
    return q if math.isfinite(q) else None
def exact(x):return (x or "").strip()
def source():
    tr=fetch("trait");rr=fetch("community")
    need(len(tr)==892 and len(rr)==7028,"source rows")
    ts={};sites=set()
    for r in tr:
        k=tuple(exact(r[x]) for x in ("site_code","treatment","standard_taxon","TraitName1"))
        need(all(k) and k not in ts,"trait key uniqueness")
        ts[k]=val(r["avg.value"]);sites.add(k[0])
    need(len(sites)==10 and {k[1] for k in ts}=={"Ambient","Nutrient addition"},"trait domains")
    tt={}
    for s,_,sp,_ in ts:
        x=[ts.get((s,"Ambient",sp,a)) for a in AX]
        if all(v is not None and v>0 for v in x):tt[s,sp]=np.log(np.array(x))
    cells=C.defaultdict(dict);meta={};keyplot={}
    for r in rr:
        s,b,p,a,yt,y,sp=[exact(r[k]) for k in ("site_code","block","plot","trt","year_trt","year","standard_taxon")]
        need(all([s,b,p,a,yt,y,sp]) and a in ARMS and s in sites and b in ("1","2","3"),"key/domain")
        k=(s,b,a,int(yt),int(y));phys=(s,b,p)
        if phys in keyplot:need(keyplot[phys]==a,"physical plot assignment changed")
        keyplot[phys]=a
        m=(p,exact(r["live_mass"]),exact(r["richness"]))
        if k in meta:need(meta[k]==m,"multiple plots or metadata conflict in same arm cell")
        meta[k]=m
        need(sp not in cells[k],"duplicate species key")
        cells[k][sp]=val(r["max_cover"])
    need(len(cells)==773,"source plot-year support")
    invalid={k for k,v in cells.items() if any(x is None or x<0 for x in v.values())}
    pos={k:{sp:x for sp,x in v.items() if x>0} for k,v in cells.items() if k not in invalid}
    zero={k for k,v in pos.items() if not v}
    for k in zero:del pos[k]
    mcheck=C.Counter()
    for k in pos:
        q=val(meta[k][2])
        if q is None:mcheck["richness_missing"]+=1
        elif q==len(pos[k]):mcheck["richness_equals_positive_labels"]+=1
        else:mcheck["richness_differs"]+=1
    prior=fetch("prior_meta")
    old={exact(x["site_code"]).casefold() for x in prior}
    need(len(old)==72,"prior site support")
    info={"n_source_plot_years":len(cells),"n_source_rows":len(rr),"n_source_trait_rows":len(tr),
        "n_physical_plot_keys":len(keyplot),"n_invalid_cover_plots":len(invalid),"n_zero_cover_plots":len(zero),
        "richness_audit":dict(mcheck),"sites":sorted(sites),"n_exact_prior72_site_overlap":len({s.casefold() for s in sites}&old),
        "ambient_complete_NPK_trait_taxa_by_site":dict(C.Counter(s for s,sp in tt))}
    return pos,meta,tt,info
def end(p,D):
    G=1-float(p@p);Q=np.einsum("i,aij,j->a",p,D,p)
    need(np.min(Q)>=-1e-12 and np.max(Q)<=G+1e-12 and abs(p.sum()-1)<1e-12,"Rao support")
    return Q,G
def decomp(q0,g0,q1,g1):
    if min(g0,g1)<=1e-12:return None
    d0=q0/g0;d1=q1/g1
    e=(d0+d1)/2*(g1-g0);c=(g0+g1)/2*(d1-d0)
    need(np.max(np.abs(q1-q0-e-c))<1e-12,"decomposition identity")
    return np.concatenate([q1-q0,d1-d0,e,c])
def paired(pos,meta,tt):
    keys=sorted({(s,b,yt,y) for s,b,a,yt,y in meta})
    count=C.Counter();out=[]
    for s,b,yt,y in keys:
        k0=(s,b,"Control",yt,y);k1=(s,b,"NPK",yt,y)
        if k0 not in pos or k1 not in pos:count["paired_positive_cover_missing"]+=1;continue
        donors=[(s,bb,"Control",yt,y) for bb in ("1","2","3") if bb!=b]
        if not all(k in pos for k in donors):count["two_positive_control_donors_missing"]+=1;continue
        d=C.Counter()
        for k in donors:
            for sp,v in pos[k].items():d[sp]+=v/2
        roster=sorted(sp for sp in d if (s,sp) in tt)
        if len(roster)<3:count["fewer_than_three_common_ambient_taxa"]+=1;continue
        capture=sum(d[sp] for sp in roster)/sum(d.values())
        if capture<.70-1e-12:count["donor_cover_below_70"]+=1;continue
        h=np.array([tt[s,sp] for sp in roster]).T
        width=np.ptp(h,axis=1)
        if np.any(width<=1e-12):count["constant_reference_axis"]+=1;continue
        h=(h-h.min(axis=1,keepdims=True))/width[:,None]
        D=np.abs(h[:,:,None]-h[:,None,:])
        x=[np.array([pos[k].get(sp,0.) for sp in roster]) for k in (k0,k1)]
        if min(v.sum() for v in x)<=0:count["zero_test_scored_cover"]+=1;continue
        capt=[float(v.sum()/sum(pos[k].values())) for v,k in zip(x,(k0,k1))]
        q0,g0=end(x[0]/x[0].sum(),D);q1,g1=end(x[1]/x[1].sum(),D)
        f=decomp(q0,g0,q1,g1)
        B=[val(meta[k][1]) for k in (k0,k1)]
        logb=math.log(B[1]/B[0]) if all(v is not None and v>0 for v in B) else None
        out.append({"site":s,"year":y,"n":len(roster),"capture":[capture,*capt],"q0":q0,"q1":q1,"g0":g0,"g1":g1,"d":f,"B_log":logb})
        count["qualified"]+=1
    need(sum(count.values())==len(keys),"paired selection accounting")
    return out,dict(count)
def agg(r,get):
    d=C.defaultdict(list)
    for x in r:d[(x["site"],x["year"])].append(get(x))
    sites=C.defaultdict(list)
    for (s,y),v in d.items():sites[s].append(np.mean(v,axis=0))
    return {s:np.mean(v,axis=0) for s,v in sorted(sites.items())}
def summary(r,get,labels):
    if not r:return {"status":"NO_SUPPORT","n_pairs":0}
    x=agg(r,get);a=np.array(list(x.values()));n=len(x)
    return {"n_pairs":len(r),"n_site_years":len({(z["site"],z["year"]) for z in r}),"n_sites":n,
        "endpoints":{k:{"mean":float(a[:,i].mean()),"median":float(np.median(a[:,i])),"positive_sites":int((a[:,i]>1e-12).sum()),"negative_sites":int((a[:,i]<-1e-12).sum())} for i,k in enumerate(labels)},
        "site_means":{s:dict(zip(labels,map(float,v))) for s,v in x.items()},"descriptive_only":True}
def qlabels():return tuple(AX)+("joint","N_minus_P","N_minus_K","P_minus_K")
def extend(v):
    a,b,c=v
    return np.array([a,b,c,(a+b+c)/3,a-b,a-c,b-c])
def dq(x):return extend(x["q1"]-x["q0"])
def all_q(x):return np.concatenate([dq(x),[x["g1"]-x["g0"]],extend(x["q0"])[:4],extend(x["q1"])[:4]])
def panel(r):
    if not r:return {"status":"NO_SUPPORT","n_pairs":0}
    out={"n_pairs":len(r),"capture_min_median_max":np.quantile([x["capture"] for x in r],[0,.5,1],axis=0).T.tolist(),
         "roster_min_median_max":np.quantile([x["n"] for x in r],[0,.5,1]).tolist(),
         "all_Q":summary(r,all_q,qlabels()+("delta_G",)+tuple("Q0_"+k for k in qlabels()[:4])+tuple("Q1_"+k for k in qlabels()[:4]))}
    c=[x for x in r if x["d"] is not None];b=[x for x in r if x["B_log"] is not None]
    lab=tuple(k+"_"+a for k in ("delta_Q","delta_D","encounter","distance") for a in qlabels()[:4])
    out["conditional"]=summary(c,lambda x:np.concatenate([extend(v)[:4] for v in x["d"].reshape(4,3)]),lab)
    out["joint_biomass"]=summary(b,lambda x:np.concatenate([dq(x),[x["B_log"]]]),qlabels()+("log_B_ratio",))
    out["joint_B_up_Q_down_pair_counts"]={a:int(sum(x["B_log"]>0 and dq(x)[i]<0 for x in b)) for i,a in enumerate(qlabels()[:4])}
    out["B_up_pairs"]=int(sum(x["B_log"]>0 for x in b))
    return out
def run():
    # Exact algebra known truth.
    p=np.array([.5,.5]);q=np.array([.75,.25]);D=np.array([[[0.,1.],[1.,0.]]]*3)
    a,g=end(p,D);b,h=end(q,D)
    need(np.allclose(decomp(a,g,b,h)[9:],0),"fixture")
    pos,meta,tt,info=source();r,status=paired(pos,meta,tt)
    fixed=[x for x in r if min(x["capture"][1:])>=.70-1e-12]
    return {"status":"NUTNET10_PAIRED_FOLIAR_COMPLETE","source":info,"selection_status":status,"primary":panel(r),
        "posttreatment_capture_sensitivity":panel(fixed),"not_species_biomass_FD":True,"not_independent_N_vs_P":True,"raw_records_exported":False}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:300]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2,ensure_ascii=False)+"\n");print(json.dumps(j,ensure_ascii=False))
    if j["status"]!="NUTNET10_PAIRED_FOLIAR_COMPLETE":raise SystemExit(1)
