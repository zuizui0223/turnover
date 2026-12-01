"""Public source-only archive acquisition. No numerical outcome rows are exported/read."""
import hashlib, io, json, pathlib, re, tempfile, zipfile, csv
from playwright.sync_api import sync_playwright
from openpyxl import load_workbook

SOURCES = [
    ("species_1991_2000", "https://www.era.rothamsted.ac.uk/dataset/rpg5/01-OAPGspecies9100", "10.23637/rpg5-species_1991-2000-01"),
    ("yields_1965_2018", "https://www.era.rothamsted.ac.uk/dataset/rpg5/01-OAyieldsperiod3", "10.23637/rpg5-yields1965-2018-01"),
    ("yields_1965_2024_v2", "https://www.era.rothamsted.ac.uk/dataset/rpg5/02-PGYields19652024", "10.23637/rpg5-PGYields19652024-2"),
    ("plot_timeline", "https://www.era.rothamsted.ac.uk/dataset/rpg5/01-PGplottime", "10.23637/rpg5-PGtimeline-1856-2025-01"),
    ("soil_ph", "https://www.era.rothamsted.ac.uk/dataset/rpg5/01-PGsoilpH", "10.23637/rpg5-PGsoilpH-1876-2023-01"),
]
MAX = 80 * 1024 * 1024

def inspect_xlsx(data):
    book=load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    # First row only; omit numeric values and non-string cells.
    out = {}
    for sheet in book:
        row = next(sheet.iter_rows(min_row=1,max_row=1,values_only=True), ())
        out[sheet.title] = {"first_row_string_labels": [x[:150] for x in row if isinstance(x,str)], "n_columns":sheet.max_column}
    book.close()
    return out

def inspect(data):
    if not zipfile.is_zipfile(io.BytesIO(data)):
        raise ValueError("not a ZIP/XLSX public archive")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if sum(i.file_size for i in z.infolist()) > 3*MAX:
            raise ValueError("archive decompression limit")
        names=z.namelist()
        out={"members":names, "schemas":{}}
        if "[Content_Types].xml" in names:
            out["schemas"]["xlsx"]=inspect_xlsx(data)
            return out
        for n in names:
            if n.lower().endswith("datapackage.json"):
                meta=json.loads(z.read(n))
                out["schemas"][n]=[{"name":r.get("name"),"path":r.get("path"),"fields":[{"name":f.get("name"),"type":f.get("type")} for f in r.get("schema",{}).get("fields",[])]} for r in meta.get("resources",[])]
            elif n.lower().endswith(".xlsx"):
                out["schemas"][n]=inspect_xlsx(z.read(n))
            elif n.lower().endswith(".csv"):
                with z.open(n) as f:
                    out["schemas"][n]=next(csv.reader(io.TextIOWrapper(f,encoding="utf-8-sig",errors="replace")),[])
        return out

def acquire(page, url, doi, directory):
    page.goto(url,wait_until="domcontentloaded",timeout=30000)
    body=page.locator("body").inner_text(timeout=10000)
    if doi.lower() not in body.lower() or "Creative Commons Attribution" not in body:
        raise ValueError("official DOI/licence identity unavailable")
    # Normal publicly displayed control, not a guessed path or bypass.
    control=page.get_by_role("button",name=re.compile("^Download Data$",re.I)).first
    if not control.count():
        control=page.get_by_role("link",name=re.compile("^Download Data$",re.I)).first
    if not control.count():
        raise ValueError("download control unavailable")
    download=None
    try:
        with page.expect_download(timeout=7000) as event:
            control.click(timeout=5000)
        download=event.value
    except Exception:
        # The first control may open the public download modal. Only visible
        # explicit Download links/buttons are eligible; no login/consent bypass.
        dialog=page.locator(".modal:visible, [role=dialog]:visible").first
        if not dialog.count():
            raise ValueError("no public download event or visible modal")
        if dialog.locator("input[type=email],input[type=password],input[type=checkbox],input[required]").count():
            raise ValueError("additional input/consent required; HOLD")
        candidates=dialog.get_by_role("link",name=re.compile("download",re.I))
        if not candidates.count():
            candidates=dialog.get_by_role("button",name=re.compile("^Download(?: Data| File)?$",re.I))
        if candidates.count()!=1:
            raise ValueError("public download modal ambiguous; HOLD")
        with page.expect_download(timeout=15000) as event:
            candidates.first.click(timeout=5000)
        download=event.value
    path=pathlib.Path(directory)/"archive"
    download.save_as(str(path))
    if path.stat().st_size>MAX: raise ValueError("archive size limit")
    data=path.read_bytes()
    return {"status":"ARCHIVE_SCHEMA_RETRIEVED","bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"schema":inspect(data)}

def main():
    results={}
    with tempfile.TemporaryDirectory() as directory, sync_playwright() as p:
        browser=p.chromium.launch()
        for key,url,doi in SOURCES:
            page=browser.new_page(accept_downloads=True)
            try:
                results[key]={"url":url,"doi":doi,**acquire(page,url,doi,directory)}
            except Exception as exc:
                results[key]={"url":url,"doi":doi,"status":"ACCESS_OR_SCHEMA_HOLD","error":str(exc)[:500]}
            finally:
                page.close()
        browser.close()
    out={"scope":"source schema only","effect_status":"NOT_ANALYZED","physical_join_status":"HOLD_PENDING_KEY_AUDIT","sources":results}
    pathlib.Path("parkgrass_source_gate.json").write_text(json.dumps(out,indent=2,ensure_ascii=False))
    print(json.dumps({k:v["status"] for k,v in results.items()}))
if __name__=="__main__":
    main()
