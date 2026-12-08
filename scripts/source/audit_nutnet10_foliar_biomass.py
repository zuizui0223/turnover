#!/usr/bin/env python3
"""Chen 2024 public source gate: inspect fixed version and schema, not outcomes."""
import csv,collections,hashlib,io,json,re,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nutnet10_foliar_biomass_source_gate_20261209_v0_1.json"
API="https://api.figshare.com/v2/articles/26489773/versions/1"
DOI="10.6084/m9.figshare.26489773.v1"
TARGET={"five leaf traits from 10 nutnet sites.csv":"trait","cover and biomass data from 10 nutnet sites.csv":"community"}
def get(url,cap):
    req=urllib.request.Request(url,headers={"User-Agent":"turnover-source-audit/0.1","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=40) as r:b=r.read(cap+1)
    if len(b)>cap:raise ValueError("size cap")
    return b
def check(x,msg):
    if not x:raise ValueError(msg)
def digest(b):return hashlib.sha256(b).hexdigest()
def norm(s):return s.strip().casefold()
def audit(raw,kind):
    rd=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""))
    h=rd.fieldnames or []
    check(len(h)==len(set(h)),"duplicate headers")
    rows=list(rd)
    check(all(None not in x for x in rows),"ragged rows")
    wanted={"site_code","standard_taxon","treatment","TraitName1","avg.value"} if kind=="trait" else {"site_code","trt","standard_taxon","block","plot","year_trt","year","max_cover"}
    result={"headers":h,"n_rows":len(rows),"expected_columns_missing":sorted(wanted-set(h))}
    for k in ("site_code","treatment","trt","TraitName1","year_trt","year","block"):
        if k in h:
            c=collections.Counter((x[k] or "").strip() for x in rows)
            result[k]={"n_unique":len(c),"counts":dict(c) if len(c)<=80 else None}
    if "standard_taxon" in h:
        result["n_source_taxa"]=len({x["standard_taxon"].strip() for x in rows if x["standard_taxon"]})
    keys=("site_code","treatment","standard_taxon","TraitName1") if kind=="trait" else ("site_code","block","plot","trt","year_trt","standard_taxon")
    if set(keys)<=set(h):
        ct=collections.Counter(tuple(x[k] for k in keys) for x in rows)
        result["candidate_keys"]=list(keys)
        result["duplicate_key_rows"]=sum(n-1 for n in ct.values())
    if kind=="community":
        result["biomass_candidate_headers"]=[x for x in h if re.search("biomass|anpp|mass|live",x,re.I)]
        pk=("site_code","block","plot","trt","year_trt")
        if set(pk)<=set(h):
            c=collections.defaultdict(set)
            for r in rows:
                key=tuple(r[k] for k in pk)
                for x in result["biomass_candidate_headers"]:
                    c[(key,x)].add(r[x])
            result["biomass_fields_consistency"]={x:{"plot_year_keys":sum(y==x for k,y in c),"keys_multiple_literals":sum(y==x and len(v)>1 for (k,y),v in c.items())} for x in result["biomass_candidate_headers"]}
    return result
def guard(f):
    try:return f()
    except urllib.error.HTTPError as e:return {"status":"ACCESS_HOLD","http_status":e.code}
    except Exception as e:return {"status":"SOURCE_OR_SCHEMA_HOLD","class":type(e).__name__,"reason":str(e)[:200]}
def run():
    meta=json.loads(get(API,4000000))
    check(meta["id"]==26489773 and meta["version"]==1,"version identity")
    check(DOI==meta.get("doi"),"DOI identity")
    fs=meta.get("files",[])
    result={"status":"MANIFEST_VERIFIED","article_id":meta["id"],"version":meta["version"],"doi":meta.get("doi"),"title":meta.get("title"),"license":meta.get("license"),"manifest":[{k:f.get(k) for k in ("id","name","size","computed_md5","supplied_md5","downloadUrl")} for f in fs],"files":{},"effect_status":"NOT_ANALYZED"}
    for f in fs:
        k=norm(f["name"])
        if k not in TARGET:continue
        kind=TARGET[k]
        def one():
            n=int(f["size"]);check(n<=50000000,"file size cap")
            # Published version manifest URL, no login.
            url=f.get("downloadUrl") or "https://ndownloader.figshare.com/files/"+str(f["id"])
            b=get(url,n)
            check(len(b)==n,"size mismatch")
            md5=f.get("computed_md5") or f.get("supplied_md5")
            check(bool(md5) and hashlib.md5(b).hexdigest()==md5,"source MD5 mismatch")
            return {"status":"BYTES_VERIFIED","name":f["name"],"id":f["id"],"bytes":n,"md5":md5,"sha256":digest(b),"audit":audit(b,kind)}
        result["files"][kind]=guard(one)
    result["schema_admission"]="REVIEW_REQUIRED" if all(result["files"].get(k,{}).get("status")=="BYTES_VERIFIED" for k in TARGET.values()) else "HOLD"
    return result
if __name__=="__main__":
    j=guard(run);OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2,ensure_ascii=False)+"\n");print(json.dumps(j,ensure_ascii=False))
