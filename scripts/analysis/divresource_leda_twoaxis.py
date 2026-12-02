"""LEDA two-axis reference FD, exact different-species encounter decomposition."""
import collections, csv, hashlib, io, itertools, json, math, statistics, urllib.request
from pathlib import Path
import numpy as np
import divresource_fixed_height_fd as parent
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/divresource_leda_twoaxis_20261202_v0_1.json"
BASE="https://uol.de/f/5/inst/biologie/ag/landeco/download/LEDA/Data_files/"
FILES={
"height":("canopy_height.txt","cbf5e761390d78a843512dfc1139acfc1154d46d6c1995a827354840a9f78a92","mean CH [m]","single value [m]"),
"sla":("SLA_und_geo_neu2.txt","d44bbbb91212610b885453dbd885431d0cf6ee0026c31ea33ca7077df2ac98d1","mean SLA [mm^2/mg]","single value [mm^2/mg]")}
SPECIES={"Arr_ela":"Arrhenatherum elatius","Cen_jac":"Centaurea jacea","Ant_odo":"Anthoxanthum odoratum","Pla_lan":"Plantago lanceolata","Dac_glo":"Dactylis glomerata","Kna_arv":"Knautia arvensis","Lol_per":"Lolium perenne","Pru_vul":"Prunella vulgaris"}
CHECK=parent.check
MISSING={"","na","n/a","null","none","-","(null)"}
def nonempty(v):return v.strip().casefold() not in MISSING
def positive(v):
    try:x=float(v.strip())
    except (ValueError,AttributeError):return None
    return x if math.isfinite(x) and x>0 else None

def source_trait(axis):
    file,sha,mean,single=FILES[axis]
    req=urllib.request.Request(BASE+file,headers={"User-Agent":"turnover-reference-trait-analysis/0.1"})
    with urllib.request.urlopen(req,timeout=40) as f:raw=f.read(5000001)
    CHECK(len(raw)<=5000000 and hashlib.sha256(raw).hexdigest()==sha,"LEDA pinned bytes changed")
    lines=raw.decode("cp1252").splitlines()
    reader=csv.DictReader(io.StringIO("\n".join(lines[4:])),delimiter=";")
    names=["SBS name","general method","valid","reference","original reference",mean,single]
    CHECK(set(names)<=set(reader.fieldnames or []),"LEDA literal header mismatch")
    by={s:[] for s in SPECIES};rev={v:k for k,v in SPECIES.items()}
    for r in reader:
        nm=(r.get("SBS name") or "").strip()
        if nm in rev:by[rev[nm]].append(r)
    output={};meta={}
    for mode in ("mean","single","valid1_mean"):
        vals={};m={}
        for s,rr in by.items():
            refs=collections.defaultdict(set);flags=collections.Counter();methods=collections.Counter();leaf=collections.Counter()
            for r in rr:
                flag=(r.get("valid") or "").strip();flags["source_"+flag]+=1
                v=positive(r.get(single if mode=="single" else mean) or "")
                ref=(r.get("original reference") or "").strip()
                if not nonempty(ref):ref=(r.get("reference") or "").strip()
                method=(r.get("general method") or "").strip()
                if flag not in ({"1"} if mode=="valid1_mean" else {"1","-2"}) or v is None or not nonempty(ref) or not nonempty(method):continue
                refs[ref].add(v)
                methods[method]+=1
                if axis=="sla":leaf[(r.get("leaf specific method") or "").strip() or "(blank)"]+=1
            if refs:vals[s]=statistics.median(statistics.median(v) for v in refs.values())
            m[s]={"exact_name_rows":len(rr),"eligible_reference_count":len(refs),"source_status_counts":dict(flags),"eligible_method_counts":dict(methods),"eligible_leaf_method_counts":dict(leaf)}
        full=len(vals)==8 and len(set(vals.values()))>1
        output[mode]=vals if full else None
        meta[mode]={"n_eligible_species":len(vals),"full_nonconstant_support":full,"by_species_code":m}
    return output,{"sha256":sha,"reference_source":"LEDA official export","unit":mean.split("[")[-1].rstrip("]"),"modes":meta}

def trait_space(raw):
    v={s:math.log(x) for s,x in raw.items()}
    lo,hi=min(v.values()),max(v.values())
    CHECK(hi>lo,"constant reference trait")
    return {s:(x-lo)/(hi-lo) for s,x in v.items()}
AXES=("height","sla","both")
NAMES=("B","H_species","H_group","Q","Q_within","Q_between","G","equal_roster_Q")
def plot(row,m,axis):
    y=row["y"];g=np.asarray(row["g"]);p=y/y.sum()
    z=np.array([m[s] for s in row["sp"]])
    d=np.abs(z[:,None,:]-z[None,:,:])
    D=d[:,:,0] if axis=="height" else d[:,:,1] if axis=="sla" else d.mean(axis=2)
    W=p[:,None]*p[None,:]*D
    within=float(W[g[:,None]==g[None,:]].sum());between=float(W[g[:,None]!=g[None,:]].sum())
    Q=float(W.sum());G=float(1-p@p)
    b=parent.parent.endpoint(y,g)
    CHECK(abs(Q-within-between)<1e-12 and -1e-12<=G<=1+1e-12 and Q<=G+1e-12,"plot identity")
    return np.array([b[0],b[5],b[6],Q,within,between,G,D.mean()])
