#!/usr/bin/env python3
"""Exact within-guild resource vector reference; no original raw values exported."""
import collections,itertools,json,math
from pathlib import Path
import numpy as np
import biocon_reference_resource_fd as src
import biocon_reference_height_fd as base
import biocon_16spp_biomass_allocation as parent
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/biocon_resource_guild_geometry_20261208_v0_1.json"
CHECK=parent.require
G=np.asarray(base.G,int)
AXES=("I","R","R_minus_I")
GROUPS=parent.GNAMES
PAIRS=list(itertools.combinations_with_replacement(range(4),2))

def grid(rows,ctx):
    rings=sorted(ctx);idx={r:i for i,r in enumerate(rings)}
    M=np.zeros((6,24,2,16,16));N=np.zeros((6,24,2),int);B=np.zeros_like(N,float)
    for r in rows:
        x=np.asarray(r["mass"],float);b=float(x.sum());CHECK(b>0 and len(x)==16,"mass support")
        p=x/b;k=(idx[r["ring"]],r["year"]-1998,int(r["n"]=="Nenrich"))
        M[k]+=np.outer(p,p);N[k]+=1;B[k]+=b
    CHECK(N.min()>=2 and N.sum()==len(rows),"fixed arm support")
    M/=N[...,None,None];B/=N
    CHECK(np.max(np.abs(M.sum(axis=(-1,-2))-1))<1e-12,"pair mass identity")
    return rings,M[:,:,1]-M[:,:,0],B[:,:,1]-B[:,:,0],M

def dist(vals,log):
    h=[src.scale(vals[k],log) for k in ("I_star","R_star")]
    d=[np.abs(x[:,None]-x[None,:]) for x in h]
    return np.array([d[0],d[1],d[1]-d[0]])

def masks():
    out=[]
    for g,h in PAIRS:
        a=(G[:,None]==g)&(G[None,:]==h)
        if g!=h:a|=a.T
        np.fill_diagonal(a,False)
        out.append(a)
    z=np.sum(out,axis=0)
    CHECK(np.array_equal(z,1-np.eye(16,dtype=int)),"unordered pair partition")
    return out
MASK=masks()

def mean_dist(D):
    E=np.zeros_like(D)
    for m in MASK:E[:,m]=D[:,m].mean(axis=1)[:,None]
    return E

def measures(W,D):
    return np.einsum("rtij,aij->rta",W,D,optimize=True)

def stats(z,ctx,rings):
    return base.summary(z,AXES,ctx,rings)

def perm_reference(D,Ws,obs):
    # Ws shape panels x 16 x16. Batch all exact assignments, preserve I/R vector.
    p4=list(itertools.permutations(range(4)))
    iterator=itertools.product(p4,repeat=4)
    res=[]
    while True:
        chunk=list(itertools.islice(iterator,2048))
        if not chunk:break
        p=np.asarray(chunk,int)+np.arange(4)[None,:,None]*4
        p=p.reshape(-1,16)
        ds=D[:,p[:,:,None],p[:,None,:]]
        z=np.einsum("pij,anij->pan",Ws,ds,optimize=True)
        res.append(z)
    Z=np.concatenate(res,axis=2)
    CHECK(Z.shape==(len(Ws),3,331776),"exact permutation size")
    E=mean_dist(D)
    expected=np.einsum("pij,aij->pa",Ws,E,optimize=True)
    CHECK(np.max(np.abs(Z.mean(axis=2)-expected))<1e-11,"exact expectation mismatch")
    result=[]
    for p in range(len(Ws)):
        r={}
        for a,name in enumerate(AXES):
            v=Z[p,a];o=obs[p,a];n=int((v<=o+1e-12).sum())
            r[name]={"observed":float(o),"exact_reference_mean":float(v.mean()),"range":np.quantile(v,[0,1]).tolist(),
                    "central_95_reference_interval":np.quantile(v,[.025,.975]).tolist(),"median":float(np.median(v)),
                    "n_at_or_below_observed":n,"fraction_at_or_below_observed":n/len(v),"n_negative":int((v< -1e-12).sum()),"n":len(v)}
        result.append(r)
    return result

