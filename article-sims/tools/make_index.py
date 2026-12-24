#!/usr/bin/env python3
"""Finish article-sims/: thumbs into the catalog and meta files, then index.html, the one internal page for every article sim.
The page: an overview (every course's coverage in one table, the newest builds), and one view per course (its modules in
stage's order, a small card per sim, the articles still without one). A sidebar switches course; search spans every sim.
Data comes from catalog.json and courses.json (tools/stage_courses.py), embedded in the page; no server.
usage: make_index.py <article-sims dir>"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path(sys.argv[1])
cat = json.load(open(OUT / "catalog.json"))
for r in cat["sims"]:
    d = OUT / r["path"]
    for t in ("thumb.jpg", "thumb.png"):
        if (d / t).exists() and not r.get("variant"):
            r["thumb"] = f"{r['path']}/{t}"
    if r.get("shared_with"):
        own = r["file"].rsplit("/", 1)[0]
        for t in ("thumb.jpg", "thumb.png"):
            if (OUT / own / t).exists():
                r["thumb"] = f"{own}/{t}"
    if (d / "meta.json").exists() and not r.get("variant"):
        (d / "meta.json").write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n")
json.dump(cat, open(OUT / "catalog.json", "w"), indent=1, ensure_ascii=False)
courses = json.load(open(OUT / "courses.json")) if (OUT / "courses.json").exists() else {}

LEVELS = [("high-school", "High school"), ("undergraduate", "Undergraduate"), ("graduate", "Graduate"), ("wiki", "Wiki articles")]
SOURCES = {"farm-stage-12dec": "farm", "farm-new-pipeline-12dec": "builder", "quantsim-polished-10dec": "polished",
           "wiki-golden-nov": "wiki", "davinci-lab-demo-6dec": "davinci", "maths-pilot-23dec": "maths"}
SHORT = {"farm": "Farm", "builder": "Builder", "polished": "Polished", "wiki": "Wiki", "davinci": "Da Vinci", "other": "Other"}
SOURCE_LABEL = {"farm": "Farm", "builder": "Sim builder (12 Dec)", "polished": "QuantSim polished", "wiki": "Wiki golden",
                "davinci": "Da Vinci demo", "other": "Other"}
# the maths page's own labels; the physics blob keeps SHORT / SOURCE_LABEL exactly as they were
MATH_SHORT = {"maths": "Maths pilot", **SHORT}
MATH_LABEL = {"maths": "Maths pilot (sim builder, 23 Dec)", **SOURCE_LABEL}
GRADE = {"bar": "bar", "A": "A", "A-": "A−", "B+": "B+", "B": "B", "B-": "B−", "farm": ""}
NICE = {"quantsim-classical-mechanics": "QuantSim Classical Mechanics", "electromagnetism": "Electromagnetism (wiki)",
        "mechanics": "Mechanics (wiki)", "quantum-mechanics": "Quantum Mechanics (wiki)"}
LEVEL_TAG = {"HS": "HS", "UGI": "UG", "UGA": "UG adv", "GRAD": "Grad"}


def num(n):
    return [int(x) for x in str(n).split(".") if x.isdigit()]


def title_of(r):
    if r.get("article_title"):
        return r["article_title"]
    for m in courses.get(r.get("course"), {}).get("modules", []):
        for a in m["articles"]:
            if a["article"] == r["article"]:
                return a["title"]
    return r["article"].replace("-", " ").capitalize()


def sim(r, order):
    note = ("Same sim as " + r["shared_with"].upper()) if r.get("shared_with") else ("Alternative version" if r.get("variant") else "")
    if r.get("second_sim"):
        note = "Second sim for this article"
    if r.get("article_match") == "probable":
        note = (note + "; " if note else "") + "article match not confirmed"
    at = title_of(r)
    return {"t": r.get("title") or at, "a": at, "n": r["number"], "lv": LEVEL_TAG.get(r["level"], r["level"]),
            "s": SOURCES.get(r["set"], "other"), "g": GRADE.get(r.get("quality"), r.get("quality") or ""),
            "f": r["file"], "th": r.get("thumb", ""), "u": r.get("stage_url", ""), "x": note, "o": order}


def build_levels(cat, courses, LEVELS, every_course=None):
    """The page's levels -> courses -> modules -> sims from one catalogue; every_course: list every course in `courses`
    (the maths catalogue), not only stage's hs-/ug- ones."""
    groups = defaultdict(lambda: defaultdict(list))
    for i, r in enumerate(cat["sims"]):
        top, folder = r["path"].split("/")[:2]
        groups[top][folder].append((i, r))

    levels = []
    for top, lname in LEVELS:
        if top not in groups and top not in ("high-school", "undergraduate"):
            continue
        cl = []
        for folder in sorted(groups[top], key=lambda f: (list(courses).index(f) if every_course and f in courses else 0, f)):
            rows = groups[top][folder]
            slug = rows[0][1].get("course") or rows[0][1].get("domain") or folder
            info = courses.get(slug)
            bymod, names = defaultdict(list), {}
            for i, r in rows:
                no = int(r.get("module_no") or 0)
                bymod[no].append(sim(r, i)); names.setdefault(no, r.get("module") or "")
            plan = [(m["no"], m["name"], m["articles"]) for m in info["modules"]] if info else [(no, names[no], None) for no in sorted(bymod)]
            mods, total, done = [], 0, 0
            for no, mname, arts in plan:
                sims = sorted(bymod.get(no, []), key=lambda s: (num(s["n"]), s["lv"]))
                built = {r["article"] for _, r in rows if int(r.get("module_no") or 0) == no}
                missing = [{"n": a["no"], "t": a["title"]} for a in (arts or []) if a["article"] not in built]
                if arts:
                    total += len(arts); done += len(arts) - len(missing)
                if sims or missing:
                    mods.append({"no": no, "name": mname, "sims": sims, "missing": missing})
            cl.append({"id": f"{top}/{folder}", "name": info["name"] if info else NICE.get(folder, folder.replace("-", " ").capitalize()),
                       "full": info["full_name"] if info else NICE.get(folder, folder.replace("-", " ").capitalize()),
                       "stage": info.get("url", f"https://stage.fermi.ai/study/{slug}") if info else "", "total": total if info else 0,
                       "done": done, "count": len(rows), "src": dict(Counter(SOURCES.get(r["set"], "other") for _, r in rows)),
                       "modules": mods})
        # courses on stage with no sim yet: listed with every article still to build, so the totals cover the whole curriculum
        pre = "" if every_course else {"high-school": "hs-", "undergraduate": "ug-"}.get(top)
        have = set(groups[top]) if every_course else {c["stage"].rsplit("/", 1)[-1] for c in cl if c.get("stage")}
        for slug in (list(courses) if every_course else sorted(courses)):
            if (pre is None or (not every_course and not pre)) or not slug.startswith(pre) or slug in have:
                continue
            info = courses[slug]
            mods = [{"no": m["no"], "name": m["name"], "sims": [], "missing": [{"n": a["no"], "t": a["title"]} for a in m["articles"]]}
                    for m in info["modules"] if m["articles"]]
            tot = sum(len(m["missing"]) for m in mods)
            if tot:
                cl.append({"id": f"{top}/{slug.split('-', 1)[1] if not every_course else slug}", "name": info["name"], "full": info["full_name"],
                           "stage": info.get("url", f"https://stage.fermi.ai/study/{slug}"), "total": tot, "done": 0, "count": 0, "src": {},
                           "modules": mods})
        levels.append({"key": top, "name": lname, "courses": cl})
    return levels


