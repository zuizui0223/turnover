#!/usr/bin/env python3
"""Source-qualified same-parent N-only/P-only FD; fixed shared reference axes."""
import collections as C,csv,hashlib,io,itertools,json,math,re,urllib.request,concurrent.futures,statistics
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nash_field_np_fd_20261209_v0_1.json"
PARENT=("plot.type","plot","insecticide","molluscicide","fencing","lime","herbicide")
FLAGS=("n","p","k","mg")
ARMS=("no.nutr","plus.n","plus.p")
FIELD={"NashKS_biomass.csv":("61df189cc6197e89c5577ecd0615c0227ddd04821ce4fd2220e3d12c39310e77",5088646,38778),
"NashKS_plots.csv":("077b29dd22981c636de69cba3ba7dc90aa98d16d383ac160fbe40ff28c890495",153344,1152),
"NashKS_taxa.csv":("c383dc897bb320dd23b07e2303d2fa5a01c61fd67cfe0aa968bb8ec5811fc289",16775,138)}
TR="https://raw.githubusercontent.com/geco-bern/leafnp_data/c0247ec0e6430492e87378941d3c6632872324ea/data-raw/global_leaf_NP_total_Di_20210224.csv"
TSHA="33e3ba8b24b4b6b871ab7aa296e024916729954042a6f4be60107b8ac2cf685d"
NEED=lambda x,msg: None if x else (_ for _ in ()).throw(ValueError(msg))
def get(u,n,sha,count,enc):
    req=urllib.request.Request(u,headers={"User-Agent":"turnover-nash-fixed/0.1","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=40) as r:b=r.read(n+1)
    NEED(len(b)==n and hashlib.sha256(b).hexdigest()==sha,"source digest changed")
    rr=list(csv.DictReader(io.StringIO(b.decode(enc),newline="")))
    NEED(len(rr)==count and all(None not in r for r in rr),"source row count")
    return rr
def readfield(n):
    sha,size,count=FIELD[n]
    return get("https://zenodo.org/records/18348312/files/"+n+"?download=1",size,sha,count,"cp1252" if "taxa" in n else "utf-8-sig")
def clean(x):return str(x or "").strip()
def key(r,k):return tuple(clean(r[x]) for x in k)
def bn(genus,species):
    g=clean(genus).casefold();s=" ".join(clean(species).replace("_"," ").split()).casefold()
    if re.fullmatch(r"[a-z-]+",s):s=g+" "+s
    if re.fullmatch(r"[a-z-]+ [a-z-]+",s) and s.split()[0]==g and s.split()[1] not in ("sp","spp","na","unknown","agg"):return s
    return None
def numeric(x):
    try:v=float(x)
    except (ValueError,TypeError):return None
    return v if math.isfinite(v) else None
def load():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as p:
        fs={n:p.submit(readfield,n) for n in FIELD}
        tr=p.submit(get,TR,5622486,TSHA,36414,"cp1252")
        return {n:f.result() for n,f in fs.items()},tr.result()
def source(ff,tr):
    plots=ff["NashKS_plots.csv"];tax=ff["NashKS_taxa.csv"];mass=ff["NashKS_biomass.csv"]
    by={};parents=C.defaultdict(set);flags=C.defaultdict(set)
    for r in plots:
        p=key(r,PARENT);k=p+(clean(r["nutrient"]),)
        NEED(k not in by and all(p),"nonunique or missing subplot design key")
        by[k]=key(r,FLAGS);parents[p].add(k[-1]);flags[k[-1]].add(by[k])
    NEED(len(parents)==96 and len({k[1] for k in parents})==8 and all(len(v)==12 for v in parents.values()),"parent split-plot design")
    NEED(all(len(v)==1 for v in flags.values()),"treatment flag inconsistencies")
    f={a:next(iter(v)) for a,v in flags.items()}
    NEED([i for i,(a,b) in enumerate(zip(f[ARMS[0]],f[ARMS[1]])) if a!=b]==[0],"N not single axis")
    NEED([i for i,(a,b) in enumerate(zip(f[ARMS[0]],f[ARMS[2]])) if a!=b]==[1],"P not single axis")
    taxonomy={};tc=C.Counter()
    for r in tax:
        t=clean(r["taxa"]);v=(clean(r["division"]),bn(r["genus"],r["species"]),clean(r["family"]))
        NEED(t and (t not in taxonomy or taxonomy[t]==v),"ambiguous taxon key")
        taxonomy[t]=v;tc[v[0]]+=1
    vascular={k for k,v in taxonomy.items() if v[0] in ("Anthophyta","Pteridophyta")}
    species={taxonomy[k][1] for k in vascular if taxonomy[k][1]}
    x=C.defaultdict(lambda:C.defaultdict(set));dataset=C.Counter()
    for r in tr:
        b=bn(r["Genus"],r["Species"])
        if b not in species:continue
        a,c=numeric(r["leafN"]),numeric(r["leafP"]);ds=clean(r["dataset_na"])
        if a is not None and c is not None and a>0 and c>0 and ds and ds.casefold() not in ("na","nan"):
            x[b][ds].add((math.log(a),math.log(c)));dataset[ds]+=1
    traits={b:np.median([np.median(list(z),axis=0) for z in ref.values()],axis=0) for b,ref in x.items() if ref}
    # multiple taxon labels belonging to same binomial are aggregated for scored FD;
    # species vectors remain exact common reference, and vascular mass total counts all records once.
    hm={k:taxonomy[k][1] for k in vascular if taxonomy[k][1] in traits}
    NEED(len(traits)>=3,"fewer than three paired reference taxa")
    lo=np.min(list(traits.values()),axis=0);hi=np.max(list(traits.values()),axis=0)
    NEED(np.all(hi-lo>1e-12),"constant reference axis")
    ht={s:(v-lo)/(hi-lo) for s,v in traits.items()}
    cells=C.defaultdict(dict);unknown=C.Counter();nonvas=C.Counter();invalid=set();dup=C.Counter();ambiguous_cells=set();duplicate_cells=set();unknown_cells=set()
    for r in mass:
        p=key(r,PARENT);a=clean(r["nutrient"]);t=clean(r["taxa"]);y=int(r["year"])
        k=p+(a,);NEED(k in by and by[k]==key(r,FLAGS),"mass to physical subplot mismatch")
        NEED(clean(r["data.type"])=="biomass","non-biomass row")
        if a not in ARMS:continue
        kk=(p,y,a)
        z=numeric(r["value"])
        if t in cells[kk]:
            dup[t]+=1;duplicate_cells.add(kk)
        else:cells[kk][t]=z
        if t not in taxonomy:
            unknown[t]+=1;unknown_cells.add(kk)
        elif t not in vascular:
            nonvas[t]+=1
            if t not in ("Dom","Bryophytes"):ambiguous_cells.add(kk)
        elif z is None or z<0:invalid.add(kk)
    audit={"n_parents":len(parents),"n_upper_plots":len({p[1] for p in parents}),"flags":f,"n_taxon_codes":len(taxonomy),
      "n_vascular_codes":len(vascular),"n_reference_binomials":len(traits),"n_vascular_codes_matched":len(hm),
      "trait_reference_dataset_counts":dict(dataset),"unknown_mass_codes":dict(unknown),"nonvascular_mass_codes":dict(nonvas),
      "duplicate_mass_codes":dict(dup),"n_invalid_vascular_cells":len(invalid),"n_recorded_target_cells":len(cells)}
    print("SOURCE_SUPPORT",json.dumps(audit),flush=True)
    # Unmapped codes and duplicate mass cells require an explicit source-backed
    # resolution. No automatic deletion of unknown/summary labels.
    NEED(dict(unknown)=={"Bromus_sterilis":18} and dict(dup)=={"Dom":1,"Agrostis_capillaris":1,"Holcus_lanatus":1,"Rumex_acetosa":1},"source anomaly signature changed")
    NEED(set(nonvas)=={"Dom","Sp_bb","Sp_dl","Sp_wl","Bryophytes"},"unreviewed nonvascular labels")
    quarantined=invalid|unknown_cells|duplicate_cells|ambiguous_cells
    audit.update({"n_quarantined_unknown_cells":len(unknown_cells),"n_quarantined_duplicate_cells":len(duplicate_cells),"n_quarantined_unidentified_cells":len(ambiguous_cells),"n_quarantined_union":len(quarantined),"excluded_explicit_nonvascular_codes":["Dom","Bryophytes"],"no_unknown_taxon_crosswalk_or_duplicate_averaging":True})
    qualified={}
    for k,r in cells.items():
        if k in quarantined:continue
        v={t:z for t,z in r.items() if t in vascular and z is not None and z>0}
        B=sum(v.values())
        if B<=0:continue
        w=C.Counter()
        for t,z in v.items():
            if t in hm:w[hm[t]]+=z
        qualified[k]=(B,dict(w))
    return qualified,ht,parents,audit
def endpoint(x,roster,H):
    B,w=x;a=np.array([w.get(t,0.) for t in roster]);S=a.sum()
    if S<=0:return None
    p=a/S;z=np.array([H[t] for t in roster]).T
    D=np.abs(z[:,:,None]-z[:,None,:]);Q=np.einsum("i,aij,j->a",p,D,p);G=1-p@p
    NEED(np.max(Q)<=G+1e-12,"Rao bound")
    return (Q,float(G),float(S/B),z@p)
def conditional(q,g,u,h):
    if min(g,h)<=1e-12:return None
    a=q/g;b=u/h
    e=(a+b)/2*(h-g);d=(g+h)/2*(b-a)
    NEED(np.max(np.abs(u-q-e-d))<1e-12,"conditional identity")
    return np.r_[u-q,b-a,e,d]
def context(p):return (p[0],*p[4:])
def cases(cells,H,parents,mode):
    out=[];st=C.Counter()
    keys=sorted({(p,y) for p,y,a in cells})
    for p,y in keys:
        target=[cells.get((p,y,a)) for a in ARMS]
        if any(x is None for x in target):st["incomplete_triple"]+=1;continue
        if mode=="donor":
            donors=[x for (q,yy,a),x in cells.items() if yy==y and a==ARMS[0] and q[1]!=p[1] and context(q)==context(p)]
            if not donors:st["no_independent_donor"]+=1;continue
            roster=sorted(set().union(*(set(w) for B,w in donors)))
            cap=float(np.mean([sum(w.values())/B for B,w in donors]))
        else:
            roster=sorted(H);cap=sum(target[0][1].values())/target[0][0]
        if len(roster)<3:st["fewer_than_three_scored_taxa"]+=1;continue
        if cap<.70-1e-12:st["reference_capture_below_70pct"]+=1;continue
        z=np.array([H[t] for t in roster])
        if np.any(np.ptp(z,axis=0)<=1e-12):st["constant_reference_axis"]+=1;continue
        ep=[endpoint(x,roster,H) for x in target]
        if any(x is None for x in ep):st["zero_scored_mass_in_arm"]+=1;continue
        # control-conditioned roster sensitivity uses all fixed taxa; require >=3 present in control
        if mode!="donor" and sum(t in target[0][1] for t in roster)<3:st["fewer_than_three_control_scored_taxa"]+=1;continue
        a,b,c=ep;dn=b[0]-a[0];dp=c[0]-a[0]
        cn=dn[0]-dn[1];cp=dp[1]-dp[0]
        dn_c=conditional(a[0],a[1],b[0],b[1]);dp_c=conditional(a[0],a[1],c[0],c[1])
        v=np.r_[dn,dp,cn,cp,(cn+cp)/2, b[1]-a[1],c[1]-a[1],
            math.log(target[1][0]/target[0][0]),math.log(target[2][0]/target[0][0])]
        out.append({"upper":p[1],"year":y,"v":v,"capture":[cap,*[x[2] for x in ep]],"n_roster":len(roster),
                    "cond":np.r_[dn_c,dp_c] if dn_c is not None and dp_c is not None else None})
        st["qualified"]+=1
    NEED(sum(st.values())==len(keys),"case accounting")
    return out,dict(st)
KEYS=("N_add_N_Q","N_add_P_Q","P_add_N_Q","P_add_P_Q","C_N","C_P","C_mean","N_add_G","P_add_G","N_add_log_B","P_add_log_B")
CKEYS=tuple(a+"_"+k+"_"+t for a in ("N","P") for k in ("delta_Q","delta_D","encounter","distance") for t in ("N","P"))
def summarize(rows,field,keys):
    if not rows:return {"n_cases":0,"n_upper":0}
    cells=C.defaultdict(list)
    for r in rows:cells[r["upper"],r["year"]].append(r[field])
    upper=C.defaultdict(list)
    for (g,y),x in cells.items():upper[g].append(np.mean(x,axis=0))
    vals={g:np.mean(x,axis=0) for g,x in sorted(upper.items())};v=np.array(list(vals.values()))
    return {"n_cases":len(rows),"n_upper":len(vals),"n_upper_years":len(cells),
      "means":dict(zip(keys,map(float,v.mean(axis=0)))),"negative_upper":dict(zip(keys,map(int,(v< -1e-12).sum(axis=0)))),
      "positive_upper":dict(zip(keys,map(int,(v>1e-12).sum(axis=0)))),"upper_means":{g:dict(zip(keys,map(float,x))) for g,x in vals.items()}}
def panel(r):
    if not r:return {"n_cases":0,"status":"NO_SUPPORT"}
    co=[x for x in r if x["cond"] is not None]
    z={"n_cases":len(r),"capture_min_median_max":np.quantile([x["capture"] for x in r],[0,.5,1],axis=0).T.tolist(),
       "roster_min_median_max":np.quantile([x["n_roster"] for x in r],[0,.5,1]).tolist(),
       "all":summarize(r,"v",KEYS),"conditional":summarize(co,"cond",CKEYS)}
    return z
def run():
    ff,tr=load();cells,H,parents,audit=source(ff,tr)
    if cells is None:return {"status":"SOURCE_KEY_HOLD","audit":audit,"effect_status":"NOT_ANALYZED"}
    out={}
    for m in ("donor","taxonomy_control_conditioned"):
        r,st=cases(cells,H,parents,m)
        hi=[x for x in r if min(x["capture"][1:])>=.70-1e-12]
        out[m]={"selection":st,"all":panel(r),"posttreatment_capture_sensitivity":panel(hi)}
    return {"status":"NASH_NP_FD_COMPLETE","source_audit":audit,"n_valid_cells":len(cells),"results":out,
            "raw_rows_exported":False,"one_field_programme":True}
if __name__=="__main__":
    try:j=run()
    except Exception as e:j={"status":"SOURCE_OR_DESIGN_HOLD","class":type(e).__name__,"reason":str(e)[:250]}
    OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n");print(json.dumps(j))
    if j["status"]=="SOURCE_OR_DESIGN_HOLD":raise SystemExit(1)
