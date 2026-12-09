#!/usr/bin/env python3
"""Same-six-arm local convergence diagnostic; fixed source and roster."""
import json,math
from pathlib import Path
import numpy as np
import nash_np_lime_moderation as prior
import nash_field_np_fd as base
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nash_np_lime_convergence_20261209_v0_1.json"
NEED=base.NEED
METRICS=("energy_joint","W1_N","W1_P","TV_species","abs_Q_N_gap","abs_Q_P_gap","abs_Q_joint_gap","abs_G_gap","abs_CWM_N_gap","abs_CWM_P_gap","abs_log_B_gap")
SIGNED=("Q_N","Q_P","Q_joint","G","CWM_N","CWM_P","log_B")
PANEL=("all","high_actual_capture","no_herbicide","post1994")
def w1(p,q,z):
    order=np.argsort(z,kind="stable");x=z[order]
    c=np.cumsum((p-q)[order])[:-1];dx=np.diff(x)
    a=float(np.sum(np.abs(c)*dx));b=float(np.sum(c*c*dx))
    D=np.abs(z[:,None]-z[None,:]);r=p-q
    NEED(abs(-float(r@D@r)-2*b)<1e-10,"marginal energy CDF identity")
    NEED(-1e-12<=a<=1+1e-12,"W1 range")
    return a
def weights(x,roster):
    B,w=x;v=np.array([w.get(t,0.) for t in roster],float)
    NEED(v.sum()>0 and B>0 and v.sum()<=B+1e-8,"positive scored weights")
    return v/v.sum()
def pair_metric(x,y,roster,H):
    p,q=weights(x,roster),weights(y,roster)
    z=np.array([H[t] for t in roster],float)
    D=np.sqrt(np.sum((z[:,None,:]-z[None,:,:])**2,axis=2))/math.sqrt(2)
    E=2*float(p@D@q)-float(p@D@p)-float(q@D@q)
    NEED(E>=-1e-10,"negative energy discrepancy")
    a,b=base.endpoint(x,roster,H),base.endpoint(y,roster,H)
    dq=b[0]-a[0];dc=b[3]-a[3];dg=b[1]-a[1]
    s=np.r_[dq,dq.mean(),dg,dc,math.log(y[0]/x[0])]
    v=np.r_[math.sqrt(max(E,0.)),w1(p,q,z[:,0]),w1(p,q,z[:,1]),.5*np.abs(p-q).sum(),np.abs(s)]
    NEED(len(v)==len(METRICS) and len(s)==len(SIGNED) and np.isfinite(v).all(),"metric schema")
    return v,s
def fixtures():
    H={"a":np.array([0.,0.]),"b":np.array([1.,1.])}
    a=(1.,{"a":1.});b=(1.,{"b":1.})
    z,s=pair_metric(a,b,["a","b"],H)
    NEED(np.allclose(z[:4],[math.sqrt(2),1.,1.,1.]) and np.allclose(z[4:8],0),"disjoint point mass fixture")
    z,s=pair_metric(a,a,["a","b"],H)
    NEED(np.allclose(z,0) and np.allclose(s,0),"identity fixture")
    # Same marginals and Rao Q, distinct joint distributions.
    h={"a":np.array([0.,0.]),"b":np.array([1.,1.]),"c":np.array([0.,1.]),"d":np.array([1.,0.])}
    x=(2.,{"a":1.,"b":1.});y=(2.,{"c":1.,"d":1.})
    z,s=pair_metric(x,y,list(h),h)
    NEED(z[0]>0 and np.allclose(z[1:3],0) and np.allclose(z[4:],0),"joint vs marginal fixture")
def rows_with_metrics(cells,H,parents,mode):
    # Reuse original six-arm eligibility exactly, with a local capture wrapper
    # to obtain already-qualified endpoints. Never change parent code.
    captured=[];orig=prior.outcome
    def capture(target,roster,h):
        r=orig(target,roster,h)
        captured.append((target,tuple(roster)))
        return r
    prior.outcome=capture
    try:rows,st=prior.cases(cells,H,parents,mode)
    finally:prior.outcome=orig
    NEED(len(captured)==2*len(rows),"case capture count")
    for i,r in enumerate(rows):
        (a,ro),(b,rs)=captured[2*i:2*i+2]
        NEED(ro==rs and len(ro)==r["n_roster"],"same six-arm roster")
        u=np.array([base.endpoint(x,ro,H)[0] for x in a])
        l=np.array([base.endpoint(x,ro,H)[0] for x in b])
        for key,e in (("unlimed",u),("limed",l)):
            NEED(np.max(np.abs(np.r_[e[1]-e[0],e[2]-e[0]]-r[key][:4]))<1e-12,"captured case order")
        rr=[pair_metric(x,y,ro,H) for x,y in zip(a,b)]
        d=np.array([x[0] for x in rr]);s=np.array([x[1] for x in rr])
        NEED(np.max(np.abs(s[:,:2]-(l-u)))<1e-12,"signed Q replay")
        r.update({"control":d[0],"N":d[1],"P":d[2],"N_minus_control":d[1]-d[0],"P_minus_control":d[2]-d[0],"N_minus_P":d[1]-d[2],
                  "signed_control":s[0],"signed_N":s[1],"signed_P":s[2]})
    return rows,st
