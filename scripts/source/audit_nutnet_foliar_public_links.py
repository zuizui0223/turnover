"""Bounded ordinary public file link check, corrected SHA only."""
import io, json, hashlib, urllib.request, urllib.error, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import audit_nutnet_foliar_factorial as base
OUT=base.ROOT/"results/nutnet_foliar_public_link_audit_20261206_v0_1.json"
PIN={
"0915f034e84279e3b411e83b6eabd631a458020790fd724728c38bd62b546852":("foliar_cover_updated_2.xls",1221120),
"0e1e01b6101b09a0af6d6e653224305d7245c5c8476bdc8f8d432346da839500":("NutNet1(1).zip",554438)}
URLS={
"dryad_public_318504":"https://datadryad.org/stash/downloads/file_stream/318504",
"dryad_public_318505":"https://datadryad.org/stash/downloads/file_stream/318505",
"zenodo_public_file":"https://zenodo.org/records/3964661/files/NutNet_foliar_data.xls?download=1"}
def inspect(item,prior):
    name,url=item
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"turnover-public-data/0.1","Accept-Encoding":"identity"})
        with urllib.request.urlopen(req,timeout=22) as r:b=r.read(4000001)
        if len(b)>4000000:raise ValueError("size cap")
        sha=hashlib.sha256(b).hexdigest();md5=hashlib.md5(b).hexdigest()
        out={"route":name,"sha256":sha,"md5":md5,"bytes":len(b),"status":"UNMATCHED_BYTES_HOLD"}
        if sha not in PIN:return out
        fn,size=PIN[sha]
        if len(b)!=size:raise ValueError("corrected size mismatch")
        out.update(status="CORRECTED_BYTES_VERIFIED",path=fn)
        if fn.endswith(".xls"):out["sheets"]=base.sheet_audit(b,prior)
        else:
            with zipfile.ZipFile(io.BytesIO(b)) as z:out["archive_members"]=[{"name":i.filename,"size":i.file_size} for i in z.infolist()][:200]
        return out
    except urllib.error.HTTPError as e:return {"route":name,"status":"ACCESS_HOLD","http_status":e.code}
    except Exception as e:return {"route":name,"status":"ACCESS_OR_SCHEMA_HOLD","class":type(e).__name__,"reason":str(e)[:160]}
def run():
    prior=base.prior_sites()
    with ThreadPoolExecutor(max_workers=3) as pool:result=list(pool.map(lambda x:inspect(x,prior),URLS.items()))
    return {"status":"PUBLIC_LINK_AUDIT_COMPLETE","routes":result,"prior_sites":len(prior),"effect_status":"NOT_ANALYZED"}
if __name__=="__main__":
    j=run();OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2)+"\n");print(json.dumps(j))
