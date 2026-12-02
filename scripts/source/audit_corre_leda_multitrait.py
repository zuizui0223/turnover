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
    pinned={"height":"cbf5e761390d78a843512dfc1139acfc1154d46d6c1995a827354840a9f78a92","sla":"d44bbbb91212610b885453dbd885431d0cf6ee0026c31ea33ca7077df2ac98d1","seed_mass":"34aa12c333fc1ba6de2e560a495ac5d693aa0722a09ecf68418ad94ac1c19cef"}
    if digest(data)!=pinned[k]:raise ValueError("file hash differs from initial audit")
    if data.lstrip().startswith(b"<"):raise ValueError("received HTML instead of data")
    try:s=data.decode("utf-8-sig");encoding="utf-8-sig"
    except UnicodeDecodeError:s=data.decode("cp1252");encoding="cp1252"
    lines=s.splitlines()
    headers=[];formats=[]
    for i,line in enumerate(lines[:30]):
        if re.search(r"\bSELECT\b|\bFROM\b",line,re.I):
            # SQL is metadata, not observations. Retain only the projected aliases.
            aliases=re.findall(r'\w+\s+"([^"]+)"',line.split(" FROM ")[0],re.I)
            if aliases:headers.append({"line":i+1,"kind":"SQL_projection","fields":aliases[:60]})
            continue
        for sep in ("\t",";", "|"):
            fields=next(csv.reader([line],delimiter=sep))
            f=[x.strip().strip('"').strip() for x in fields]
            if len(f)<4:continue
            lc=[x.casefold() for x in f]
            if any(re.fullmatch(r"(?:sbs name|species(?: name)?|taxon(?: name)?|scientific.name)",x) for x in lc) and any(re.search(r"reference|trait|value|mean|unit|method",x) for x in lc):
                headers.append({"line":i+1,"kind":"literal_header","delimiter":repr(sep),"fields":f})
            if i<12:
                # report shape only, not any observation values.
                formats.append({"line":i+1,"delimiter":repr(sep),"n_fields":len(f),"n_nonempty":sum(bool(x) for x in f)})
    # No values interpreted; count species matching a binomial prefix of taxon
    # fields only, report whether full names extend binomial and contain rank.
    target={t.casefold() for v in TARGETS.values() for t in v}
    counts={};candidates={}
    for sep in ("\t",";","|"):
        by= {}
        for i,line in enumerate(lines):
            if i<2:continue
            row=next(csv.reader([line],delimiter=sep))
            if len(row)<4:continue
            for c,x in enumerate(row[:3]):
                v=" ".join(x.strip().strip('"').split());p=" ".join(v.split()[:2]).casefold()
                if p not in target:continue
                by.setdefault(c,{}).setdefault(p,set()).add(v)
        if by:
            candidates[repr(sep)]={str(c):{p:sorted(v) for p,v in a.items()} for c,a in by.items()}
    return {"status":"FILE_BYTES_RETRIEVED","url":final,"sha256":digest(data),"bytes":len(data),"encoding":encoding,"n_lines":len(lines),
            "schema_headers":headers,"leading_line_shapes":formats,"target_name_candidates_by_delimiter_column":candidates,"value_schema_qualified":False}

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
