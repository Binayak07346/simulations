#!/usr/bin/env python3
"""Finish article-sims/: thumbs into the catalog and meta files, then index.html, the one internal page for every article sim.
Layout: level > course > module > article, in stage's order. A stage course (courses.json, from tools/stage_courses.py) also
shows its coverage and, behind a toggle, the articles that have no sim yet.
usage: make_index.py <article-sims dir>"""
import html, json, sys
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
SOURCES = {  # set -> (filter key, label shown on the card)
    "farm-stage-12dec": ("farm", "Farm"),
    "farm-new-pipeline-12dec": ("builder", "Sim builder, 12 Dec run"),
    "quantsim-polished-10dec": ("polished", "QuantSim polished"),
    "wiki-golden-nov": ("wiki", "Wiki golden"),
    "davinci-lab-demo-6dec": ("davinci", "Da Vinci lab demo"),
}
FILTERS = [("all", "All"), ("farm", "Farm"), ("builder", "Sim builder, 12 Dec"), ("polished", "QuantSim polished"),
           ("wiki", "Wiki golden"), ("davinci", "Da Vinci demo")]
GRADE = {"bar": "bar", "A": "A", "A-": "A−", "B+": "B+", "B": "B", "B-": "B−", "farm": "not graded"}
LEVEL_TAG = {"HS": "HS", "UGI": "UG", "UGA": "UG adv", "GRAD": "Grad"}
e = html.escape


def num(n):
    return [int(x) for x in str(n).split(".") if x.isdigit()]


def article_title(r):
    if r.get("article_title"):
        return r["article_title"]
    for m in courses.get(r.get("course"), {}).get("modules", []):
        for a in m["articles"]:
            if a["article"] == r["article"]:
                return a["title"]
    return r["article"].replace("-", " ").capitalize()


def card(r):
    key, label = SOURCES.get(r["set"], ("other", r["set"]))
    at = article_title(r)
    title = r.get("title") or at
    img = (f'<img loading="lazy" src="{e(r["thumb"])}" alt="">' if r.get("thumb") else '<div class="noimg">no picture</div>')
    notes = ""
    if r.get("shared_with"):
        notes += f'<p class="note">Same sim as the {e(r["shared_with"].upper())} level</p>'
    if r.get("variant"):
        notes += '<p class="note">Alternative version</p>'
    if r.get("article_match") == "probable":
        notes += '<p class="note warn">Article match not confirmed</p>'
    art = r.get("stage_url")
    links = f'<a href="{e(r["file"])}">Open sim</a>' + (f'<a href="{e(art)}" target="_blank" rel="noopener">Article ↗</a>' if art else "")
    hay = " ".join([title, at, r["number"], r.get("course") or r.get("domain") or "", label]).lower()
    return (f'<article class="card" data-src="{key}" data-q="{e(hay)}"><a class="pic" href="{e(r["file"])}">{img}</a>'
            f'<div class="body"><h4><a href="{e(r["file"])}">{e(title)}</a></h4><p class="art">{e(r["number"])} · {e(at)}</p>'
            f'<div class="tags"><span>{LEVEL_TAG.get(r["level"], r["level"])}</span><span class="src s-{key}">{e(label)}</span>'
            f'<span>{e(GRADE.get(r.get("quality"), r.get("quality") or ""))}</span></div>{notes}<div class="links">{links}</div></div></article>')


groups = defaultdict(lambda: defaultdict(list))
for r in cat["sims"]:
    top, course = r["path"].split("/")[:2]
    groups[top][course].append(r)