def one(W,D,ctx,rings):
    E=mean_dist(D)
    observed=measures(W,D);expected=measures(W,E);residual=observed-expected
    out={"observed":stats(observed,ctx,rings),"guild_conditioned_reference_expectation":stats(expected,ctx,rings),
         "species_placement_residual":stats(residual,ctx,rings),"pair_contributions":[]}
    recon=np.zeros_like(observed)
    for (g,h),m in zip(PAIRS,MASK):
        q=measures(W,D*m);e=measures(W,E*m);recon+=q
        out["pair_contributions"].append({"pair":GROUPS[g]+"__"+GROUPS[h],
           "observed":stats(q,ctx,rings),"expected":stats(e,ctx,rings),
           "residual":stats(q-e,ctx,rings)})
    CHECK(np.max(np.abs(recon-observed))<1e-12,"pair contribution replay")
    return out,observed

def replay(W,B,D,old):
    q=measures(W,D)
    for a,k in enumerate(("I_star","R_star")):
        ref=old[k]["all"]["contrast"]
        CHECK(abs(q[:,:,a].mean()-ref["Q"]["mean"])<1e-10,"old Q mean mismatch")
        same=G[:,None]==G[None,:]
        CHECK(abs(np.einsum("rtij,ij->rt",W,D[a]*same).mean()-ref["Q_within"]["mean"])<1e-10,"old within mean mismatch")
        CHECK(abs(np.einsum("rtij,ij->rt",W,D[a]*(~same)).mean()-ref["Q_between"]["mean"])<1e-10,"old between mean mismatch")
        CHECK(abs(B.mean()-ref["B_total"]["mean"])<1e-8,"old B mean mismatch")
    CHECK(abs(q[:,:,2].mean()-old["paired_axis_difference"]["R_star_minus_I_star_delta_Q"]["mean"])<1e-10,"old axis contrast mismatch")

def run():
    CHECK(tuple(np.bincount(G))==(4,4,4,4),"fixed guild roster")
    vals,coverage=src.source()
    CHECK(all(coverage[k]["full_nonconstant"] and coverage[k]["all_positive"] for k in ("I_star","R_star")),"fixed source support")
    rows,ctx,info,err=base.source_mass()
    counts=collections.Counter(r["pid"] for r in rows)
    fixed=[r for r in rows if counts[r["pid"]]==24]
    CHECK(len(fixed)==1104 and len(set(r["pid"] for r in fixed))==46,"complete panel")
    rings,W,B,M=grid(rows,ctx);r2,W2,B2,M2=grid(fixed,ctx);CHECK(rings==r2,"ring ordering")
    old=json.loads(src.OUT.read_text())
    CHECK(old["primary_status"]=="COMPLETE","old result missing")
    out={}
    for mode,log,oldkey in (("linear",False,"resource_linear"),("log",True,"resource_log_sensitivity")):
        D=dist(vals,log);replay(W,B,D,old["results"][oldkey])
        a,x=one(W,D,ctx,rings);b,y=one(W2,D,ctx,rings)
        ref=perm_reference(D,np.array([W.mean(axis=(0,1)),W2.mean(axis=(0,1))]),np.array([x.mean(axis=(0,1)),y.mean(axis=(0,1))]))
        a["exact_reference"]=ref[0];b["exact_reference"]=ref[1]
        out[mode]={"full":a,"complete_46_plot":b}
    return {"status":"BIOCON_RESOURCE_GUILD_GEOMETRY_COMPLETE","source_support":info,"parent_replay_error":err,"source_blob":src.SHA,
      "source_axis_support":{k:coverage[k] for k in ("I_star","R_star")},"n_ring_years":144,"n_permutations_per_panel":331776,
      "results":out,"raw_records_exported":False,"reference_not_randomized_inference":True}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:250]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    print(json.dumps(j))
    if j["status"]!="BIOCON_RESOURCE_GUILD_GEOMETRY_COMPLETE":raise SystemExit(1)
