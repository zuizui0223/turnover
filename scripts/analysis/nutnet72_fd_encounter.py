#!/usr/bin/env python3
"""Independent-donor NutNet cover-weighted reference FD and encounter decomposition."""
import collections,csv,hashlib,io,json,math,statistics,urllib.request
from pathlib import Path
import numpy as np
import nutnet72_height_sorting as prior
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nutnet72_fd_encounter_20261202_v0_1.json"
SLA_URL="https://uol.de/f/5/inst/biologie/ag/landeco/download/LEDA/Data_files/SLA_und_geo_neu2.txt"
SLA_SHA="d44bbbb91212610b885453dbd885431d0cf6ee0026c31ea33ca7077df2ac98d1"
GUILDS=("GRAMINOID","FORB")
CHECK=prior.require
def valid(s):return s.strip().casefold() not in ("","na","n/a","null","none","-","(null)")
def sla(names):
    req=urllib.request.Request(SLA_URL,headers={"User-Agent":"turnover-nutnet-sla/0.1"})
    with urllib.request.urlopen(req,timeout=40) as r:raw=r.read(5000001)
    CHECK(len(raw)<=5000000 and hashlib.sha256(raw).hexdigest()==SLA_SHA,"LEDA source digest")
    rows=csv.DictReader(io.StringIO("\n".join(raw.decode("cp1252").splitlines()[4:])),delimiter=";")
    cols={"SBS name","valid","reference","original reference","general method","mean SLA [mm^2/mg]","leaf specific method"}
    CHECK(cols<=set(rows.fieldnames or []),"LEDA exact schema")
    refs=collections.defaultdict(lambda:collections.defaultdict(set));matched=set();methods=collections.Counter();leaf=collections.Counter()
    for r in rows:
        n=prior.binomial(r.get("SBS name"))
        if n not in names:continue
        matched.add(n)
        if (r.get("valid") or "").strip() not in ("1","-2"):continue
        try:x=float(r.get("mean SLA [mm^2/mg]") or "")
        except (TypeError,ValueError):continue
        if not math.isfinite(x) or x<=0:continue
        ref=(r.get("original reference") or "").strip()
        if not valid(ref):ref=(r.get("reference") or "").strip()
        method=(r.get("general method") or "").strip()
        if not valid(ref) or not valid(method):continue
        refs[n][ref].add(x);methods[method]+=1;leaf[(r.get("leaf specific method") or "").strip() or "(blank)"]+=1
    out={n:statistics.median(statistics.median(v) for v in d.values()) for n,d in refs.items() if d}
    return out,{"sha256":SLA_SHA,"exact_target_binomials":len(matched),"eligible_target_binomials":len(out),"method_counts":dict(methods),"leaf_method_counts":dict(leaf),"unit":"mm^2/mg"}
def normalize(z):
    x=np.log(np.array(z,float));a,b=x.min(),x.max()
    CHECK(b>a,"constant trait")
    return (x-a)/(b-a)
def endpoints(p,D,group):
    W=p[:,None]*p[None,:]*D;Q=float(W.sum());G=float(1-p@p)
    within=float(W[group[:,None]==group[None,:]].sum());between=float(W[group[:,None]!=group[None,:]].sum())
    CHECK(abs(Q-within-between)<1e-12 and -1e-12<=G and Q<=G+1e-12,"Rao identity")
    return np.array([Q,G,within,between])
def measure(p0,p1,D,group):
    a,b=[endpoints(p,D,group) for p in (p0,p1)];d=b-a
    if min(a[1],b[1])>1e-12:
        x,y=a[0]/a[1],b[0]/b[1]
        e=(x+y)/2*d[1];c=(a[1]+b[1])/2*(y-x)
        CHECK(abs(d[0]-e-c)<1e-12,"conditional identity")
        extra=np.array([d[0],x,y,y-x,e,c])
    else:extra=None
    return d,extra
def cases(arms,bad,amb,ht,sl,scope,paired):
    groups=GUILDS if scope=="combined" else (scope,)
    blocks=sorted({(s,b) for s,b,a in arms});out=[];st=collections.Counter()
    for site,b in blocks:
        other=[ob for s,ob in blocks if s==site and ob!=b]
        CHECK(len(other)==2,"donor count")
        donor=collections.defaultdict(float)
        for ob in other:
            for k,v in arms[(site,ob,"control")].items():donor[k]+=v/2
        den=sum(v for (g,t),v in donor.items() if g in groups);allcover=sum(donor.values())
        if den<=0:st["donor_scope_absent"]+=1;continue
        roster=sorted((g,t) for g,t in donor if g in groups and (site,t) not in bad and (site,prior.binomial(t)) not in amb and prior.binomial(t) in ht and (not paired or prior.binomial(t) in sl))
        if len(roster)<3:st["fewer_than_three_scored_taxa"]+=1;continue
        captured=sum(donor[k] for k in roster)
        if captured/den<.70-1e-12:st["donor_coverage_below_70pct"]+=1;continue
        h=[ht[prior.binomial(t)] for g,t in roster]
        v=[sl[prior.binomial(t)] for g,t in roster] if paired else None
        if len(set(h))<2 or (paired and len(set(v))<2):st["constant_trait"]+=1;continue
        hs=normalize(h);D={"height":np.abs(hs[:,None]-hs[None,:])}
        if paired:
            ss=normalize(v);D["sla"]=np.abs(ss[:,None]-ss[None,:]);D["both"]=(D["height"]+D["sla"])/2
        group=np.array([GUILDS.index(g) for g,t in roster])
        p=[];cap=[]
        for a in ("control","npk"):
            cell=arms[(site,b,a)];x=np.array([cell.get(k,0.) for k in roster])
            if x.sum()<=0:break
            tot=sum(v for (g,t),v in cell.items() if g in groups)
            CHECK(tot>=x.sum()-1e-9 and tot>0,"scope cover accounting")
            p.append(x/x.sum());cap.append(float(x.sum()/tot))
        if len(p)!=2:st["zero_roster_cover_in_either_arm"]+=1;continue
        m={a:measure(p[0],p[1],d,group) for a,d in D.items()}
        if paired:
            CHECK(np.max(np.abs((m["height"][0]+m["sla"][0])/2-m["both"][0]))<1e-12,"axis mean identity")
        out.append({"site":site,"m":m,"capture":(captured/den,captured/allcover,*cap),"n_taxa":len(roster)})
        st["qualified"]+=1
    CHECK(sum(st.values())==216,"source block status")
    return out,dict(st)
