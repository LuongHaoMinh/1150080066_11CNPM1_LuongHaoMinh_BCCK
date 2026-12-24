"""Kiểm chứng DOI qua Crossref (siêu dữ liệu chính thức) và lấy abstract qua Semantic Scholar.
Chạy: python scripts/verify_refs.py DOI1 DOI2 ...   -> ghi data/survey/refs_verified.jsonl (bổ sung)."""
import json, sys, time, urllib.parse
from pathlib import Path
import requests
OUT = Path(__file__).resolve().parents[1] / "data" / "survey" / "refs_verified.jsonl"
UA = {"User-Agent": "nrdphish-course-project/1.0 (reference verification)"}

def crossref(doi):
    r = requests.get("https://api.crossref.org/works/" + urllib.parse.quote(doi), headers=UA, timeout=30)
    if r.status_code != 200:
        return None
    m = r.json()["message"]
    return {"doi": m.get("DOI"), "title": (m.get("title") or [""])[0],
            "authors": [f"{a.get('given','')} {a.get('family','')}".strip() for a in m.get("author", [])],
            "year": (m.get("published-print") or m.get("published-online") or m.get("issued") or {}).get("date-parts", [[None]])[0][0],
            "container": (m.get("container-title") or [""])[0], "volume": m.get("volume"), "issue": m.get("issue"),
            "page": m.get("page"), "article_number": m.get("article-number"), "type": m.get("type"), "publisher": m.get("publisher")}

def s2(doi):
    for _ in range(3):
        r = requests.get(f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}",
                         params={"fields": "abstract,citationCount,venue"}, headers=UA, timeout=30)
        if r.status_code == 429:
            time.sleep(5); continue
        return r.json() if r.status_code == 200 else {}
    return {}

if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    for doi in sys.argv[1:]:
        cr = crossref(doi)
        if cr is None:
            print(f"!! KHÔNG TỒN TẠI trên Crossref: {doi}"); continue
        ab = s2(doi)
        cr["abstract"] = ab.get("abstract"); cr["citations"] = ab.get("citationCount")
        with open(OUT, "a", encoding="utf-8") as f:
            f.write(json.dumps(cr, ensure_ascii=False) + "\n")
        print(f"OK {doi} | {cr['year']} | {cr['container'][:50]} | {cr['title'][:90]}")
        time.sleep(1.2)
