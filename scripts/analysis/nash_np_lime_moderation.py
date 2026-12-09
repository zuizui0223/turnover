#!/usr/bin/env python3
"""Same-parent/year N/P contrasts paired across lime, common six-arm roster."""
import collections as C,json,math
from pathlib import Path
import numpy as np
import nash_field_np_fd as base
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nash_np_lime_moderation_20261209_v0_1.json"
NEED=base.NEED
LIMES=("unlimed","limed")
K=base.KEYS+("CWM_N_control","CWM_P_control","Q_N_control","Q_P_control","G_control","N_add_CWM_N","N_add_CWM_P","P_add_CWM_N","P_add_CWM_P")
CK=base.CKEYS+("C_N_encounter","C_N_distance","C_P_encounter","C_P_distance")
MK=K+("C_N_minus_C_P",)
MCK=CK+("C_N_conditional_Q","C_P_conditional_Q")
def nonlime(p):
    return p[:5]+p[6:]
def pair_ctx(p):
    # same original invertebrate treatment, fencing, competition; exclude upper identity.
    return p[0],p[4],p[6]
def replay(cells,H,parents):
    old=json.loads(base.OUT.read_text());errs={}
    NEED(len(cells)==1560 and len(H)==79,"original source support changed")
    for mode in ("donor","taxonomy_control_conditioned"):
        r,st=base.cases(cells,H,parents,mode)
        prev=old["results"][mode]
        NEED(st==prev["selection"],"original selection counts changed")
        high=[x for x in r if min(x["capture"][1:])>=.70-1e-12]
        for a,rr in (("all",r),("posttreatment_capture_sensitivity",high)):
            x=base.panel(rr);ref=prev[a]
            NEED(x["n_cases"]==ref["n_cases"],"original panel count changed")
            e=max(abs(x["all"]["means"][k]-ref["all"]["means"][k]) for k in base.KEYS)
            NEED(e<1e-10,"original panel means changed");errs[mode+"_"+a]=e
    return errs
def checkroster(r,H):
    if len(r)<3:return False
    return bool(np.all(np.ptp(np.array([H[t] for t in r]),axis=0)>1e-12))
def outcome(target,roster,H):
    a,b,c=[base.endpoint(x,roster,H) for x in target]
    dn=b[0]-a[0];dp=c[0]-a[0]
    cn=dn[0]-dn[1];cp=dp[1]-dp[0]
    v=np.r_[dn,dp,cn,cp,(cn+cp)/2,b[1]-a[1],c[1]-a[1],
        math.log(target[1][0]/target[0][0]),math.log(target[2][0]/target[0][0]),
        a[3],a[0],a[1],b[3]-a[3],c[3]-a[3]]
    n=base.conditional(a[0],a[1],b[0],b[1]);p=base.conditional(a[0],a[1],c[0],c[1])
    w=None
    if n is not None and p is not None:
        ne=n[4]-n[5];nd=n[6]-n[7];pe=p[5]-p[4];pd=p[7]-p[6]
        NEED(abs(ne+nd-cn)<1e-12 and abs(pe+pd-cp)<1e-12,"axis specificity partition")
        w=np.r_[n,p,ne,nd,pe,pd]
    NEED(len(v)==len(K),"endpoint labels")
    return v,w,[a[2],b[2],c[2]]
