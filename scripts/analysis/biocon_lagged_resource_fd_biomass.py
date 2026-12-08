#!/usr/bin/env python3
"""Lagged biomass downside diagnostic, identical fixed BioCON roster."""
import collections,json,math
from pathlib import Path
import numpy as np
import biocon_reference_resource_fd as src
import biocon_reference_height_fd as base
import biocon_resource_guild_geometry as geo
import biocon_16spp_biomass_allocation as parent

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/biocon_lagged_resource_fd_biomass_20261208_v0_1.json"
CHECK=parent.require
YKEYS=("downside_log","absolute_log_change","next_log_B")
XKEYS=("lag_log_B","year","N","CO2","N_CO2","C3_share","C4_share","legume_share","G","CWM_I","CWM_R","Q_R","Q_I","Q_R_expected","Q_R_residual")
MODELS={"M0":tuple(range(11)),"M1_R":tuple(range(12)),
        "M2_I":tuple(range(11))+(12,),"M3_R_I":tuple(range(13)),
        "M4_expected_R":tuple(range(11))+(13,),
        "M5_expected_residual_R":tuple(range(11))+(13,14)}
COMPS=(("M0","persistence"),("M1_R","M0"),("M2_I","M0"),("M3_R_I","M0"),("M4_expected_R","M0"),("M5_expected_residual_R","M4_expected_R"))
YEARS=tuple(range(2010,2022))
LAM=.05

def transitions(rows,vals,log):
    D=geo.dist(vals,log);E=geo.mean_dist(D)
    h=np.array([src.scale(vals[k],log) for k in ("I_star","R_star")])
    by={(r["pid"],r["year"]):r for r in rows}
    CHECK(len(by)==len(rows),"duplicate original physical plot-year")
    out=[]
    for a in rows:
        b=by.get((a["pid"],a["year"]+1))
        if b is None:continue
        CHECK(a["ring"]==b["ring"] and a["co"]==b["co"] and a["n"]==b["n"],"plot assignment changed")
        x=np.asarray(a["mass"],float);u=float(x.sum());v=float(np.asarray(b["mass"],float).sum())
        CHECK(u>0 and v>0,"nonpositive parent mass")
        p=x/u;W=np.outer(p,p);g=np.bincount(geo.G,weights=p,minlength=4)
        Q=np.einsum("ij,aij->a",W,D);expected=float(np.sum(W*E[1]))
        G=float(1-p@p);N=float(a["n"]=="Nenrich");C=float(a["co"]=="Cenrich")
        CHECK(abs(g.sum()-1)<1e-12 and max(Q[:2])<=G+1e-12,"reference endpoint identity")
        features=np.array([math.log(u),a["year"],N,C,N*C,*g[:3],G,*(h@p),Q[1],Q[0],expected,Q[1]-expected])
        dy=math.log(v/u);y=np.array([max(0.,-dy),abs(dy),math.log(v)])
        CHECK(len(features)==len(XKEYS) and len(y)==len(YKEYS) and np.all(np.isfinite(features)) and np.all(np.isfinite(y)),"transition features")
        out.append({"ring":a["ring"],"year":b["year"],"n":a["n"],"x":features,"y":y})
    return out

def fit(X,Y,Xt,w,cols):
    X=X[:,cols];Xt=Xt[:,cols]
    mu=np.sum(w[:,None]*X,axis=0)
    sd=np.sqrt(np.sum(w[:,None]*(X-mu)**2,axis=0))
    sd[sd<1e-12]=1.
    X=(X-mu)/sd;Xt=(Xt-mu)/sd
    X=np.column_stack([np.ones(len(X)),X]);Xt=np.column_stack([np.ones(len(Xt)),Xt])
    penalty=np.diag([0.]+[LAM]*len(cols))
    coef=np.linalg.solve(X.T@(w[:,None]*X)+penalty,X.T@(w[:,None]*Y))
    pred=Xt@coef;pred[:,:2]=np.maximum(0,pred[:,:2])
    CHECK(np.isfinite(pred).all(),"nonfinite forecast")
    return pred,coef[1:]

def fold_data(rr,rings):
    X=np.array([r["x"] for r in rr]);Y=np.array([r["y"] for r in rr])
    ir=np.array([rings.index(r["ring"]) for r in rr])
    yr=np.array([r["year"] for r in rr])
    n=np.array([int(r["n"]=="Nenrich") for r in rr])
    return X,Y,ir,yr,n

