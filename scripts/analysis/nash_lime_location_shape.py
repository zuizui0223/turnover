#!/usr/bin/env python3
"""Exact squared W2 location/shape diagnostic on frozen six-arm panels."""
import json,math
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
import nash_np_lime_convergence as conv
import nash_np_lime_moderation as prior
import nash_field_np_fd as base
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nash_lime_location_shape_20261209_v0_1.json"
NEED=base.NEED
KEYS=("W2_squared","location_squared","shape_squared","location_N","location_P",
      "location_minus_shape","centered_energy","raw_energy")
ARMS=("control","N","P")
COMPS=(("N","control"),("P","control"),("N","P"))
def sqdist(x,y):
    return np.sum((x[:,None,:]-y[None,:,:])**2,axis=2)
def energy(p,q,x,y):
    e=2*float(p@np.sqrt(sqdist(x,y))@q)-float(p@np.sqrt(sqdist(x,x))@p)-float(q@np.sqrt(sqdist(y,y))@q)
    NEED(e>=-1e-9,"negative energy")
    return math.sqrt(max(0.,e))
def transport(p,q,x,y):
    p=np.asarray(p,float);q=np.asarray(q,float)
    NEED(abs(p.sum()-1)<1e-10 and abs(q.sum()-1)<1e-10 and np.all(p>0) and np.all(q>0),"transport weights")
    n,m=len(p),len(q);nvar=n*m
    idx=np.arange(nvar)
    a=coo_matrix((np.ones(2*nvar),(np.r_[np.repeat(np.arange(n),m),n+np.tile(np.arange(m),n)],np.r_[idx,idx])),shape=(n+m,nvar)).tocsr()
    b=np.r_[p,q];C=sqdist(x,y)
    sol=linprog(C.ravel(),A_eq=a,b_eq=b,bounds=(0,None),method="highs",
      options={"primal_feasibility_tolerance":1e-9,"dual_feasibility_tolerance":1e-9})
    NEED(sol.success,"transport LP failed")
    plan=sol.x.reshape(n,m)
    primal=float(np.sum(plan*C));dual=float(b@sol.eqlin.marginals)
    err=max(float(np.max(np.abs(plan.sum(axis=1)-p))),float(np.max(np.abs(plan.sum(axis=0)-q))))
    NEED(err<1e-8 and plan.min()>=-1e-10 and abs(primal-dual)<1e-8,"transport primal dual audit")
    u=p@x;v=q@y;loc=(u-v)**2;xc=x-u;yc=y-v
    shape=float(np.sum(plan*sqdist(xc,yc)))
    NEED(abs(primal-loc.sum()-shape)<1e-8 and shape>=-1e-10,"W2 exact location-shape identity")
    return np.r_[primal,loc.sum(),shape,loc,loc.sum()-shape,energy(p,q,xc,yc),energy(p,q,x,y)],err,abs(primal-dual),abs(primal-loc.sum()-shape)
def fixtures():
    a=np.array([[0.,0.]])
    z,*_=transport([1.],[1.],a,np.array([[1.,1.]])/math.sqrt(2))
    NEED(np.allclose(z[:3],[1.,1.,0.]),"point mass")
    x=np.array([[0.,0.],[.5,0.]])
    p=[.25,.75]
    z,*_=transport(p,p,x,x)
    NEED(np.allclose(z,0,atol=1e-8),"identical distribution")
    z,*_=transport(p,p,x,x+np.array([.2,.3]))
    NEED(np.allclose(z[:3],[.13,.13,0.],atol=1e-8) and z[6]<1e-8,"pure translation")
    x=np.array([[-.5,0.],[.5,0.]])
    y=np.array([[0.,-.5],[0.,.5]])
    z,*_=transport([.5,.5],[.5,.5],x,y)
    NEED(np.allclose(z[:3],[.5,0.,.5],atol=1e-8) and z[6]>0,"shape-only")
def metric(x,y,roster,H):
    p,q=conv.weights(x,roster),conv.weights(y,roster)
    z=np.array([H[t] for t in roster],float)/math.sqrt(2)
    ip=p>0;iq=q>0
    v,*errs=transport(p[ip],q[iq],z[ip],z[iq])
    NEED(len(v)==len(KEYS) and np.isfinite(v).all(),"metric schema")
    return v,errs
