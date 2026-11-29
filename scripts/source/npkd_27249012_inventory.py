#!/usr/bin/env python3
"""NPK-D original first-party Figshare source inventory; no outcome models."""
import urllib.request,urllib.error,json,csv,io,hashlib,collections,re,zipfile
from pathlib import Path
import openpyxl
ID=27249012
OUT=Path("results/npkd_27249012_source_inventory_v0_1.json")
def get(url,cap=30_000_000):
    req=urllib.request.Request(url,headers={"User-Agent":"turnover-npkd-source/0.1"})
    with urllib.request.urlopen(req,timeout=30) as r:
        x=r.read(cap+1)
    if len(x)>cap:raise ValueError("original file size cap exceeded")
    return x
def summarize_rows(rows):
    if not rows:return {"empty":True}
    h=[str(x or "") for x in rows[0]]
    # Only source treatment and group categorical domains, never numeric biomass.
    domains={}
    for i,k in enumerate(h):
        if re.search(r"treat|drought|fert|nutr|block|functional|group|guild|year|site",k,re.I):
            v=[str(r[i]) for r in rows[1:] if i<len(r) and r[i] is not None and str(r[i])!=""]
            distinct=sorted(set(v))
            domains[k]={"unique":len(distinct),"nonempty":len(v),"labels":distinct if len(distinct)<=12 else None}
    return {"rows_excluding_header":len(rows)-1,"header":h,"key_candidate_domains":domains}
def inspect(name,data):
    n=name.lower()
    if n.endswith((".csv",".tsv",".txt")):
        src=data.decode("utf-8-sig")
        try:d=csv.Sniffer().sniff(src[:8192],delimiters=",;\t")
        except csv.Error:d=csv.excel
        return summarize_rows(list(csv.reader(io.StringIO(src,newline=""),d)))
    if n.endswith(".xlsx"):
        b=openpyxl.load_workbook(io.BytesIO(data),read_only=True,data_only=True)
        return {"sheets":[{"name":s.title,**summarize_rows(list(s.values))} for s in b.worksheets]}
    if n.endswith(".r"):
        lines=data.decode("utf-8-sig",errors="replace").splitlines()
        hits=[]
        for i,l in enumerate(lines,1):
            if re.search(r"read\.|read_csv|read_excel|graminoid|forb|legume|block|treatment|aridity|pivot_wider",l,re.I):
                hits.append({"line":i,"code":l.strip()[:220]})
        return {"lines":len(lines),"method_references":hits[:85]}
    if n.endswith((".zip",)):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            return {"members":[{"name":x.filename,"bytes":x.file_size} for x in z.infolist()][:100]}
    return {"uninspected_format":True}
def main():
    out={"status":"SOURCE_HOLD","article_id":ID,"models_fit":0,"source_rows_exported":False}
    try:
        j=json.loads(get(f"https://api.figshare.com/v2/articles/{ID}",500000))
        if j["id"]!=ID:raise ValueError("article identity mismatch")
        out.update({"title":j["title"],"version":j["version"],"doi":j["doi"],"license":j.get("license",{}).get("name"),"files":[]})
        for f in j["files"]:
            record={k:f.get(k) for k in ("name","id","size","computed_md5","supplied_md5","downloadUrl")}
            try:
                raw=get(f"https://ndownloader.figshare.com/files/{int(f['id'])}")
                md=hashlib.md5(raw).hexdigest()
                if md!=f["computed_md5"] or len(raw)!=f["size"]:raise ValueError("original MD5/size mismatch")
                record["md5_verified"]=True;record["schema"]=inspect(f["name"],raw)
            except Exception as exc:
                record["failure_class"]=type(exc).__name__
                record["http_status"]=getattr(exc,"code",None)
                record["reason"]=str(exc)[:140] if isinstance(exc,ValueError) else None
            out["files"].append(record)
        out["status"]="SOURCE_MANIFEST_AND_AVAILABLE_SCHEMAS" 
    except Exception as exc:
        out["failure_class"]=type(exc).__name__;out["http_status"]=getattr(exc,"code",None)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(out,ensure_ascii=False))
if __name__=="__main__":main()
