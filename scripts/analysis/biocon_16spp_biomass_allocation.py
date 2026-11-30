#!/usr/bin/env python3
"""Long-term 16-sown-species BioCON allocation hierarchy, one field."""
from __future__ import annotations
import collections,csv,hashlib,io,json,math,urllib.request
from decimal import Decimal
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/biocon_16spp_biomass_allocation_20261201_v0_1.json"
SOURCE="https://ndownloader.figshare.com/files/54836267"
MD5="8185b8effca37c8740ad065c53eb75d2"
GROUPS={
 "C3":("Agropyron repens","Bromus inermis","Koeleria cristata","Poa pratensis"),
 "C4":("Andropogon gerardi","Bouteloua gracilis","Schizachyrium scoparium","Sorghastrum nutans"),
 "legume":("Amorpha canescens","Lespedeza capitata","Lupinus perennis","Petalostemum villosum"),
 "forb":("Achillea millefolium","Anemone cylindrica","Asclepias tuberosa","Solidago rigida")}
GNAMES=tuple(GROUPS)
MISSING={"","NA","NaN","nan","-9999","-9999.0"}
YEARS=list(range(1998,2022))
SEED=20261201
NBOOT=10000
NAMES=("B","H_species","H_guild","H_within","effective_species","effective_guilds","realized_richness","top_species_share")+tuple("mass_"+g for g in GNAMES)+tuple("share_"+g for g in GNAMES)

def require(ok,msg):
    if not ok:raise ValueError(msg)

def entropy(x):
    z=np.asarray(x,float);z=z[z>0]
    return float(-np.sum(z*np.log(z)))

def calculate(x,indices):
    x=np.asarray(x,float);B=float(x.sum())
    require(B>0 and np.all(x>=0) and np.isfinite(x).all(),"invalid numeric 16 species mass")
    p=x/B;q=np.array([p[ix].sum() for ix in indices])
    w=np.array([q[i]*entropy(p[ix]/q[i]) if q[i]>0 else 0. for i,ix in enumerate(indices)])
    Hs=entropy(p);Hg=entropy(q);Hw=float(w.sum())
    require(abs(Hs-Hg-Hw)<1e-10,"Shannon chain identity failed")
    mass=np.array([x[ix].sum() for ix in indices])
    require(abs(B-mass.sum())<1e-8,"mass partition identity failed")
    vals=np.array([B,Hs,Hg,Hw,math.exp(Hs),math.exp(Hg),float((x>0).sum()),float(p.max()),*mass,*q])
    return vals,q,w

def num(token):
    t=(token or "").strip()
    if t in MISSING:return None
    z=Decimal(t)
    require(z.is_finite() and z>=0,"nonfinite/negative nonmissing source mass")
    return z

def prec(z):
    return Decimal(0) if z==0 else Decimal(".5")*(Decimal(10)**z.as_tuple().exponent)