def cases(cells,H,parents,mode):
    pairs=C.defaultdict(dict)
    for p in parents:
        NEED(p[5] in LIMES and p[5] not in pairs[nonlime(p)],"lime labels/design")
        pairs[nonlime(p)][p[5]]=p
    NEED(len(pairs)==48 and all(set(v)==set(LIMES) for v in pairs.values()),"paired lime design")
    keys=sorted({(nonlime(p),y) for p,y,a in cells})
    out=[];st=C.Counter()
    for k,y in keys:
        pp=[pairs[k][l] for l in LIMES]
        target=[[cells.get((p,y,a)) for a in base.ARMS] for p in pp]
        if any(x is None for arm in target for x in arm):
            st["incomplete_six_arm_panel"]+=1;continue
        if mode=="donor":
            donors=[]
            for q,ps in pairs.items():
                if q[1]==k[1] or pair_ctx(ps[LIMES[0]])!=pair_ctx(pp[0]):continue
                xx=[cells.get((ps[l],y,base.ARMS[0])) for l in LIMES]
                if all(x is not None for x in xx):donors.append(xx)
            if not donors:st["no_paired_other_upper_donor"]+=1;continue
            by_lime=[[d[i] for d in donors] for i in (0,1)]
            ro=[sorted(set().union(*(set(w) for B,w in ds))) for ds in by_lime]
            cap=[float(np.mean([sum(w.values())/B for B,w in ds])) for ds in by_lime]
            if not all(checkroster(z,H) for z in ro):st["donor_roster_support"]+=1;continue
            roster=sorted(set(ro[0])|set(ro[1]))
        else:
            roster=sorted(H)
            cap=[sum(x[0][1].values())/x[0][0] for x in target]
            if any(len(x[0][1])<3 for x in target):st["fewer_than_three_control_taxa"]+=1;continue
        if min(cap)<.70-1e-12:st["reference_capture_below_70"]+=1;continue
        if any(sum(w.get(t,0.) for t in roster)<=0 for arm in target for B,w in arm):
            st["zero_scored_mass"]+=1;continue
        a,b=[outcome(x,roster,H) for x in target]
        v=b[0]-a[0];m=np.r_[v,v[K.index("C_N")]-v[K.index("C_P")]]
        cond=None
        if a[1] is not None and b[1] is not None:
            w=b[1]-a[1]
            NEED(abs(w[-4]+w[-3]-v[K.index("C_N")])<1e-12 and abs(w[-2]+w[-1]-v[K.index("C_P")])<1e-12,"moderation component identity")
            cond=np.r_[w,w[-4]+w[-3],w[-2]+w[-1]]
        out.append({"upper":k[1],"year":y,"herbicide":k[-1],"unlimed":a[0],"limed":b[0],"moderation":m,
            "cond_unlimed":a[1],"cond_limed":b[1],"cond_moderation":cond,"capture":[*cap,*a[2],*b[2]],"n_roster":len(roster)})
        st["qualified"]+=1
    NEED(sum(st.values())==len(keys),"selection accounting")
    return out,dict(st)
def panel(r):
    if not r:return {"n_cases":0,"status":"NO_SUPPORT"}
    z={"n_cases":len(r),"capture_labels":["reference_unlimed","reference_limed","unlimed_C","unlimed_N","unlimed_P","limed_C","limed_N","limed_P"],
       "capture_min_median_max":np.quantile([x["capture"] for x in r],[0,.5,1],axis=0).T.tolist(),
       "roster_min_median_max":np.quantile([x["n_roster"] for x in r],[0,.5,1]).tolist()}
    for l in LIMES:z[l]=base.summarize(r,l,K)
    z["moderation"]=base.summarize(r,"moderation",MK)
    c=[x for x in r if x["cond_moderation"] is not None]
    z["conditional"]={l:base.summarize(c,"cond_"+l,CK) for l in LIMES}
    z["conditional"]["moderation"]=base.summarize(c,"cond_moderation",MCK)
    z["adequate_descriptive_support"]=len(r)>=30 and z["moderation"]["n_upper"]>=6
    return z
def run():
    ff,tr=base.load();cells,H,parents,audit=base.source(ff,tr)
    err=replay(cells,H,parents)
    results={}
    for mode in ("donor","taxonomy_control_conditioned"):
        r,st=cases(cells,H,parents,mode)
        results[mode]={"selection":st,"all":panel(r),"high_actual_capture":panel([x for x in r if min(x["capture"][2:])>=.70-1e-12]),
          "no_herbicide":panel([x for x in r if x["herbicide"]=="control"]),
          "post1994":panel([x for x in r if x["year"]>=1995])}
    x=results["donor"]
    a=x["all"];b=x["high_actual_capture"];c=x["no_herbicide"]
    adequate=all(p.get("adequate_descriptive_support",False) for p in (a,b,c))
    positive=bool(adequate and a["moderation"]["n_upper"]==8 and a["moderation"]["positive_upper"]["C_N"]>=6 and all(p["moderation"]["means"]["C_N"]>0 for p in (a,b,c)))
    return {"status":"NASH_NP_LIME_MODERATION_COMPLETE","source_audit":audit,"parent_mean_replay_errors":err,
            "results":results,"primary_directional_criterion":positive,"primary_and_sensitivity_support_adequate":adequate,
            "one_field_descriptive":True,"no_raw_rows_exported":True}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:300]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n");print(json.dumps(j))
    if j["status"]!="NASH_NP_LIME_MODERATION_COMPLETE":raise SystemExit(1)