def rows_with_shape(cells,H,parents,mode):
    captured=[];errors=[];old=conv.pair_metric
    def capture(x,y,roster,h):
        oldv,s=old(x,y,roster,h)
        v,e=metric(x,y,roster,h)
        NEED(abs(v[-1]-oldv[0])<1e-8,"raw energy replay")
        captured.append(v);errors.append(e)
        return oldv,s
    conv.pair_metric=capture
    try:rows,st=conv.rows_with_metrics(cells,H,parents,mode)
    finally:conv.pair_metric=old
    NEED(len(captured)==3*len(rows),"case capture count")
    for i,r in enumerate(rows):
        for a,v in zip(ARMS,captured[3*i:3*i+3]):
            NEED(abs(v[-1]-r[a][0])<1e-8,"captured row order")
            r["shape_"+a]=v
        for a,b in COMPS:r["shape_"+a+"_minus_"+b]=r["shape_"+a]-r["shape_"+b]
    return rows,st,np.max(errors,axis=0).tolist() if errors else [0,0,0]
def old_replay(rows,ref):
    p=conv.panel(rows)
    NEED(p["n_cases"]==ref["n_cases"],"old convergence count")
    if not rows:return 0.
    er=max(abs(p[g][a]["means"][k]-ref[g][a]["means"][k])
        for g in ("arms","contrasts") for a in p[g] for k in conv.METRICS)
    NEED(er<1e-10,"old convergence means")
    return float(er)
def panel(r):
    if not r:return {"n_cases":0,"status":"NO_SUPPORT"}
    z={"n_cases":len(r),"arms":{},"contrasts":{}}
    for a in ARMS:z["arms"][a]=base.summarize(r,"shape_"+a,KEYS)
    for a,b in COMPS:
        key=a+"_minus_"+b;field="shape_"+key
        v=np.array([x[field] for x in r]);s=base.summarize(r,field,KEYS)
        m=s["means"]
        NEED(abs(m["W2_squared"]-m["location_squared"]-m["shape_squared"])<1e-8,"aggregate partition")
        s["n_cases_positive"]=dict(zip(KEYS,map(int,(v>1e-12).sum(axis=0))))
        s["n_cases_negative"]=dict(zip(KEYS,map(int,(v< -1e-12).sum(axis=0))))
        s["signed_location_share"]=m["location_squared"]/m["W2_squared"] if abs(m["W2_squared"])>1e-12 else None
        z["contrasts"][key]=s
    z["adequate_descriptive_support"]=len(r)>=30 and z["arms"]["control"]["n_upper"]>=6
    return z
def run():
    fixtures()
    ff,tr=base.load();cells,H,parents,audit=base.source(ff,tr)
    replay0=prior.replay(cells,H,parents)
    lime_ref=json.loads(prior.OUT.read_text());ref=json.loads(conv.OUT.read_text())
    NEED(ref["status"]=="NASH_LIME_CONVERGENCE_COMPLETE","prior convergence source")
    replay1={};replay2={};errors={};out={}
    for mode in ("donor","taxonomy_control_conditioned"):
        r,st,e=rows_with_shape(cells,H,parents,mode)
        NEED(st==lime_ref["results"][mode]["selection"]==ref["results"][mode]["selection"],"prior selection")
        errors[mode]=dict(zip(("max_marginal_error","max_primal_dual_gap","max_partition_error"),e))
        out[mode]={"selection":st}
        for name,rr in conv.subsets(r).items():
            k=mode+"_"+name
            replay1[k]=conv.replay_panel(rr,lime_ref["results"][mode][name])
            replay2[k]=old_replay(rr,ref["results"][mode][name])
            out[mode][name]=panel(rr)
    a=out["donor"]
    primary=a["all"]["contrasts"]["N_minus_control"]
    names=("all","high_actual_capture","no_herbicide")
    adequate=all(a[k].get("adequate_descriptive_support",False) for k in names)
    criterion=bool(adequate and primary["n_upper"]==8 and primary["positive_upper"]["location_minus_shape"]>=6
       and all(all(a[k]["contrasts"]["N_minus_control"]["means"][z]>0 for z in ("W2_squared","location_squared","location_minus_shape")) for k in names))
    return {"status":"NASH_LIME_LOCATION_SHAPE_COMPLETE","source_audit":audit,"parent_NP_replay_errors":replay0,
      "lime_replay_errors":replay1,"convergence_replay_errors":replay2,"transport_audit":errors,
      "adequate_support":adequate,"location_dominance_criterion":criterion,"results":out,
      "one_field_descriptive":True,"no_raw_rows_exported":True}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:300]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    print(json.dumps(j))
    if j["status"]!="NASH_LIME_LOCATION_SHAPE_COMPLETE":raise SystemExit(1)