nav, parts = [], []
for top, lname in LEVELS:
    if top not in groups:
        continue
    n = sum(len(v) for v in groups[top].values())
    nav.append(f'<a href="#{top}">{lname} <b>{n}</b></a>')
    parts.append(f'<section class="level" id="{top}"><h2>{lname} <small>{n} sims</small></h2>')
    for folder in sorted(groups[top]):
        rows = groups[top][folder]
        cslug = rows[0].get("course") or rows[0].get("domain") or folder
        info = courses.get(cslug)
        name = info["full_name"] if info else folder.replace("-", " ").capitalize()
        cid = f"{top}-{folder}"
        head = f'<div class="course" id="{e(cid)}"><div class="chead"><h3>{e(name)}</h3>'
        if info:
            total = sum(len(m["articles"]) for m in info["modules"])
            have = {r["article"] for r in rows}
            done = sum(1 for m in info["modules"] for a in m["articles"] if a["article"] in have)
            pct = round(100 * done / total) if total else 0
            head += (f'<p class="cov"><span class="bar"><i style="width:{pct}%"></i></span>{done} of {total} articles have a sim'
                     f' · <a href="https://stage.fermi.ai/study/{e(cslug)}" target="_blank" rel="noopener">course on stage ↗</a></p>')
        head += "</div>"
        parts.append(head)
        bymod = defaultdict(list)
        for r in rows:
            bymod[int(r.get("module_no") or 0)].append(r)
        names = {}
        for r in rows:
            names.setdefault(int(r.get("module_no") or 0), r.get("module") or "")
        mods = ([(m["no"], m["name"], m["articles"]) for m in info["modules"]] if info
                else [(no, names[no], None) for no in sorted(bymod)])
        for no, mname, arts in mods:
            sims = sorted(bymod.get(no, []), key=lambda r: (num(r["number"]), r["level"]))
            missing = [a for a in (arts or []) if a["article"] not in {r["article"] for r in sims}]
            if not sims and not missing:
                continue
            parts.append(f'<div class="module{"" if sims else " empty"}"><h4 class="mname">{no}. {e(mname)}'
                         f' <small>{len(sims)} sim{"s" if len(sims) != 1 else ""}'
                         f'{f" · {len(missing)} without" if arts else ""}</small></h4>')
            if sims:
                parts.append('<div class="grid">' + "".join(card(r) for r in sims) + "</div>")
            if missing:
                parts.append('<ul class="missing">' + "".join(f'<li>{e(a["no"])} {e(a["title"])}</li>' for a in missing) + "</ul>")
            parts.append("</div>")
        parts.append("</div>")
    parts.append("</section>")

count = sum(1 for r in cat["sims"] if not r.get("shared_with"))
by_src = Counter(SOURCES.get(r["set"], ("other",))[0] for r in cat["sims"])
chips = "".join(f'<button type="button" data-f="{k}" aria-pressed="{"true" if k == "all" else "false"}">{e(l)}'
                f'{"" if k == "all" else f" <b>{by_src.get(k, 0)}</b>"}</button>' for k, l in FILTERS if k == "all" or by_src.get(k))

