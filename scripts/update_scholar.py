import json
import os
import sys
import datetime
import urllib.request
import urllib.parse
from pathlib import Path

SCHOLAR_ID = "HGBJ7qkAAAAJ"
OUT = Path(__file__).resolve().parent.parent / "data" / "scholar.json"

api_key = os.environ.get("SERPAPI_KEY")
if not api_key:
    print("SERPAPI_KEY not set. Keeping previous data.")
    sys.exit(0)

params = urllib.parse.urlencode({
    "engine": "google_scholar_author",
    "author_id": SCHOLAR_ID,
    "hl": "en",
    "api_key": api_key,
})

try:
    with urllib.request.urlopen(f"https://serpapi.com/search.json?{params}", timeout=60) as r:
        res = json.load(r)
except Exception as e:
    print(f"Cannot obtain data from SerpApi: {e}")
    print("Keeping previous data.")
    sys.exit(0)

if "error" in res:
    print(f"SerpApi error: {res['error']}")
    print("Keeping previous data.")
    sys.exit(0)

cited = res.get("cited_by", {})

def metric(name):
    for row in cited.get("table", []):
        if name in row:
            return row[name].get("all", 0)
    return 0

per_year = [
    {"year": int(g["year"]), "citations": int(g["citations"])}
    for g in cited.get("graph", [])
]

if not per_year:
    print("Empty response. Keeping previous data.")
    sys.exit(0)

data = {
    "total_citations": metric("citations"),
    "h_index": metric("h_index"),
    "i10_index": metric("i10_index"),
    "per_year": per_year,
    "updated": datetime.date.today().isoformat(),
    "profile_url": f"https://scholar.google.com/citations?user={SCHOLAR_ID}",
}

OUT.write_text(json.dumps(data, indent=2))
print(f"Updated data: {data['total_citations']} total citations.")
