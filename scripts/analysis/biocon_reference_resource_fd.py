#!/usr/bin/env python3
"""BioCON ambient monoculture reference resource-space FD, full roster."""
import csv,io,hashlib,json,math,urllib.request,collections
from pathlib import Path
import numpy as np
import biocon_reference_height_fd as base
import biocon_16spp_biomass_allocation as parent
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/biocon_reference_resource_fd_20261206_v0_1.json"
URL="https://raw.githubusercontent.com/kaitkimmel/FDiv/e61c8814f3fc8e8fa7cac6141ee462c3e8b22554/data/Cleaned/cdrnaca_traitsout.csv"
SHA="295d760e6cde3102a8e5b4ef325f6ea7d0a8372f"
AXES=("I_star","R_star","SLA","Seed_mass")
CHECK=parent.require
def source():
    req=urllib.request.Request(URL,headers={"User-Agent":"turnover-biocon-reference-resource/0.1"})
    with urllib.request.urlopen(req,timeout=40) as r:raw=r.read(40001)
    CHECK(len(raw)<=40000 and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()==SHA,"author source hash")
    rd=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    CHECK(set(("monospecies","CO2.Treatment","Nitrogen.Treatment",*AXES))<=set(rd.fieldnames or []),"author source schema")
    rows={}
    for r in rd:
        CHECK((r["CO2.Treatment"],r["Nitrogen.Treatment"])==("Camb","Namb"),"non-ambient reference")
        s=r["monospecies"].strip().replace("."," ")
        CHECK(s in base.SPECIES and s not in rows,"reference species identity")
        rows[s]=r
    CHECK(set(rows)==set(base.SPECIES),"fixed 16-species reference roster")
    vals={};support={}
    for axis in AXES:
        x=[]
        for s in base.SPECIES:
            try:z=float(rows[s][axis])
            except (ValueError,TypeError):z=float("nan")
            ok=math.isfinite(z) and (z>=0 if axis in ("I_star","R_star") else z>0) and (axis!="I_star" or z<=1)
            x.append(z if ok else float("nan"))
        x=np.array(x)
        n=int(np.isfinite(x).sum())
        support[axis]={"n_qualified_species":n,"full_nonconstant":bool(n==16 and np.ptp(x)>0),
             "all_positive":n==16 and bool(np.all(x>0))}
        if support[axis]["full_nonconstant"]:vals[axis]=x
    return vals,support
def scale(x,log=False):
    z=np.log(x) if log else x
    CHECK(np.isfinite(z).all() and np.ptp(z)>0,"trait range")
    return (z-z.min())/np.ptp(z)
def endpoint(x,roster,h):
    B=float(x.sum());CHECK(B>0 and len(roster)==16,"full-roster positive mass")
    p=x[roster]/B;dist=np.abs(h[:,None,:]-h[None,:,:]).mean(axis=2)
    g=base.G[roster];same=g[:,None]==g[None,:];W=p[:,None]*p[None,:]*dist
    q=float(W.sum());within=float(W[same].sum());between=float(W[~same].sum());G=float(1-p@p)
    CHECK(abs(q-within-between)<1e-12 and q<=G+1e-12,"Rao partition")
    return np.array([B,q,G,within,between,float(p@h.mean(axis=1)),B,1.])
def analyze(rows,ctx,roster,h):
    x=base.result(rows,ctx,roster,h)
    rings,A,d,cov=base.grid(rows,ctx,roster,h)
    late_early=d[:,12:].mean(axis=1)-d[:,:12].mean(axis=1)
    x["paired_late_minus_early"]=base.summary(late_early[:,None,:],base.NAMES,ctx,rings)
    return x,d
def group(rows,ctx,roster,vals,axes,log,fixed):
    H=[scale(vals[k],log) for k in axes]
    out={};D={}
    for a,h in zip(axes,H):
        z,d=analyze(rows,ctx,roster,h[:,None]);out[a]=z;D[a]=d
    Z=np.column_stack(H);z,d=analyze(rows,ctx,roster,Z);out["joint"]=z
    CHECK(np.max(np.abs(d[:,:,1]-(D[axes[0]][:,:,1]+D[axes[1]][:,:,1])/2))<1e-12,"axis average identity")
    rings=sorted(ctx);delta=D[axes[1]][:,:,1]-D[axes[0]][:,:,1]
    out["paired_axis_difference"]=base.summary(delta[:,:,None],(axes[1]+"_minus_"+axes[0]+"_delta_Q",),ctx,rings)
    out["complete_46_plot_joint"]=analyze(fixed,ctx,roster,Z)[0]
    return out
def run():
    vals,support=source();j={"status":"SOURCE_AUDIT_COMPLETE","source":{"url":URL,"git_blob_sha":SHA,"ambient_only":True,"coverage":support},"no_raw_rows_exported":True,"primary_status":"FULL_ROSTER_SOURCE_HOLD","secondary_status":"FULL_ROSTER_SOURCE_HOLD"}
    print("TRAIT_SUPPORT",json.dumps(support),flush=True)
    primary=all(k in vals for k in AXES[:2])
    secondary=all(k in vals and support[k]["all_positive"] for k in AXES[2:])
    if not (primary or secondary):return j
    rows,ctx,info,err=base.source_mass()
    counts=collections.Counter(r["pid"] for r in rows)
    fixed=[r for r in rows if counts[r["pid"]]==24]
    CHECK(len(fixed)==1104 and len(set(r["pid"] for r in fixed))==46,"fixed complete panel")
    base.endpoint=endpoint
    base.NAMES=tuple("CWM_reference_scaled_mean" if n=="CWM_height" else n for n in base.NAMES)
    roster=list(range(16))
    j.update({"status":"REFERENCE_RESOURCE_ANALYSIS_COMPLETE","source_support":info,"parent_replay_error":err,"results":{}})
    if primary:
        j["results"]["resource_linear"]=group(rows,ctx,roster,vals,AXES[:2],False,fixed);j["primary_status"]="COMPLETE"
        if all(support[k]["all_positive"] for k in AXES[:2]):
            j["results"]["resource_log_sensitivity"]=group(rows,ctx,roster,vals,AXES[:2],True,fixed)
        else:j["resource_log_sensitivity_status"]="NONPOSITIVE_SOURCE_HOLD"
    if secondary:
        j["results"]["SLA_seed_secondary"]=group(rows,ctx,roster,vals,AXES[2:],True,fixed)
        j["secondary_status"]="COMPILED_REFERENCE_COMPLETE_WITH_PUBLISHED_E120_SUBSTITUTIONS"
    return j
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:250]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    # Full aggregate artifact, concise log: enough for numerical summary without truncating.
    print(json.dumps(j))
    if j["status"]=="SOURCE_OR_DESIGN_HOLD":raise SystemExit(1)
