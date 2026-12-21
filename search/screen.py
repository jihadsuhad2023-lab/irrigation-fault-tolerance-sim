import json,re,csv,sys
p="/mnt/user-data/attachments/15d03943-3798-5c68-8de4-17ffdc7645d7/5a4fe1e8-Pasted_text.txt"
d=json.load(open(p)); rows=[]
def abst(w):
    ix=w.get("abstract_inverted_index")
    if not ix: return ""
    pos={}
    for t,ps in ix.items():
        for i in ps: pos[i]=t
    return " ".join(pos[i] for i in sorted(pos))
C={"A":r"irrigat","B":r"soil (moisture|water)|volumetric water|water content","S":r"sensor|probe",
   "C":r"fault|failure|malfunction|anomal|drift|stuck|faulty|outlier|spoof|calibrat","D":r"control|schedul|decision|automat",
   "E":r"redundan|fusion|consensus|reliabilit|voting|multi-sensor|multiple sensors","F":r"fao-56|fao 56|evapotranspiration|water balance|depletion"}
for w in d["results"]:
    t=(w.get("title") or ""); a=abst(w); txt=(t+" "+a).lower()
    f={k:bool(re.search(v,txt)) for k,v in C.items()}
    loc=(w.get("primary_location") or {}).get("source") or {}
    rows.append(dict(id=w["id"].split("/")[-1],year=w.get("publication_year"),type=w.get("type"),title=t,venue=loc.get("display_name"),doi=w.get("doi"),cited=w.get("cited_by_count"),has_abs=bool(a),score=sum(f[k] for k in "ABSCDEF"),**f,abstract=a))
json.dump(rows,open("rows.json","w"))
import collections
print("total",len(rows),"with abstract",sum(r["has_abs"] for r in rows))
print("score dist",sorted(collections.Counter(r["score"] for r in rows).items()))
core=[r for r in rows if r["A"] and r["B"] and r["S"] and r["C"]]
print("A&B&sensor&C (title/abstract):",len(core))
print("  +D:",len([r for r in core if r["D"]]),"  +E:",len([r for r in core if r["E"]]),"  +F:",len([r for r in core if r["F"]]),"  +D&E&F:",len([r for r in core if r["D"] and r["E"] and r["F"]]))
for r in sorted(core,key=lambda r:-r["score"])[:40]:
    print(r["id"],r["year"],r["score"],"|",r["title"][:105],"|",(r["venue"] or "")[:30])
