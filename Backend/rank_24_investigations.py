import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CAT_FILE = BASE / "data-science" / "data" / "processed" / "psi_24_catalog.json"
HAB_FILE = BASE / "data-science" / "data" / "processed" / "habitat_investigations_ranking.json"
OUT_JSON = BASE / "Frontend-Next" / "public" / "data" / "psi_24_ranked.json"
OUT_JS = BASE / "Frontend-Next" / "lib" / "data" / "investigationsData.js"

with open(CAT_FILE, encoding="utf-8") as f:
    catalog = json.load(f)

scores = {x["id"]: [] for x in catalog}
if HAB_FILE.exists():
    with open(HAB_FILE, encoding="utf-8") as f:
        hdata = json.load(f)
    for h in hdata.get("habitats", {}).values():
        for item in h.get("full_ranking", []):
            if item.get("id") in scores:
                scores[item["id"]].append(item.get("relevance_score", 0))

avg_scores = {k: round(sum(v)/len(v), 1) if v else 50.0 for k, v in scores.items()}

# Priority rules:
# 1. Tier: Core (Deep Data) > Secondary (Catalog & Modeling)
# 2. Avg relevance score across exploration habitats
# 3. Microgravity flight investigation > Ground investigation
def sort_key(x):
    is_core = 0 if "Core" in x.get("priority_tier", "") else 1
    score = avg_scores.get(x["id"], 50.0)
    is_microg = 0 if "Microgravity" in x.get("investigation_type", "") else 1
    return (is_core, -score, is_microg)

ranked = sorted(catalog, key=sort_key)

for i, item in enumerate(ranked):
    item["priority_rank"] = i + 1
    item["priority_score"] = avg_scores.get(item["id"], 50.0)

print(f"Total ranked: {len(ranked)}")
for item in ranked:
    print(f"Rank {item['priority_rank']:2d}: [{item['id']}] (Score: {item['priority_score']:5.1f}) - {item['priority_tier']} - {item['name'][:50]}")

# Write to Frontend JSON and JS
OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(ranked, f, indent=2, ensure_ascii=False)

OUT_JS.parent.mkdir(parents=True, exist_ok=True)
with open(OUT_JS, "w", encoding="utf-8") as f:
    f.write("// Catálogo oficial de las 24 investigaciones NASA PSI ordenadas de mayor a menor prioridad\n")
    f.write("export const rankedInvestigations = ")
    json.dump(ranked, f, indent=2, ensure_ascii=False)
    f.write(";\n")

print("Files generated successfully!")