def source():
    req=urllib.request.Request(SOURCE,headers={"User-Agent":"turnover-biocon-allocation/0.1"})
    with urllib.request.urlopen(req,timeout=40) as r:raw=r.read(4000001)
    require(len(raw)<=4000000 and hashlib.md5(raw).hexdigest()==MD5,"source checksum mismatch")
    reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    h=list(reader.fieldnames or [])
    require(len(h)==70,"original schema changed")
    scol=h[h.index("Monogroup")+1:h.index("AbovegroundTotal Biomass (g/m^2)")]
    names=[s.removesuffix(" (g/m^2)") for s in scol]
    flags=[s for s in h if s.endswith(" planted")]
    require(len(scol)==len(flags)==16 and set(names)==set(s for g in GROUPS.values() for s in g),"source species or four functional type map mismatch")
    require([s.split()[0][:3].casefold()+"."+s.split()[1][:3].casefold() for s in names]==[s.removesuffix(" planted").casefold() for s in flags],"source flag mapping mismatch")
    indices=[np.array([names.index(s) for s in GROUPS[g]],int) for g in GNAMES]
    allplot={};allrows=set();allharvest=collections.Counter();status=collections.Counter();armstatus=collections.defaultdict(collections.Counter)
    rows=[];ring_context={};nsource=0
    for r in reader:
        nsource+=1
        v=lambda k:(r.get(k) or "").strip()
        if v("Experiment")!="M" or v("CountOfSpecies")!="16":continue
        require(all(v(f)=="1" for f in flags),"original 16-sown flag mismatch")
        ring,plot=v("Ring"),v("Plot");pid=(ring,plot);co,n=v("CO2 Treatment"),v("Nitrogen Treatment")
        require(co in ("Camb","Cenrich") and n in ("Namb","Nenrich"),"unexpected source context")
        require(pid not in allplot or allplot[pid]==(co,n),"original assignment changed over time")
        allplot[pid]=(co,n)
        require(ring not in ring_context or ring_context[ring]==co,"original ring CO2 changed")
        ring_context[ring]=co
        if v("Season")!="August":continue
        yr=int(v("year"));require(yr in YEARS,"unexpected harvest year")
        key=(pid,yr);require(key not in allrows,"duplicate original August physical plot-year")
        allrows.add(key)
        allharvest[yr]+=1
        ctx=(co,n)
        def mark(k):
            status[k]+=1;armstatus[ctx][k]+=1
        if v("Water trt")!="0" or v("Temp trt")!="0":mark("excluded_extra_water_or_temperature");continue
        B=num(v("AbovegroundTotal Biomass (g/m^2)"))
        x=[num(v(c)) for c in scol]
        if B is None or any(z is None for z in x):mark("missing_total_or_species_mass");continue
        sx=sum(x)
        if B<=0 or sx<=0:mark("nonpositive_total_entropy_undefined");continue
        tol=prec(B)+sum(prec(z) for z in x)+Decimal("0.000001")*max(abs(B),abs(sx))
        if abs(B-sx)>tol:mark("species_sum_mismatch");continue
        y,q,w=calculate([float(z) for z in x],indices)
        rows.append({"pid":pid,"ring":ring,"co":co,"n":n,"year":yr,"y":y,"q":q,"w":w})
        mark("qualified")
    require(nsource==17808,"original 17808 source row count changed")
    require(len(allplot)==48 and collections.Counter(allplot.values())=={(c,n):12 for c in ("Camb","Cenrich") for n in ("Namb","Nenrich")},"original 48-plot factorial design changed")
    require(collections.Counter(ring_context.values())=={"Camb":3,"Cenrich":3},"not original six rings 3+3")
    require(len(allrows)==48*24 and all(allharvest[y]==48 for y in YEARS),"original complete August design grid changed")
    # Missing or inconsistent outcomes are not treated as species absences.
    info={"source_csv_md5":MD5,"original_rows":nsource,"original_16_species_plots":len(allplot),
          "original_August_plot_years":len(allrows),"source_counts_by_status":dict(status),
          "source_counts_by_treatment":[{"co2":c,"N":n,**dict(v)} for (c,n),v in sorted(armstatus.items())],
          "original_functional_groups":4,"species_per_group":4,"original_sown_composition_fixed":True,
          "source_continuous_trait_timing_HOLD_unchanged":True,
          "no_raw_observations_exported":True}
    return rows,ring_context,info

def prepare(rows,ring_context,years=None):
    buckets=collections.defaultdict(list)
    for r in rows:buckets[(r["ring"],r["year"],r["n"])].append(r)
    rings=sorted(ring_context)
    valid=[y for y in (YEARS if years is None else years) if all(len(buckets[(r,y,n)])>=2 for r in rings for n in ("Namb","Nenrich"))]
    require(len(valid)>=15 and sum(y<=2009 for y in valid)>=6 and sum(y>=2010 for y in valid)>=6,"frozen common-year support HOLD")
    D=np.empty((6,len(valid),len(NAMES)))
    level=np.empty((6,len(valid),2,len(NAMES)))
    detail=[]
    for i,ring in enumerate(rings):
        for j,yr in enumerate(valid):
            a,b=[buckets[(ring,yr,n)] for n in ("Namb","Nenrich")]
            av,bv=[np.mean([r["y"] for r in ss],axis=0) for ss in (a,b)]
            level[i,j]=[av,bv];D[i,j]=bv-av
            Q,W=[np.mean([r["q"] for r in ss],axis=0) for ss in (a,b)],[np.mean([r["w"] for r in ss],axis=0) for ss in (a,b)]
            if np.all(np.asarray(Q)>0):
                L=[W[k]/Q[k] for k in (0,1)]
                reweight=float(np.sum((L[0]+L[1])/2*(Q[1]-Q[0])))
                within=float(np.sum((Q[0]+Q[1])/2*(L[1]-L[0])))
                dw=float(D[i,j,NAMES.index("H_within")])
                require(abs(dw-reweight-within)<1e-10,"weighted within entropy accounting failed")
                detail.append({"ring":i,"year":yr,"delta_within":dw,"reweight":reweight,"conditional":within})
    require(np.max(np.abs(D[:,:,1]-D[:,:,2]-D[:,:,3]))<1e-10,"mean entropy contrast identity failed")
    require(np.max(np.abs(D[:,:,0]-D[:,:,8:12].sum(axis=2)))<1e-8,"mean mass contrast identity failed")
    return rings,valid,D,level,detail

