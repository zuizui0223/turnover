#!/usr/bin/env python3
"""Source schema and treatment-key audit only; no trait or cover values read out."""
import csv,hashlib,io,json,re,urllib.parse,urllib.request,urllib.error,zipfile
from pathlib import Path
import xlrd
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/nutnet_foliar_source_gate_20261206_v0_1.json"
DOI="10.5061/dryad.qp25093"
DRY="https://datadryad.org/api/v2"
ZMD5="e5fbba18df61376dd8a6a34b0912626e"
PREV="https://ndownloader.figshare.com/files/52508528"
EXPECTED=("foliar_cover_updated_2.xls","NutNet1(1).zip")
def get(url,cap=8000000):
    req=urllib.request.Request(url,headers={"User-Agent":"turnover-source-audit/0.1","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=35) as r:
        b=r.read(cap+1)
    if len(b)>cap:raise ValueError("source response too large")
    return b
def sha(x):return hashlib.sha256(x).hexdigest()
def link(x):
    return x.get("href") if isinstance(x,dict) else None
def list_embedded(x,k):
    e=x.get("_embedded",{});v=e.get(k,[])
    if not isinstance(v,list):raise ValueError("unexpected public API list")
    return v
def text(v):
    if v is None:return ""
    if isinstance(v,float) and v.is_integer():return str(int(v))
    return str(v).strip()
def norm(v):return re.sub(r"[^a-z0-9]","",text(v).casefold())
def sheet_audit(raw,prior):
    wb=xlrd.open_workbook(file_contents=raw,on_demand=True)
    out=[]
    # Treat all cell contents as data. Output only text header labels, explicit
    # metadata field definitions, and design-key aggregate counts.
    for sh in wb.sheets():
        a={"sheet":sh.name,"rows":sh.nrows,"cols":sh.ncols}
        if not sh.nrows:out.append(a);continue
        candidates=[]
        for i in range(min(12,sh.nrows)):
            v=[text(x) for x in sh.row_values(i)]
            names=[norm(z) for z in v]
            site=[j for j,z in enumerate(names) if z in ("site","sitecode","sitename","siteid","sitecode1")]
            sp=[j for j,z in enumerate(names) if z in ("species","speciescode","speciesname","taxon","taxonname","scientificname","speciesid","spp","sp","speciesfull")]
            tr=[j for j,z in enumerate(names) if z in ("treatment","trt","trtcode","treatmentcode","nutrienttreatment","fertilizer","fertiliser")]
            if site and (sp or tr):
                candidates.append((i,site,sp,tr))
        if candidates:
            i,site,sp,tr=candidates[0]
            headers=[text(x) for x in sh.row_values(i)]
            a["header_row"]=i+1;a["headers"]=headers
            j=site[0];keys={text(sh.cell_value(k,j)) for k in range(i+1,sh.nrows) if text(sh.cell_value(k,j))}
            a["n_distinct_site_strings"]=len(keys)
            a["exact_casefold_site_overlap_with_72"]=len({x.casefold() for x in keys}&prior)
            a["site_label_set"]=sorted(keys) if len(keys)<=100 else []
            if tr:
                counts={}
                for k in range(i+1,sh.nrows):
                    z=text(sh.cell_value(k,tr[0]))
                    counts[z]=counts.get(z,0)+1
                a["treatment_label_counts"]=counts if len(counts)<=50 else {"n_distinct":len(counts)}
            if sp:a["n_distinct_source_taxon_strings"]=len({text(sh.cell_value(k,sp[0])) for k in range(i+1,sh.nrows) if text(sh.cell_value(k,sp[0]))})
        elif re.search(r"meta|readme|codebook|variable|definition",sh.name,re.I):
            # Metadata may contain personal details; omit email/contact rows,
            # and keep only short textual definitions in first four columns.
            rows=[]
            for k in range(min(sh.nrows,160)):
                v=[text(sh.cell_value(k,j)) for j in range(min(4,sh.ncols))]
                if not any(v) or any("@" in z or re.search(r"contact|email|telephone",z,re.I) for z in v):continue
                if all(len(z)<=800 for z in v):rows.append(v)
            a["metadata_definitions"]=rows
        else:
            # No raw first-data-row values: restrict candidate header extraction
            # to rows mostly string labels and recognizable source concepts.
            for i in range(min(10,sh.nrows)):
                v=[text(z) for z in sh.row_values(i)]
                if any(re.search(r"\b(?:species|cover|treatment|plot|block|site|nitrogen|phosphorus|potassium)\b",z,re.I) for z in v) and all(not z or not re.fullmatch(r"[-+]?\d+(?:\.\d+)?",z) for z in v):
                    a.setdefault("header_candidates",[]).append({"row":i+1,"labels":v[:100]})
        out.append(a)
    wb.release_resources()
    return out
def prior_sites():
    b=get(PREV,10000)
    if hashlib.md5(b).hexdigest()!="4a82219fc2799b285c7fe4e56a229bdb" or sha(b)!="b69703ad3ebfe0924b40c0449ad1d96ce47eccfd6af68e15f8dba051d7799f20":raise ValueError("prior metadata hash")
    sites={r["site_code"].strip().casefold() for r in csv.DictReader(io.StringIO(b.decode("utf-8-sig")))}
    if len(sites)!=72:raise ValueError("prior 72 site count")
    return sites
def guard(f):
    try:return f()
    except urllib.error.HTTPError as e:return {"status":"ACCESS_HOLD","http_status":e.code}
    except Exception as e:return {"status":"SOURCE_OR_SCHEMA_HOLD","class":type(e).__name__,"reason":str(e)[:180]}
def dryad(prior):
    key=urllib.parse.quote("doi:"+DOI,safe="")
    root=json.loads(get(DRY+"/datasets/"+key))
    ident=root.get("identifier","")
    if DOI not in ident:raise ValueError("DOI mismatch")
    vs=json.loads(get(DRY+"/datasets/"+key+"/versions"))
    versions=list_embedded(vs,"stash:versions")
    if not versions:raise ValueError("version list missing")
    choices=[]
    for v in versions:
        href=link(v.get("_links",{}).get("stash:files"))
        if href:
            z=json.loads(get(urllib.parse.urljoin(DRY+"/",href)))
            files=list_embedded(z,"stash:files")
            names={f.get("path") for f in files}
            if set(EXPECTED)<=names:choices.append((v,files))
    if len(choices)!=1:raise ValueError("corrected file manifest not unique")
    v,files=choices[0]
    out={"status":"CORRECTED_MANIFEST_RETRIEVED","doi":ident,"version":{k:v.get(k) for k in ("versionNumber","id","publicationDate","versionStatus")},"files":[]}
    for f in files:
        n=f.get("path")
        if n not in EXPECTED:continue
        entry={k:f.get(k) for k in ("path","size","digest","digestType","mimeType")}
        h=link(f.get("_links",{}).get("stash:download"))
        def one():
            if not h:raise ValueError("official file download link absent")
            b=get(urllib.parse.urljoin(DRY+"/",h))
            d=f.get("digest");kind=str(f.get("digestType","")).lower().replace("-","")
            if d and kind in ("md5","sha256","sha1") and hashlib.new(kind,b).hexdigest()!=d:raise ValueError("provider checksum mismatch")
            q={"status":"BYTES_RETRIEVED","sha256":sha(b),"md5":hashlib.md5(b).hexdigest(),"size":len(b)}
            if n.endswith(".xls"):q["sheets"]=sheet_audit(b,prior)
            else:
                with zipfile.ZipFile(io.BytesIO(b)) as z:q["archive_members"]=[{"name":x.filename,"size":x.file_size} for x in z.infolist()][:200]
            return q
        entry.update(guard(one));out["files"].append(entry)
    return out
def zenodo(prior):
    r=json.loads(get("https://zenodo.org/api/records/3964661"))
    m=r.get("metadata",{});doi=m.get("doi",r.get("doi",""))
    if doi!=DOI:raise ValueError("Zenodo mirror DOI mismatch")
    fs=[f for f in r.get("files",[]) if f.get("key")=="NutNet_foliar_data.xls"]
    if len(fs)!=1 or fs[0].get("checksum")!="md5:"+ZMD5:raise ValueError("mirror file identity mismatch")
    f=fs[0];u=link(f.get("links",{}).get("self")) or f.get("links",{}).get("self")
    if not isinstance(u,str):raise ValueError("official mirror download link absent")
    b=get(u)
    if hashlib.md5(b).hexdigest()!=ZMD5:raise ValueError("mirror digest mismatch")
    return {"status":"MIRROR_BYTES_RETRIEVED_NOT_CORRECTED_VERSION_CERTIFIED","doi":doi,"file":f["key"],"md5":ZMD5,"sha256":sha(b),"size":len(b),"sheets":sheet_audit(b,prior)}
def run():
    p=guard(prior_sites)
    if not isinstance(p,set):return {"status":"PRIOR_METADATA_HOLD","reason":p}
    d=guard(lambda:dryad(p))
    # Compare mirror only when corrected bytes could not be acquired. No
    # assumption that different names indicate the same version.
    obtained=any(f.get("path")==EXPECTED[0] and f.get("status")=="BYTES_RETRIEVED" for f in d.get("files",[]))
    z={"status":"NOT_NEEDED"} if obtained else guard(lambda:zenodo(p))
    return {"status":"SOURCE_AUDIT_COMPLETE","dryad":d,"mirror":z,"prior_sites":len(p),"no_trait_or_cover_outcomes_opened":True,"effect_status":"NOT_ANALYZED"}
if __name__=="__main__":
    j=run();OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2,ensure_ascii=False)+"\n");print(json.dumps(j,ensure_ascii=False))
