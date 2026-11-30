#!/usr/bin/env python3
"""Public source site identifier dictionary only; no biomass values."""
import collections,csv,hashlib,io,json,re,urllib.request
from pathlib import Path
import openpyxl
OUT=Path("results/npkd_site_identifier_dictionary_20261130.json")
def get(i,md5):
    r=urllib.request.Request(f"https://ndownloader.figshare.com/files/{i}",headers={"User-Agent":"turnover-site-identity/0.1"})
    with urllib.request.urlopen(r,timeout=35) as s:b=s.read(1000001)
    if hashlib.md5(b).hexdigest()!=md5:raise ValueError("pinned source MD5 mismatch")
    return b
raw=get(49849152,"f1a6d849505abaee45d7cbba567655c4").decode("utf-8-sig")
r=csv.DictReader(io.StringIO(raw,newline=""),dialect=csv.Sniffer().sniff(raw[:8192],delimiters=",;\t"))
keys=sorted({(str(x["site_code"]).strip(),str(x["site"]).strip()) for x in r})
b=openpyxl.load_workbook(io.BytesIO(get(51469223,"c5507bb26e05d1c244525ca9ad746cf8")),read_only=True,data_only=True)
group={}
for name in ("graminoids","forbs","legumes","woody"):
    rows=list(b[name].values);h=rows[0]
    keys_group=collections.Counter()
    for x in rows[1:]:
        for i,k in enumerate(h):
            if k=="site_code" and x[i] is not None and str(x[i]).strip():keys_group[str(x[i]).strip()]+=1
    group[name]=sorted(keys_group)
# Original published site labels only, not outcomes or plot IDs. This is a
# temporary source-key diagnostic, no source-record model or joins.
print(json.dumps({"total_site_code_to_site_labels":keys,"group_site_labels_by_sheet":group,"models_fit":0},ensure_ascii=False))
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps({"total_code_site_pairs":len(keys),"group_distinct_codes_by_sheet":{k:len(v) for k,v in group.items()},"models_fit":0,"raw_biomass_rows_exported":False},indent=2)+"\n")
