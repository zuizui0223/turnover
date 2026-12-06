"""GIFT v3.1 retrieval functions carried from NutNet source-verified PR #84; public versioned API."""
import collections, concurrent.futures, datetime, hashlib, json, math, re
import urllib.request, urllib.parse
API="https://gift.uni-goettingen.de/api/extended/index3.1.php"
PAGE=10000
def require(ok,msg):
    if not ok:raise ValueError(msg)

def norm(s):
    return " ".join(str(s or "").replace("_"," ").casefold().strip().split())
def binomial(s):
    v=norm(s)
    return v if re.fullmatch(r"[a-z-]+ [a-z-]+",v) else None
def retrieve(kind,offset,**params):
    url=API+"?"+urllib.parse.urlencode({"query":kind,"startat":offset,"limit":PAGE,**params})
    req=urllib.request.Request(url,headers={"User-Agent":"turnover-NutNet-height-20261201","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=65) as r:
        raw=r.read(16000001)
    require(len(raw)<=16000000,"GIFT response exceeds page cap")
    j=json.loads(raw)
    require(isinstance(j,list) and len(j)<=PAGE,"GIFT response is not expected row list")
    return j,hashlib.sha256(raw).hexdigest()

def pages(kind,minimum,maximum,**params):
    # Public versioned API, bounded parallel chunks; no retry loops.
    out=[];digests=[];heads=set()
    for start in range(0,maximum,PAGE*3):
        offsets=list(range(start,min(start+3*PAGE,maximum),PAGE))
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            res=list(pool.map(lambda i:retrieve(kind,i,**params),offsets))
        stopped=False
        for offset,(rows,digest) in zip(offsets,res):
            if stopped:
                require(not rows,"nonempty GIFT page after terminal page")
                continue
            digests.append({"startat":offset,"n":len(rows),"sha256":digest})
            if rows:
                first=json.dumps(rows[0],sort_keys=True)
                require(first not in heads,"GIFT source repeats a page")
                heads.add(first);out.extend(rows)
            if len(rows)<PAGE:stopped=True
        if stopped:break
    else:raise ValueError("GIFT pagination did not terminate within source cap")
    require(len(out)>=minimum,"GIFT source unexpectedly incomplete")
    return out,digests

def trait_map(names):
    sp,sp_digest=pages("species",300000,600000)
    by_name=collections.defaultdict(set)
    all_ids=set()
    for r in sp:
        n=binomial(r.get("work_species"))
        i=str(r.get("work_ID") or "").strip()
        require(i,"GIFT accepted species has missing work ID")
        require(i not in all_ids,"GIFT species work ID repeated")
        all_ids.add(i)
        if n in names:by_name[n].add(i)
    ids={n:next(iter(v)) for n,v in by_name.items() if len(v)==1}
    tr,tr_digest=pages("traits",55000,150000,traitid="1.6.2",biasref=0,biasderiv=0)
    vals=collections.defaultdict(set);target=set(ids.values());invalid=0
    for r in tr:
        i=str(r.get("work_ID") or "").strip()
        if i not in target:continue
        try:z=float(r.get("trait_value"))
        except (ValueError,TypeError):invalid+=1;continue
        if math.isfinite(z) and z>0:vals[i].add(z)
        else:invalid+=1
    ht={n:next(iter(vals[i])) for n,i in ids.items() if len(vals[i])==1}
    info={"API":API,"trait_id":"1.6.2","unit":"m","aggregation":"GIFT maximum across contributing sources","biasref":0,"biasderiv":0,
          "retrieved_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"species_pages":sp_digest,"trait_pages":tr_digest,
          "accepted_species_rows":len(sp),"height_rows":len(tr),"target_original_binomials":len(names),
          "unique_exact_accepted_names":len(ids),"unambiguous_positive_heights":len(ht),
          "ambiguous_accepted_names":sum(len(v)>1 for v in by_name.values()),
          "target_work_ids_conflicting_height":sum(len(v)>1 for v in vals.values()),"target_invalid_numeric_rows":invalid,
          "live_versioned_not_immutable":True}
    return ht,info