page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Article simulations</title><style>
:root{{--bg:#f6f7f9;--card:#fff;--ink:#1d2330;--sub:#5b6475;--line:#e2e5ea;--chip:#eef1f6;--acc:#3b5bdb;--tint:#dde4fb;--warn:#a15c00;--bar:#d9dee7}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#14171c;--card:#1d2128;--ink:#e6e9ef;--sub:#9aa3b2;--line:#2c323c;--chip:#262c35;--acc:#8ea6ff;--tint:#2b3350;--warn:#e0a458;--bar:#323945}}}}
:root[data-theme="dark"]{{--bg:#14171c;--card:#1d2128;--ink:#e6e9ef;--sub:#9aa3b2;--line:#2c323c;--chip:#262c35;--acc:#8ea6ff;--tint:#2b3350;--warn:#e0a458;--bar:#323945}}
*{{box-sizing:border-box}}body{{font:15px/1.45 system-ui,-apple-system,sans-serif;margin:0;background:var(--bg);color:var(--ink)}}
a{{color:var(--acc)}}header{{padding:28px 32px 6px;max-width:1500px;margin:0 auto}}h1{{margin:0 0 4px;font-size:26px}}
header p{{margin:0;color:var(--sub);max-width:900px}}code{{font-size:13px}}
.bar0{{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line)}}
.tools{{max-width:1500px;margin:0 auto;padding:10px 32px;display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center}}
.tools nav{{display:flex;gap:6px;flex-wrap:wrap}}.tools nav a{{text-decoration:none;font-size:13px;padding:4px 10px;border-radius:99px;background:var(--chip);color:var(--ink)}}
.tools nav b,.chips b{{font-weight:600;color:var(--sub)}}
.chips{{display:flex;gap:6px;flex-wrap:wrap}}.chips button{{font:inherit;font-size:13px;padding:4px 10px;border-radius:99px;border:1px solid var(--line);background:var(--card);color:var(--ink);cursor:pointer}}
.chips button[aria-pressed="true"]{{border-color:var(--acc);box-shadow:inset 0 0 0 1px var(--acc)}}
.tools input[type=search]{{font:inherit;font-size:14px;padding:5px 10px;border-radius:8px;border:1px solid var(--line);background:var(--card);color:var(--ink);min-width:200px;flex:1;max-width:340px}}
.tools label{{font-size:13px;color:var(--sub);display:flex;gap:6px;align-items:center}}
main{{max-width:1500px;margin:0 auto;padding:0 32px 64px}}
h2{{margin:36px 0 2px;font-size:22px;scroll-margin-top:110px}}h2 small{{color:var(--sub);font-weight:500;font-size:15px}}
.level{{scroll-margin-top:110px}}.course{{margin-top:22px;padding-top:14px;border-top:1px solid var(--line)}}.chead h3{{margin:0;font-size:18px}}
.cov{{margin:4px 0 0;color:var(--sub);font-size:13px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}}
.cov .bar{{width:140px;height:6px;border-radius:9px;background:var(--bar);overflow:hidden;display:inline-block}}.cov .bar i{{display:block;height:100%;background:var(--acc)}}
.module{{margin-top:14px}}.mname{{margin:0 0 8px;font-size:14px;color:var(--sub);font-weight:600}}.mname small{{font-weight:400}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}}
.card:hover{{border-color:var(--acc)}}.pic img,.noimg{{width:100%;aspect-ratio:16/10;object-fit:cover;background:var(--chip);display:block}}
.noimg{{display:flex;align-items:center;justify-content:center;color:var(--sub);font-size:13px}}
.body{{padding:10px 12px 12px;display:flex;flex-direction:column;gap:4px;flex:1}}.body h4{{margin:0;font-size:15px}}.body h4 a{{color:var(--ink);text-decoration:none}}
.art{{margin:0;color:var(--sub);font-size:13px}}.tags{{margin-top:4px;display:flex;gap:6px;flex-wrap:wrap}}
.tags span{{font-size:12px;background:var(--chip);border-radius:5px;padding:1px 7px}}.tags .s-farm{{background:var(--tint)}}
.note{{font-size:12px;color:var(--sub);margin:2px 0 0}}.warn{{color:var(--warn)}}
.links{{margin-top:auto;padding-top:6px;display:flex;gap:14px;font-size:13px}}.links a{{text-decoration:none}}
.missing{{display:none;margin:8px 0 0;padding:0;list-style:none;columns:3 260px;font-size:13px;color:var(--sub)}}.missing li{{padding:1px 0}}
body.show-missing .missing{{display:block}}.module.empty{{display:none}}body.show-missing .module.empty{{display:block}}
.hide{{display:none!important}}
@media (max-width:640px){{.bar0{{position:static}}header,.tools,main{{padding-left:16px;padding-right:16px}}.tools input[type=search]{{max-width:none}}}}
</style></head><body>
<header><h1>Article simulations</h1>
<p>{count} simulations for stage articles, placed by the stage curriculum: level, course, module, article. Each stage course shows how many of its articles have a sim.
Generated from <code>catalog.json</code> by <code>tools/make_index.py</code>; new builds are added as they are made.</p></header>
<div class="bar0"><div class="tools"><nav>{''.join(nav)}</nav><div class="chips" role="group" aria-label="Source">{chips}</div>
<input type="search" placeholder="Search title, article or number" aria-label="Search">
<label><input type="checkbox" id="miss"> Show articles without a sim</label></div></div>
<main>{''.join(parts)}</main>
<script>
(function(){{
  var f='all', q='', cards=[].slice.call(document.querySelectorAll('.card'));
  function apply(){{
    var miss=document.body.classList.contains('show-missing');
    cards.forEach(function(c){{ c.classList.toggle('hide', (f!=='all' && c.dataset.src!==f) || (q && c.dataset.q.indexOf(q)<0)); }});
    document.querySelectorAll('.module').forEach(function(m){{ if(!m.querySelector('.card')) return; m.classList.toggle('hide', !miss && !m.querySelector('.card:not(.hide)')); }});
    document.querySelectorAll('.course').forEach(function(c){{ c.classList.toggle('hide', (f!=='all'||q!=='') && !c.querySelector('.card:not(.hide)')); }});
  }}
  document.querySelectorAll('.chips button').forEach(function(b){{ b.addEventListener('click', function(){{
    f=b.dataset.f; document.querySelectorAll('.chips button').forEach(function(x){{ x.setAttribute('aria-pressed', String(x===b)); }}); apply(); }}); }});
  document.querySelector('input[type=search]').addEventListener('input', function(ev){{ q=ev.target.value.trim().toLowerCase(); apply(); }});
  document.getElementById('miss').addEventListener('change', function(ev){{ document.body.classList.toggle('show-missing', ev.target.checked); apply(); }});
}})();
</script></body></html>
"""
(OUT / "index.html").write_text(page)
print("index:", len(cat["sims"]), "rows")
