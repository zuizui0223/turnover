#!/usr/bin/env python3
"""Fixed species reference height Rao diversity as a biomass-weighted response."""
import collections, itertools, json, hashlib, math
from pathlib import Path
import numpy as np
import divresource_fixed_roster_biomass_hierarchy as parent
import divresource_shade_cancellation as previous

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/divresource_fixed_height_fd_20261202_v0_1.json"
RANGES={"Arr_ela":(60,120),"Cen_jac":(15,80),"Ant_odo":(20,50),"Pla_lan":(10,50),
        "Dac_glo":(50,150),"Kna_arv":(30,80),"Lol_per":(10,60),"Pru_vul":(5,30)}
KEYS=("B","H_species","H_group","CWM_height","Q_height","Q_within_guild","Q_between_guild","Q_equal_roster")
check=parent.check

def height(mode):
    z={k:math.log(v[1] if mode=="upper" else sum(v)/2) for k,v in RANGES.items()}
    lo,hi=min(z.values()),max(z.values())
    return {k:(v-lo)/(hi-lo) for k,v in z.items()}

def measure(y,g,x):
    y=np.asarray(y,float);g=np.asarray(g,int);x=np.asarray(x,float)
    base=parent.endpoint(y,g);p=y/y.sum();D=np.abs(x[:,None]-x[None,:])
    W=p[:,None]*p[None,:]*D
    same=g[:,None]==g[None,:]
    Q=float(W.sum());q1=float(W[same].sum());q2=float(W[~same].sum())
    check(abs(Q-q1-q2)<1e-12,"Rao partition")
    if len(y)==2:check(abs(Q-2*p[0]*p[1]*D[0,1])<1e-12,"pair geometry identity")
    return np.array([base[0],base[5],base[6],p@x,Q,q1,q2,D.mean()])

def source():
    primary,pairs,audit=parent.source()
    replay=previous.replay(primary,pairs)
    a=parent.load("scripts/analysis/divresource_2013_source_adapter.py","fd_adapter")
    src=parent.load("scripts/source/divresource_2013_original_schema.py","fd_schema")
    raw=src.get("s008")
    check(hashlib.sha256(raw).hexdigest()==a.S5_SHA,"pinned source bytes")
    records=a.source_records(src,raw,a.H5,96)
    check(set(RANGES)==set(a.SP),"published height codebook incomplete")
    rows=[]
    for r in records:
        n=int(r["SR"])
        if n not in (2,4):continue
        ss=tuple(sorted(k for k in a.SP if r[k]!="NA"))
        g=tuple(a.CLASSES[k][0] for k in ss)
        y=np.array([float(a.decimal(r[k])) for k in ss])
        check(len(ss)==n,"sown roster size")
        rows.append({"pool":r["Pool"],"shade":int(r["S"]),"F":int(r["F"]),"sp":ss,"g":g,"y":y})
    check(len(rows)==64,"original mixture cohort changed")
    return rows,audit,replay

def contrasts(rows,h):
    cells=collections.defaultdict(list)
    for r in rows:
        k=(r["pool"],r["sp"],r["shade"],r["F"])
        v=measure(r["y"],r["g"],[h[t] for t in r["sp"]])
        cells[k].append(v)
    out=[]
    for p,ss,s,f in sorted(cells):
        if f!=0:continue
        aa,bb=cells[(p,ss,s,0)],cells[(p,ss,s,1)]
        n=len(ss);check(len(aa)==len(bb)==(2 if n==4 else 1),"source arm count")
        a,b=np.mean(aa,axis=0),np.mean(bb,axis=0);d=b-a
        check(abs(d[4]-d[5]-d[6])<1e-12 and abs(d[7])<1e-12,"FD contrast partition or fixed roster")
        # Group type from original design, not observed values
        g=next(r["g"] for r in rows if r["sp"]==ss)
        out.append({"pool":p,"shade":s,"n":n,"type":"cross" if len(set(g))==2 else "same","a":a,"b":b,"d":d})
    check(len(out)==28 and len(cells)==56,"original matched contrast count")
    return out