def subsets(r):
    return {"all":r,"high_actual_capture":[x for x in r if min(x["capture"][2:])>=.70-1e-12],
            "no_herbicide":[x for x in r if x["herbicide"]=="control"],"post1994":[x for x in r if x["year"]>=1995]}
def replay_panel(r,ref):
    p=prior.panel(r);NEED(p["n_cases"]==ref["n_cases"],"previous lime panel support")
    if not r:return 0.
    e=max(abs(p[a]["means"][k]-ref[a]["means"][k]) for a,keys in (("unlimed",prior.K),("limed",prior.K),("moderation",prior.MK)) for k in keys)
    NEED(e<1e-10,"previous lime means mismatch")
    return float(e)
def panel(r):
    if not r:return {"n_cases":0,"status":"NO_SUPPORT"}
    result={"n_cases":len(r),"capture_min_median_max":np.quantile([x["capture"] for x in r],[0,.5,1],axis=0).T.tolist(),"arms":{},"contrasts":{},"signed_gaps":{}}
    for a in ("control","N","P"):
        result["arms"][a]=base.summarize(r,a,METRICS)
        z=base.summarize(r,"signed_"+a,SIGNED)
        m=result["arms"][a]["means"];z["cancellation"]={}
        for k,ab in zip(SIGNED,METRICS[4:]):
            s=abs(z["means"][k]);t=m[ab]
            NEED(s<=t+1e-12,"absolute-gap triangle identity")
            z["cancellation"][k]={"abs_mean_signed_gap":s,"mean_abs_gap":t,"signed_to_absolute_ratio":s/t if t>1e-12 else None}
        result["signed_gaps"][a]=z
    for a in ("N_minus_control","P_minus_control","N_minus_P"):
        z=base.summarize(r,a,METRICS);v=np.array([x[a] for x in r])
        z["n_cases_decreased"]=dict(zip(METRICS,map(int,(v< -1e-12).sum(axis=0))))
        z["n_cases_increased"]=dict(zip(METRICS,map(int,(v>1e-12).sum(axis=0))))
        z["n_cases_tied"]=dict(zip(METRICS,map(int,(np.abs(v)<=1e-12).sum(axis=0))))
        result["contrasts"][a]=z
    result["adequate_descriptive_support"]=len(r)>=30 and result["arms"]["control"]["n_upper"]>=6
    return result
def run():
    fixtures()
    ff,tr=base.load();cells,H,parents,audit=base.source(ff,tr)
    replay0=prior.replay(cells,H,parents)
    ref=json.loads(prior.OUT.read_text());NEED(ref["status"]=="NASH_NP_LIME_MODERATION_COMPLETE","prior source")
    all_results={};replay1={}
    for mode in ("donor","taxonomy_control_conditioned"):
        rows,st=rows_with_metrics(cells,H,parents,mode)
        NEED(st==ref["results"][mode]["selection"],"lime selection count mismatch")
        all_results[mode]={"selection":st}
        for name,r in subsets(rows).items():
            replay1[mode+"_"+name]=replay_panel(r,ref["results"][mode][name])
            all_results[mode][name]=panel(r)
    a=all_results["donor"]
    primary=a["all"]["contrasts"]["N_minus_control"]
    adequate=all(a[k].get("adequate_descriptive_support",False) for k in ("all","high_actual_capture","no_herbicide"))
    criterion=bool(adequate and primary["n_upper"]==8 and primary["negative_upper"]["energy_joint"]>=6 and all(a[k]["contrasts"]["N_minus_control"]["means"]["energy_joint"]<0 for k in ("all","high_actual_capture","no_herbicide")))
    return {"status":"NASH_LIME_CONVERGENCE_COMPLETE","source_audit":audit,"parent_NP_replay_errors":replay0,"lime_panel_replay_errors":replay1,"results":all_results,"adequate_primary_and_sensitivity_support":adequate,
            "primary_joint_convergence_criterion":criterion,"one_field_descriptive":True,"no_raw_rows_exported":True}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:300]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    # Complete aggregate stored in artifact. Emit compact but complete JSON for audit.
    print(json.dumps(j))
    if j["status"]!="NASH_LIME_CONVERGENCE_COMPLETE":raise SystemExit(1)