def summarize(rows,coords,continents,mat,keys,m,seed):
    if not rows:return {"n_cases":0,"n_sites":0,"n_coordinates":0,"status":"NO_SUPPORT"}
    sites,ci,by,counts,agg=prior.site_structure(rows,coords)
    n=len(set(ci));x=agg(mat);out={"n_cases":len(rows),"n_sites":len(sites),"n_coordinates":n,
       "site_counts_by_continent":dict(collections.Counter(continents[s] for s in sites))}
    if n<5:return {**out,"status":"INSUFFICIENT_SUPPORT"}
    boot=m.weighted_boot(x,m.boot_weights(ci,10000,seed)) if n>=20 else None
    out["status"]="COORDINATE_INTERVAL_COMPLETE" if n>=20 else "DESCRIPTIVE_SMALL_SUPPORT"
    out["endpoints"]={k:prior.summary(x[:,i],None if boot is None else boot[:,i]) for i,k in enumerate(keys)}
    return out
def analyze(rows,st,coords,continents,m,seed,paired):
    res={"source_block_status":st}
    if not rows:return res
    res["capture_min_median_max"]=dict(zip(("donor_scope","donor_total","control_scope","npk_scope"),np.quantile([r["capture"] for r in rows],[0,.5,1],axis=0).T.tolist()))
    res["n_taxa_min_median_max"]=np.quantile([r["n_taxa"] for r in rows],[0,.5,1]).tolist()
    cond=[r for r in rows if all(v[1] is not None for v in r["m"].values())]
    res["n_conditionally_supported_blocks"]=len(cond)
    res["axes"]={}
    for a in rows[0]["m"]:
        res["axes"][a]={"all_Q":summarize(rows,coords,continents,[r["m"][a][0] for r in rows],("delta_Q","delta_G","delta_within_Q","delta_between_Q"),m,seed),
          "conditional":summarize(cond,coords,continents,[r["m"][a][1] for r in cond],("delta_Q_restricted","D_control","D_npk","delta_D","encounter_term","distance_term"),m,seed)}
    if paired:
        res["paired_axis_difference"]=summarize(cond,coords,continents,[[r["m"]["sla"][1][3]-r["m"]["height"][1][3],r["m"]["sla"][1][0]-r["m"]["height"][1][0]] for r in cond],("delta_D_SLA_minus_height","delta_Q_SLA_minus_height"),m,seed)
    return res
def run():
    # Known truth: two distinct species, distance fixed despite unevenness.
    d,e=measure(np.array([.5,.5]),np.array([.8,.2]),np.array([[0,1],[1,0]]),np.array([0,1]))
    CHECK(abs(e[5])<1e-12 and abs(e[3])<1e-12,"fixture")
    m,raw,coords,support=prior.parent()
    meta=m.parse(m.get("meta"),["","site_code","Continent","Habitat","Latitude","Longitude","First nutrient year","Year used"])
    continents={r["site_code"].strip():r["Continent"].strip() for r in meta}
    CHECK(set(continents)==set(coords),"metadata cohort")
    arms,bad,amb,names=prior.original(raw)
    ht,hi=prior.trait_map(names);sl,si=sla(names)
    print("SOURCE_SUPPORT",json.dumps({"height":len(ht),"SLA":len(sl),"both":len(set(ht)&set(sl))}),flush=True)
    out={}
    for i,scope in enumerate(("combined",*GUILDS)):
        for paired in (False,True):
            rr,st=cases(arms,bad,amb,ht,sl,scope,paired)
            out[scope+("_common" if paired else "_height_only")]=analyze(rr,st,coords,continents,m,20261202+i,paired)
    return {"status":"NUTNET72_FD_ENCOUNTER_COMPLETE","source_support":support,"GIFT":hi,"LEDA":si,"n_common_species":len(set(ht)&set(sl)),"results":out,
        "primary":"combined_common paired_axis_difference conditional >=20 coordinates","no_raw_trait_or_cover_rows_exported":True,"cover_not_biomass":True,"source_conditional_reference_traits":True}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:250]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    print(json.dumps(j))
    if j["status"]!="NUTNET72_FD_ENCOUNTER_COMPLETE":raise SystemExit(1)
