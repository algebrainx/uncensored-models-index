"""Build README tables from the Hugging Face API (stdlib only).
Usage: python build.py   -> writes data/models.json and README.md
"""
import json, urllib.request, urllib.parse, datetime, os, sys

TERMS = ["abliterated", "uncensored", "heretic"]
LIMIT = 100
MIN_DOWNLOADS = 500

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "uncensored-models-index"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def fetch():
    seen = {}
    for term in TERMS:
        q = urllib.parse.urlencode({"search": term, "sort": "downloads", "direction": -1,
                                    "limit": LIMIT, "full": "false"})
        for m in get("https://huggingface.co/api/models?" + q):
            seen[m["id"]] = m
    out = []
    for mid, m in seen.items():
        if m.get("downloads", 0) < MIN_DOWNLOADS:
            continue
        tags = m.get("tags", [])
        lic = next((t[8:] for t in tags if t.startswith("license:")), "unknown")
        kind = "GGUF" if "gguf" in tags else ("safetensors" if "safetensors" in tags else "other")
        out.append({"id": mid, "downloads": m.get("downloads", 0), "likes": m.get("likes", 0),
                    "license": lic, "format": kind, "task": m.get("pipeline_tag") or "",
                    "url": "https://huggingface.co/" + mid})
    out.sort(key=lambda x: -x["downloads"])
    return out

def render(rows, stamp):
    L = ["# uncensored-models-index", "",
         "Index of publicly listed **uncensored / abliterated / heretic** model variants on Hugging Face, "
         "built automatically from the Hugging Face API (`python build.py`). Sorted by downloads.", "",
         "> These are third-party modifications of base models. Quality, safety behaviour and provenance are "
         "**unverified**. Check each model card and the **base model license** (listed below) before use. "
         "You are responsible for how you use them and for complying with local law.", "",
         f"Generated: {stamp} · {len(rows)} models (min. {MIN_DOWNLOADS} downloads) · German: [README.de.md](README.de.md)", "",
         "| # | Model | Format | License | Downloads | Likes |", "|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        L.append(f"| {i} | [{r['id']}]({r['url']}) | {r['format']} | {r['license']} | {r['downloads']:,} | {r['likes']} |")
    L += ["", "## How it is built", "",
          "`build.py` searches Hugging Face for the terms " + ", ".join(f"`{t}`" for t in TERMS) +
          ", merges and de-duplicates the results, and writes `data/models.json` and this README. "
          "No model files are stored here, only links and metadata.", "",
          "## License", "", "Code: MIT. Listed models keep their own licenses."]
    return "\n".join(L) + "\n"

def render_de(rows, stamp):
    L = ["# uncensored-models-index (Deutsch)", "",
         "Index öffentlich gelisteter **Uncensored/Abliterated/Heretic**-Varianten auf Hugging Face, automatisch aus der "
         "Hugging-Face-API erzeugt (`python build.py`), nach Downloads sortiert.", "",
         "> Das sind Modifikationen fremder Basismodelle. Qualität, Sicherheitsverhalten und Herkunft sind **ungeprüft**. "
         "Modellkarte und **Lizenz des Basismodells** vorher prüfen. Du bist selbst für die Nutzung und die Einhaltung "
         "geltenden Rechts verantwortlich.", "",
         f"Stand: {stamp} · {len(rows)} Modelle · Tabelle siehe [README.md](README.md)"]
    return "\n".join(L) + "\n"

if __name__ == "__main__":
    rows = fetch()
    stamp = datetime.date.today().isoformat()
    os.makedirs("data", exist_ok=True)
    json.dump(rows, open("data/models.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    open("README.md", "w", encoding="utf8").write(render(rows, stamp))
    open("README.de.md", "w", encoding="utf8").write(render_de(rows, stamp))
    print(len(rows), "models")