def summary(r):
    d=np.array([x["d"] for x in r])
    def z(v):return dict(zip(KEYS,map(float,v)))
    return {"n":len(r),"control":z(np.mean([x["a"] for x in r],axis=0)),
            "fertilized":z(np.mean([x["b"] for x in r],axis=0)),"delta":z(d.mean(axis=0)),
            "n_Q_negative":int(np.sum(d[:,4]<-1e-12)),
            "n_H_Q_same_nonzero_sign":int(np.sum((d[:,1]*d[:,4])>1e-12)),
            "n_B_up_Q_down":int(np.sum((d[:,0]>0)&(d[:,4]<-1e-12)))}
def four(c):
    r=[x for x in c if x["n"]==4]
    by={str(s):{"pooled":summary([x for x in r if x["shade"]==s]),
                **{p:summary([x for x in r if x["shade"]==s and x["pool"]==p]) for p in ("A","B")}} for s in (0,1)}
    diffs={p:by["1"][p]["delta"]["Q_height"]-by["0"][p]["delta"]["Q_height"] for p in ("A","B","pooled")}
    passes=all(by["1"][p]["delta"]["Q_height"]<0 and diffs[p]<0 for p in ("A","B"))
    return {"by_shade":by,"shade_minus_unshaded_delta_Q":diffs,"both_pool_direction_pass":passes}

def geometry(rows,h,observed):
    maps=[]
    fourrows=[r for r in rows if len(r["sp"])==4]
    # fixed original two species per guild and pool; only within-guild swaps
    subsets=[]
    for p in ("A","B"):
        r=next(r for r in fourrows if r["pool"]==p)
        for g in (0,1):
            ss=tuple(t for t,k in zip(r["sp"],r["g"]) if k==g)
            check(len(ss)==2,"permutation group support")
            subsets.append(ss)
    for switches in itertools.product((0,1),repeat=4):
        z=h.copy()
        for ss,b in zip(subsets,switches):
            if b:z[ss[0]],z[ss[1]]=z[ss[1]],z[ss[0]]
        f=four(contrasts(rows,z))
        maps.append((f["shade_minus_unshaded_delta_Q"]["pooled"],f["both_pool_direction_pass"]))
    vals=np.array([v for v,k in maps])
    x=observed["shade_minus_unshaded_delta_Q"]["pooled"]
    return {"n_assignments":len(vals),"pooled_interaction_min_median_max":np.quantile(vals,[0,.5,1]).tolist(),
            "n_at_or_below_observed":int(np.sum(vals<=x+1e-12)),
            "n_both_pool_direction_pass":sum(bool(k) for _,k in maps),
            "observed_included":True,"descriptive_not_p_value":True}

def run():
    z=measure([1,1],[0,1],[0,1]);check(abs(z[4]-.5)<1e-12 and z[5]==0 and abs(z[6]-.5)<1e-12,"known truth pair")
    z=measure([1,1],[0,0],[0,1]);check(abs(z[5]-.5)<1e-12 and z[6]==0,"known truth same guild")
    rows,audit,replay=source()
    out={}
    for mode in ("upper","midpoint"):
        h=height(mode);c=contrasts(rows,h)
        f=four(c)
        q=[x for x in c if x["n"]==2]
        check(len(q)==24,"pair cohort changed")
        out[mode]={"primary_4_species":f,
          "secondary_2_species":{str(s):{g:summary([x for x in q if x["shade"]==s and (g=="all" or x["type"]==g)]) for g in ("cross","same","all")} for s in (0,1)},
          "within_guild_permutation_reference":geometry(rows,h,f)}
    return {"status":"DIVRESOURCE_FIXED_HEIGHT_FD_COMPLETE","source_audit":audit,"parent_replay":replay,
            "source_reference":"Siebenkas et al. 2017 Table 1, Jager 2011 height ranges, fixed species proxy","results":out,
            "realized_FD_not_assigned":True,"no_causal_FD_inference":True,"no_raw_source_rows_exported":True}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","failure_class":type(e).__name__,"reason":str(e)[:200]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    print(json.dumps(j))
    if j["status"]!="DIVRESOURCE_FIXED_HEIGHT_FD_COMPLETE":raise SystemExit(1)
