#!/usr/bin/env python3
"""Save stage's course lists for the courses in catalog.json to courses.json, so the gallery can show each course's
modules, every article's title and which articles still have no sim.
usage: stage_courses.py <article-sims dir>      (reads https://stage.fermi.ai/api/study/subjects/<course>)"""
import json, sys, urllib.request
from pathlib import Path

OUT = Path(sys.argv[1])
cat = json.load(open(OUT / "catalog.json"))
slugs = {r["course"] for r in cat["sims"] if r.get("tree") == "course" and r.get("course", "").startswith(("hs-", "ug-", "grad-"))}
# every high-school and undergraduate course on stage, with or without a sim yet, so the totals are the whole curriculum
req = urllib.request.Request("https://stage.fermi.ai/api/study/subjects", headers={"User-Agent": "fermi-sims-gallery (internal)"})
slugs |= {c["slug"] for c in json.load(urllib.request.urlopen(req, timeout=30)) if str(c.get("slug", "")).startswith(("hs-", "ug-"))}
slugs = sorted(slugs)
courses = {}
for slug in slugs:
    req = urllib.request.Request(f"https://stage.fermi.ai/api/study/subjects/{slug}", headers={"User-Agent": "fermi-sims-gallery (internal)"})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    mods = []
    for m in d["modules"]:
        arts = [{"no": c["no"], "article": c["slug"].split("--", 1)[1], "title": c["title"]} for t in m["topics"] for c in t["concepts"]]
        mods.append({"no": m["no"], "name": m["name"], "articles": arts})
    courses[slug] = {"name": d["name"], "full_name": d.get("full_name") or d["name"], "levels": d.get("levels") or [], "modules": mods}
    print(f"{slug}: {sum(len(m['articles']) for m in mods)} articles")
(OUT / "courses.json").write_text(json.dumps(courses, indent=1, ensure_ascii=False) + "\n")