def aggregate(rings,years,D,level,ring_context):
    ii=[np.array([i for i,r in enumerate(rings) if ring_context[r]==c]) for c in ("Camb","Cenrich")]
    rng=np.random.default_rng(SEED)
    draw=[rng.choice(v,(NBOOT,3),replace=True) for v in ii]
    def stats(v,boot):
        return {k:{"mean_N_enriched_minus_ambient":float(v[j]),"descriptive_ring_resample_95_interval":np.quantile(boot[:,j],[.025,.975]).tolist()} for j,k in enumerate(NAMES)}
    out={}
    for label,idx in (("all",list(range(len(years)))),("early",[j for j,y in enumerate(years) if y<=2009]),("late",[j for j,y in enumerate(years) if y>=2010])):
        z=D[:,idx,:].mean(axis=1)
        a,b=[z[v].mean(axis=0) for v in ii]
        ba,bb=[z[v].mean(axis=1) for v in draw]
        lev=level[:,idx,:,:].mean(axis=(0,1))
        out[label]={"n_common_years":len(idx),"ambient_CO2":stats(a,ba),"enriched_CO2":stats(b,bb),
                    "all_rings":stats(z.mean(axis=0),(ba+bb)/2),"CO2_modification_of_N_effect":stats(b-a,bb-ba),
                    "overall_arm_means":{"Namb":dict(zip(NAMES,map(float,lev[0]))),"Nenrich":dict(zip(NAMES,map(float,lev[1])))},
                    "ring_sign_counts":{k:{"positive":int(np.sum(z[:,j]>1e-12)),"negative":int(np.sum(z[:,j]<-1e-12))} for j,k in enumerate(NAMES)},
                    "ring_years_biomass_up_species_entropy_down":int(np.sum((D[:,idx,0]>0)&(D[:,idx,1]<0)))}
    return out

def run():
    # Known truth uniform 16 species and group-internal dominance.
    ix=[np.arange(4*g,4*g+4) for g in range(4)]
    a,_,_=calculate(np.ones(16),ix);b,_,_=calculate(np.tile([4.,0.,0.,0.],4),ix)
    require(abs(a[1]-math.log(16))<1e-12 and abs(a[2]-b[2])<1e-12 and abs(b[3])<1e-12,"synthetic entropy fixture")
    print("SYNTHETIC_HIERARCHICAL_ENTROPY_PASS")
    rows,ctx,info=source()
    rings,ys,D,L,detail=prepare(rows,ctx)
    agg=aggregate(rings,ys,D,L,ctx)
    common=[r for r in rows if r["year"] in ys]
    counts=collections.Counter(r["pid"] for r in common)
    complete={p for p,n in counts.items() if n==len(ys)}
    fixed=[r for r in common if r["pid"] in complete]
    try:
        rr,yy,dd,ll,det=prepare(fixed,ctx,ys)
        require(yy==ys,"complete-plot sensitivity changed common years")
        sens={"status":"COMPLETE_LONGITUDINAL_PLOT_SENSITIVITY_COMPLETE","n_plots":len(complete),
              "n_plot_years":len(fixed),"all_years":aggregate(rr,yy,dd,ll,ctx)["all"]}
    except ValueError as exc:sens={"status":"COMPLETE_LONGITUDINAL_PLOT_SUPPORT_HOLD","n_plots":len(complete),"reason":str(exc)}
    opt={"n_supported_ring_years":len(detail),"n_target_ring_years":6*len(ys),"exact_decomposition_on_common_support":True}
    if detail:
        # Equal ring weights where supported; full set reported separately.
        z=[]
        for i in range(6):
            ss=[r for r in detail if r["ring"]==i]
            if not ss:break
            z.append([np.mean([r[k] for r in ss]) for k in ("delta_within","reweight","conditional")])
        if len(z)==6:opt.update({"status":"DESCRIPTIVE_SUPPORTED_RING_YEAR_DECOMPOSITION","ring_equal_means":dict(zip(("delta_within","guild_share_reweighting","conditional_within_guild_entropy_change"),map(float,np.mean(z,axis=0))))})
        else:opt["status"]="SOME_RING_SUPPORT_HOLD"
    else:opt["status"]="NO_COMPLETE_GUILD_SUPPORT"
    info.update({"common_years":ys,"n_common_years":len(ys),"n_common_year_plot_records":len(common),
                 "n_distinct_qualified_common_year_plots":len(counts),"n_ring_year_N_contrasts":6*len(ys),"ring_clusters":6})
    return {"status":"BIOCON_LONG_TERM_ALLOCATION_COMPLETE","source_support":info,"N_effects":agg,"complete_plot_sensitivity":sens,
            "within_guild_entropy_decomposition":opt,"bootstrap_draws":NBOOT,"only_one_field_experiment":True,
            "ring_resampling_descriptive":True,"realized_biomass_diversity_not_assigned_FD":True,
            "no_K_FD_causal_mediation":True,"previous_results_unchanged":True}

if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","failure_class":type(e).__name__,"reason":str(e)[:200] if isinstance(e,ValueError) else "source/parser/numeric gate"}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(j,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(j,ensure_ascii=False))
    if j["status"]!="BIOCON_LONG_TERM_ALLOCATION_COMPLETE":raise SystemExit(1)