def score(rr,ctx):
    rings=sorted(ctx);X,Y,ir,yr,n=fold_data(rr,rings)
    models=("persistence",*MODELS)
    err=np.empty((6,12,2,len(models),3));coef_sign={m:np.zeros((len(MODELS[m]),3),int) for m in MODELS}
    count=np.zeros((6,12,2),int);n_train=[];min_arm=999
    for i in range(6):
        for j,t in enumerate(YEARS):
            train=(ir!=i)&(yr<t);test=(ir==i)&(yr==t)
            it=np.flatnonzero(train);ie=np.flatnonzero(test)
            CHECK(len(set(ir[it]))==5 and yr[it].max()==t-1 and np.all(ir[it]!=i),"fold isolation")
            cell=[(int(ir[k]),int(yr[k]),int(n[k])) for k in it]
            counts=collections.Counter(cell)
            CHECK(len(counts)==5*(t-1999)*2 and min(counts.values())>=2,"train cell support")
            w=np.array([1/counts[k] for k in cell]);w/=w.sum();n_train.append(len(it))
            pred=[np.column_stack([np.zeros(len(ie)),np.zeros(len(ie)),X[ie,0]])]
            for name,cols in MODELS.items():
                a,b=fit(X[it],Y[it],X[ie],w,list(cols));pred.append(a)
                coef_sign[name]+=(b< -1e-12)
            for k in (0,1):
                ix=n[ie]==k;count[i,j,k]=int(ix.sum())
                CHECK(ix.sum()>=2,"test arm support")
                err[i,j,k]=np.mean((np.asarray(pred)[:,ix,:]-Y[ie[ix]])**2,axis=1)
    CHECK(np.isfinite(err).all() and np.sum(count)==int(np.sum(yr>=2010)),"OOF counts")
    # Equal N arms and years within ring.
    es=err.mean(axis=(1,2))
    rng=np.random.default_rng(20261208)
    g=[[i for i,r in enumerate(rings) if ctx[r]==c] for c in ("Camb","Cenrich")]
    CHECK([len(v) for v in g]==[3,3],"original CO2 strata")
    draw=[rng.choice(v,(10000,3),replace=True) for v in g]
    bs=(es[draw[0]].mean(axis=1)+es[draw[1]].mean(axis=1))/2
    mean=es.mean(axis=0);out={}
    for a,b in COMPS:
        ia,ib=models.index(a),models.index(b)
        q={}
        for y,key in enumerate(YKEYS):
            CHECK(mean[ib,y]>0 and np.min(bs[:,ib,y])>0,"zero baseline risk")
            v=1-mean[ia,y]/mean[ib,y];z=1-bs[:,ia,y]/bs[:,ib,y]
            q[key]={"gain":float(v),"descriptive_fixed_OOF_ring_95_interval":np.quantile(z,[.025,.975]).tolist(),
                    "n_rings_improved":int((es[:,ia,y]<es[:,ib,y]-1e-12).sum())}
        out[a+"_vs_"+b]=q
    signs={m:{XKEYS[col]:dict(zip(YKEYS,map(int,coef_sign[m][k]))) for k,col in enumerate(MODELS[m]) if col>=11} for m in MODELS}
    p=out["M1_R_vs_M0"]["downside_log"]
    strong=p["gain"]>0 and p["descriptive_fixed_OOF_ring_95_interval"][0]>0 and p["n_rings_improved"]>=5 and signs["M1_R"]["Q_R"]["downside_log"]>36
    valid=yr>=2010
    return {"n_all_transitions":len(rr),"n_test_transitions":int(valid.sum()),"n_test_nonzero_downside":int(np.sum(Y[valid,0]>0)),
            "n_folds":72,"train_rows_min_max":[min(n_train),max(n_train)],
            "test_arm_n_min_max":[int(count.min()),int(count.max())],
            "test_mean_outcomes":dict(zip(YKEYS,map(float,Y[valid].mean(axis=0)))),
            "ring_equal_MSE":{m:dict(zip(YKEYS,map(float,mean[i]))) for i,m in enumerate(models)},
            "comparisons":out,"negative_added_coefficient_fold_counts":signs,
            "primary_strong_support":bool(strong)}

def run():
    vals,cov=src.source()
    CHECK(all(cov[k]["full_nonconstant"] and cov[k]["all_positive"] for k in ("I_star","R_star")),"reference source support")
    rows,ctx,info,err=base.source_mass()
    cc=collections.Counter(r["pid"] for r in rows)
    fixed=[r for r in rows if cc[r["pid"]]==24]
    CHECK(len(fixed)==1104 and len(set(r["pid"] for r in fixed))==46,"fixed complete panel")
    rings,W,B,_=geo.grid(rows,ctx)
    old=json.loads(src.OUT.read_text())
    CHECK(old["primary_status"]=="COMPLETE","original resource result missing")
    for log,k in [(False,"resource_linear"),(True,"resource_log_sensitivity")]:
        geo.replay(W,B,geo.dist(vals,log),old["results"][k])
    # known truth: nonnegative downside clipping and no test-dependent centering
    xx=np.array([[0.],[1.],[2.]]);yy=np.column_stack([np.ones(3),np.ones(3),np.ones(3)])
    pp,_=fit(xx,yy,np.array([[100.]]),np.ones(3)/3,[0]);CHECK(np.allclose(pp,1),"constant outcome fixture")
    results={}
    for name,rr,lg in [("full_linear",rows,False),("full_log",rows,True),("complete_46_linear",fixed,False)]:
        trans=transitions(rr,vals,lg);results[name]=score(trans,ctx)
        if name=="complete_46_linear":CHECK(len(trans)==46*23,"complete transition grid")
    return {"status":"BIOCON_LAGGED_RESOURCE_FD_COMPLETE","source_support":info,"parent_replay_max_error":err,
        "trait_blob_sha":src.SHA,"n_independent_rings":6,"target_years":list(YEARS),"lambda":LAM,
        "reference_retrospective_not_prospective":True,"no_raw_records_exported":True,"results":results}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:250]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    print(json.dumps(j))
    if j["status"]!="BIOCON_LAGGED_RESOURCE_FD_COMPLETE":raise SystemExit(1)