def contrasts(rows,m,axis):
    cells=collections.defaultdict(list)
    for r in rows:
        k=(r["pool"],r["sp"],r["shade"],r["F"]);cells[k].append(plot(r,m,axis))
    out=[]
    for k in sorted(cells):
        pool,sp,shade,F=k
        if F:continue
        aa,bb=cells[k],cells[(pool,sp,shade,1)]
        CHECK(len(aa)==len(bb)==(2 if len(sp)==4 else 1),"matched arm count")
        a,b=np.mean(aa,axis=0),np.mean(bb,axis=0);d=b-a
        CHECK(abs(d[3]-d[4]-d[5])<1e-12 and abs(d[7])<1e-12,"FD contribution identity")
        extra=None
        if min(a[6],b[6])>1e-12:
            D0,D1=a[3]/a[6],b[3]/b[6]
            E=(D0+D1)/2*d[6];C=(a[6]+b[6])/2*(D1-D0)
            CHECK(abs(d[3]-E-C)<1e-12,"encounter product identity")
            if len(sp)==2:CHECK(abs(C)<1e-12,"two-species conditional distance invariant")
            extra=np.array([D0,D1,D1-D0,E,C])
        out.append({"pool":pool,"shade":shade,"n":len(sp),"a":a,"b":b,"d":d,"extra":extra})
    CHECK(len(out)==28 and len(cells)==56,"cohort changed")
    return out
def summarize(c):
    def v(z):return dict(zip(NAMES,map(float,z)))
    d=np.array([r["d"] for r in c])
    x={"n":len(c),"control":v(np.mean([r["a"] for r in c],axis=0)),"fertilized":v(np.mean([r["b"] for r in c],axis=0)),"delta":v(d.mean(axis=0)),"Q_negative_n":int((d[:,3]<-1e-12).sum())}
    extras=[r["extra"] for r in c if r["extra"] is not None]
    x["conditional_distance_support"]=len(extras)
    if len(extras)==len(c):
        e=np.mean(extras,axis=0)
        x["conditional_decomposition"]=dict(zip(("D_control","D_fertilized","delta_D","encounter_component","distance_component"),map(float,e)))
        CHECK(abs(x["delta"]["Q"]-e[3]-e[4])<1e-12,"aggregate decomposition")
    else:x["conditional_decomposition"]=None
    return x
def four(c):
    out={str(s):{p:summarize([r for r in c if r["n"]==4 and r["shade"]==s and (p=="pooled" or r["pool"]==p)]) for p in ("pooled","A","B")} for s in (0,1)}
    diff={p:out["1"][p]["delta"]["Q"]-out["0"][p]["delta"]["Q"] for p in ("pooled","A","B")}
    passes=all(out["1"][p]["delta"]["Q"]<0 and diff[p]<0 for p in ("A","B"))
    return {"by_shade":out,"shade_minus_unshaded_delta_Q":diff,"both_pool_direction_pass":passes}
def permute(rows,m,obs,axis):
    sets=[]
    for p in ("A","B"):
        r=next(r for r in rows if len(r["sp"])==4 and r["pool"]==p)
        for g in (0,1):
            ss=tuple(s for s,k in zip(r["sp"],r["g"]) if k==g);CHECK(len(ss)==2,"permutation support");sets.append(ss)
    values=[];npass=0
    for switch in itertools.product((0,1),repeat=4):
        z=m.copy()
        for s,b in zip(sets,switch):
            if b:z[s[0]],z[s[1]]=z[s[1]],z[s[0]]
        f=four(contrasts(rows,z,axis));values.append(f["shade_minus_unshaded_delta_Q"]["pooled"]);npass+=int(f["both_pool_direction_pass"])
    return {"n":16,"n_at_or_below_observed":int(np.sum(np.array(values)<=obs["shade_minus_unshaded_delta_Q"]["pooled"]+1e-12)),"n_direction_pass":npass,"min_median_max":np.quantile(values,[0,.5,1]).tolist()}
def run():
    h,hm=source_trait("height");s,sm=source_trait("sla")
    j={"status":"SOURCE_AUDIT_COMPLETE","source":{"height":hm,"sla":sm},"modes":{},"no_raw_rows_or_species_trait_values_exported":True}
    print("LEDA_TRAIT_COVERAGE",json.dumps({a:{k:v["n_eligible_species"] for k,v in q["modes"].items()} for a,q in j["source"].items()}),flush=True)
    if not any(h[k] is not None and s[k] is not None for k in h):return j
    rows,audit,replay=parent.source();j.update({"source_audit":audit,"parent_replay":replay,"status":"ANALYSIS_COMPLETE"})
    for mode in h:
        if h[mode] is None or s[mode] is None:
            j["modes"][mode]={"status":"INCOMPLETE_8_SPECIES_SUPPORT_HOLD"};continue
        hh,ss=trait_space(h[mode]),trait_space(s[mode])
        m={k:(hh[k],ss[k]) for k in SPECIES}
        out={}
        for ax in AXES:
            c=contrasts(rows,m,ax);f=four(c)
            out[ax]={"four_species":f,"two_species":{str(i):summarize([r for r in c if r["n"]==2 and r["shade"]==i]) for i in (0,1)},"within_guild_reference":permute(rows,m,f,ax)}
        for shade in ("0","1"):
            for p in ("pooled","A","B"):
                d=[out[a]["four_species"]["by_shade"][shade][p]["delta"]["Q"] for a in AXES]
                CHECK(abs((d[0]+d[1])/2-d[2])<1e-12,"axis mean identity")
        j["modes"][mode]={"status":"COMPLETE", "axes":out}
    return j
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:250]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n")
    print(json.dumps(j))
    if j["status"]=="SOURCE_OR_DESIGN_HOLD":raise SystemExit(1)