levels = build_levels(cat, courses, LEVELS)
data = {"levels": levels, "labels": SOURCE_LABEL, "short": SHORT,
        "count": sum(1 for r in cat["sims"] if not r.get("shared_with")),
        "farm": sum(1 for r in cat["sims"] if r["set"] == "farm-stage-12dec")}
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

mcat = json.load(open(OUT / "maths-catalog.json")) if (OUT / "maths-catalog.json").exists() else {"sims": []}
for r in mcat["sims"]:
    for t in ("thumb.jpg", "thumb.png"):
        if (OUT / r["path"] / t).exists():
            r["thumb"] = f"{r['path']}/{t}"
mcourses = json.load(open(OUT / "maths-courses.json")) if (OUT / "maths-courses.json").exists() else {}
hcourses = json.load(open(OUT / "maths-courses-hs.json")) if (OUT / "maths-courses-hs.json").exists() else {}
mdata = {"subject": "maths", "levels": build_levels(mcat, mcourses, [("maths", "Undergraduate maths")], every_course=True)
         + build_levels(mcat, hcourses, [("maths-hs", "High school maths")], every_course=True),
         "labels": MATH_LABEL, "short": MATH_SHORT, "count": len(mcat["sims"]), "farm": 0}
mblob = json.dumps(mdata, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

PAGE = (Path(__file__).parent / "page.html").read_text()   # the page design; data goes in at __DATA__ (physics), __DATA_MATH__
(OUT / "index.html").write_text(PAGE.replace("__DATA_MATH__", mblob).replace("__DATA__", blob))
print("index:", len(cat["sims"]), "rows,", sum(len(l["courses"]) for l in levels), "courses; maths:", len(mcat["sims"]), "sims")
