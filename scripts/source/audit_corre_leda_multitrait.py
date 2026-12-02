"""Bounded public metadata/schema gate: no trait measurements or target outcomes exported."""
import csv,hashlib,io,json,re,urllib.request,urllib.error,xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"results/corre_leda_multitrait_source_gate_20261202_v0_1.json"
BASE="https://pasta.lternet.edu/package"
DOI="10.6073/pasta/a33c9be2bd819d6b1a2c52663d561158"
LEDA="https://uol.de/f/5/inst/biologie/ag/landeco/download/LEDA/Data_files/"
FILES={"height":"canopy_height.txt","sla":"SLA_und_geo_neu2.txt","seed_mass":"seed_mass.txt"}
TARGETS={"divresource":["Arrhenatherum elatius","Centaurea jacea","Anthoxanthum odoratum","Plantago lanceolata","Dactylis glomerata","Knautia arvensis","Lolium perenne","Prunella vulgaris"],
"biocon":["Agropyron repens","Bromus inermis","Koeleria cristata","Poa pratensis","Andropogon gerardi","Bouteloua gracilis","Schizachyrium scoparium","Sorghastrum nutans","Amorpha canescens","Lespedeza capitata","Lupinus perennis","Petalostemum villosum","Achillea millefolium","Anemone cylindrica","Asclepias tuberosa","Solidago rigida"]}

def get(url,cap=12000000):
    req=urllib.request.Request(url,headers={"User-Agent":"turnover-reference-traits-source-gate/0.1","Accept":"*/*"})
    with urllib.request.urlopen(req,timeout=30) as r:
        data=r.read(cap+1);final=r.geturl()
    if len(data)>cap:raise ValueError("size cap")
    return data,final
def digest(data):return hashlib.sha256(data).hexdigest()
def txt(e):return " ".join(" ".join(e.itertext()).split()) if e is not None else ""
def corre():
    a,final=get(BASE+"/metadata/eml/edi/1533/3")
    root=ET.fromstring(a)
    for e in root.iter():e.tag=e.tag.split("}")[-1]
    if root.get("packageId")!="edi.1533.3":raise ValueError("EML package ID mismatch")
    b,_=get(BASE+"/doi/eml/edi/1533/3",10000)
    if DOI not in b.decode():raise ValueError("DOI mismatch")
    out=[]
    for table in root.findall(".//dataTable"):
        attrs=[]
        for x in table.findall("./attributeList/attribute"):
            attrs.append({"name":x.findtext("attributeName"),"definition":txt(x.find("attributeDefinition"))[:350],
                "unit":txt(x.find(".//unit")),"missing_codes":[txt(y) for y in x.findall("./missingValueCode/code")]})
        out.append({"entity_name":table.findtext("entityName"),"description":txt(table.find("entityDescription"))[:1000],
                    "object":table.findtext("./physical/objectName"),"url":table.findtext("./physical/distribution/online/url"),
                    "record_count":table.findtext("numberOfRecords"),"attributes":attrs})
    if len(out)<3:raise ValueError("expected source data tables absent")
    return {"status":"EML_SCHEMA_RETRIEVED","doi":DOI,"metadata_sha256":digest(a),"metadata_final_url":final,
            "intellectual_rights":txt(root.find(".//intellectualRights"))[:4000],"entities":out}

def leda(k):
    data,final=get(LEDA+FILES[k],5000000)
    if data.lstrip().startswith(b"<"):raise ValueError("received HTML instead of data")
    try:s=data.decode("utf-8-sig");encoding="utf-8-sig"
    except UnicodeDecodeError:s=data.decode("cp1252");encoding="cp1252"
    lines=s.splitlines()
    # Inspect only header candidates whose fields have schema-like text; never
    # print data rows. Header row must have both taxon and reference/trait fields.
    headers=[]
    for i,line in enumerate(lines[:35]):
        for sep in ("\t",";"):
            fields=next(csv.reader([line],delimiter=sep))
            f=[x.strip() for x in fields]
            if len(f)<4:continue
            lc=[x.casefold() for x in f]
            if any(re.search(r"species|taxon|taxonomic|scientific.name",x) for x in lc) and any(re.search(r"reference|trait|value|mean|unit|method",x) for x in lc):
                if sum(bool(re.search(r"\d",x)) for x in f)>len(f)/3:continue
                # prevent exporting any actual species records
                if any(any(t.casefold()==x.casefold() for t in TARGETS["divresource"]+TARGETS["biocon"]) for x in f):continue
                headers.append({"line":i+1,"delimiter":"tab" if sep=="\t" else "semicolon","fields":f})
    # count exact target binomial as entire tab field, not a value-based cohort.
    targets={p:{t.casefold():0 for t in names} for p,names in TARGETS.items()}
    for row in csv.reader(io.StringIO(s),delimiter="\t"):
        seen={x.strip().casefold() for x in row}
        for d in targets.values():
            for t in seen.intersection(d):d[t]+=1
    return {"status":"FILE_BYTES_RETRIEVED","url":final,"sha256":digest(data),"bytes":len(data),"encoding":encoding,"n_lines":len(lines),
            "header_candidates":headers,"exact_tab_field_target_support":{p:{"n_targets":len(d),"n_exact_matches":sum(v>0 for v in d.values()),"n_matches_by_target":d} for p,d in targets.items()},
            "value_schema_qualified":False}
def guard(fn):
    try:return fn()
    except urllib.error.HTTPError as e:return {"status":"ACCESS_HOLD","http_status":e.code}
    except Exception as e:return {"status":"ACCESS_OR_SCHEMA_HOLD","failure_class":type(e).__name__,"reason":str(e)[:200]}
def run():
    with ThreadPoolExecutor(max_workers=4) as p:
        a=p.submit(guard,corre);b={k:p.submit(guard,lambda k=k:leda(k)) for k in FILES}
        return {"status":"SOURCE_METADATA_AUDIT_COMPLETE","CoRRE":a.result(),"LEDA":{k:v.result() for k,v in b.items()},
                "trait_or_biomass_effects_fitted":False,"raw_measurement_rows_exported":False,"source_admission":"PENDING_EXACT_SCHEMA_AND_LICENSE"}
if __name__=="__main__":
    j=run();OUT.parent.mkdir(parents=True,exist_ok=True);OUT.write_text(json.dumps(j,indent=2,ensure_ascii=False)+"\n");print(json.dumps(j,ensure_ascii=False))
