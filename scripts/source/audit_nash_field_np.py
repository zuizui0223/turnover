"""Bounded verified Nash source + paired leaf N/P reference schema audit."""
import csv,io,json,hashlib,collections,re,urllib.request,urllib.error,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nash_field_np_source_gate_20261209_v0_1.json"
BASE="https://zenodo.org/records/18348312/files/"
PINS={"NashKS_biomass.csv":"0d642f9e157634006bb0c556ae19a426","NashKS_plots.csv":"9cf744fa778634c2dbdc8187889213e3","NashKS_taxa.csv":"4a1e89e8533ce344bfac0f9ecb901b7e","NashKS_treatments.csv":"4215e9f60d4314c83c5f4d84dce22af4","README_NashKS.txt":"8885cdcbba1b82abe8cfb6fd1f2f4bf6"}
TRAIT="https://raw.githubusercontent.com/geco-bern/leafnp_data/c0247ec0e6430492e87378941d3c6632872324ea/data-raw/global_leaf_NP_total_Di_20210224.csv"
BLOB="91e6b8e1e7c1991276cd8d5617808a973af3a980"
def get(u,cap=7000000):
    q=urllib.request.Request(u,headers={"User-Agent":"turnover-public-source-audit/0.1","Accept-Encoding":"identity"})
    with urllib.request.urlopen(q,timeout=30) as r:b=r.read(cap+1)
    if len(b)>cap:raise ValueError("source exceeds cap")
    return b
def decode(b):
    for e in ("utf-8-sig","cp1252"):
        try:return b.decode(e),e
        except UnicodeDecodeError:pass
    raise ValueError("unresolved source encoding")
def csv_rows(b):
    s,enc=decode(b);r=csv.DictReader(io.StringIO(s,newline=""))
    h=r.fieldnames or []
    if len(h)!=len(set(h)) or len(h)<2:raise ValueError("header not rectangular")
    rows=list(r)
    if any(None in x for x in rows):raise ValueError("ragged CSV")
    return h,rows,enc
def norm(s):
    return re.sub(r"[^a-z0-9]","",str(s).lower())
def file_one(item):
    n,md=item
    b=get(BASE+n+"?download=1")
    if hashlib.md5(b).hexdigest()!=md:raise ValueError("published MD5 mismatch")
    q={"status":"BYTES_VERIFIED","n_bytes":len(b),"md5":md,"sha256":hashlib.sha256(b).hexdigest()}
    if n.endswith(".txt"):
        s,enc=decode(b);q["encoding"]=enc
        # keep only schema/protocol lines, not author contact details.
        lines=[x for x in s.splitlines() if re.search(r"biomass|NashKS_|nutrient|quadrat|dry mass|unit|seed.sow|sampling",x,re.I) and "@" not in x]
        q["metadata_excerpt"]=lines[:90];return q
    h,r,enc=csv_rows(b);q.update(headers=h,n_rows=len(r),encoding=enc)
    domains={}
    for k in h:
        a=norm(k)
        if a in {"year","plot","plottype","insecticide","molluscicide","fencing","ph","herbicide","competition","nutrient","nuttreat","nutrienttreatment","datatype","division","lifeform","family","sowing","seedsown"}:
            c=collections.Counter((x[k] or "").strip() for x in r)
            domains[k]={"n_unique":len(c),"counts":dict(c) if len(c)<=30 else None}
    q["design_domains"]=domains
    return q
def trait():
    b=get(TRAIT)
    if len(b)!=5622486 or hashlib.sha1(b"blob "+str(len(b)).encode()+b"\x00"+b).hexdigest()!=BLOB:raise ValueError("pinned trait blob mismatch")
    h,r,enc=csv_rows(b)
    q={"status":"BYTES_VERIFIED","n_bytes":len(b),"git_blob":BLOB,"sha256":hashlib.sha256(b).hexdigest(),"headers":h,"n_rows":len(r),"encoding":enc}
    # Schema audit only: counts of positive paired values, no values exported.
    lookup={norm(k):k for k in h}
    if "leafn" in lookup and "leafp" in lookup:
        def positive(x):
            try:return 0<float(x)<float("inf")
            except (ValueError,TypeError):return False
        q["n_positive_paired_rows"]=sum(positive(x[lookup["leafn"]]) and positive(x[lookup["leafp"]]) for x in r)
    return q
def guard(f):
    try:return f()
    except urllib.error.HTTPError as e:return {"status":"ACCESS_HOLD","http_status":e.code}
    except Exception as e:return {"status":"ACCESS_OR_SCHEMA_HOLD","class":type(e).__name__,"reason":str(e)[:180]}
def run():
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as p:
        fs={k:p.submit(guard,lambda item=(k,v):file_one(item)) for k,v in PINS.items()}
        tr=p.submit(guard,trait)
        out={k:v.result() for k,v in fs.items()};t=tr.result()
    return {"status":"SOURCE_AUDIT_COMPLETE","field":out,"trait":t,
      "all_bytes_verified":all(x["status"]=="BYTES_VERIFIED" for x in [*out.values(),t]),
      "effect_status":"NOT_ANALYZED","raw_rows_exported":False}
if __name__=="__main__":
    j=run();OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2,ensure_ascii=False)+"\n");print(json.dumps(j,ensure_ascii=False))
