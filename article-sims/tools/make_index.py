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
           "wiki-golden-nov": "wiki", "davinci-lab-demo-6dec": "davinci"}
SHORT = {"farm": "Farm", "builder": "Builder", "polished": "Polished", "wiki": "Wiki", "davinci": "Da Vinci", "other": "Other"}
SOURCE_LABEL = {"farm": "Farm", "builder": "Sim builder (12 Dec)", "polished": "QuantSim polished", "wiki": "Wiki golden",
                "davinci": "Da Vinci demo", "other": "Other"}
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
    if r.get("article_match") == "probable":
        note = (note + "; " if note else "") + "article match not confirmed"
    at = title_of(r)
    return {"t": r.get("title") or at, "a": at, "n": r["number"], "lv": LEVEL_TAG.get(r["level"], r["level"]),
            "s": SOURCES.get(r["set"], "other"), "g": GRADE.get(r.get("quality"), r.get("quality") or ""),
            "f": r["file"], "th": r.get("thumb", ""), "u": r.get("stage_url", ""), "x": note, "o": order}


groups = defaultdict(lambda: defaultdict(list))
for i, r in enumerate(cat["sims"]):
    top, folder = r["path"].split("/")[:2]
    groups[top][folder].append((i, r))

levels = []
for top, lname in LEVELS:
    if top not in groups:
        continue
    cl = []
    for folder in sorted(groups[top]):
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
                   "stage": f"https://stage.fermi.ai/study/{slug}" if info else "", "total": total if info else 0,
                   "done": done, "count": len(rows), "src": dict(Counter(SOURCES.get(r["set"], "other") for _, r in rows)),
                   "modules": mods})
    levels.append({"key": top, "name": lname, "courses": cl})

data = {"levels": levels, "labels": SOURCE_LABEL, "short": SHORT,
        "count": sum(1 for r in cat["sims"] if not r.get("shared_with")),
        "farm": sum(1 for r in cat["sims"] if r["set"] == "farm-stage-12dec")}
blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

PAGE = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Article simulations</title><style>
:root{--bg:#f5f6f8;--panel:#fff;--ink:#1b2130;--sub:#5d6678;--faint:#8b93a3;--line:#e3e6eb;--chip:#eef1f5;--acc:#3557d4;--accsoft:#e3e9fb;--bar:#e1e5ec;
--farm:#3557d4;--builder:#0f8a7a;--polished:#b0610b;--wiki:#7b4fc4;--davinci:#c0365a;--other:#8b93a3}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#121519;--panel:#1b1f26;--ink:#e7eaf0;--sub:#a1a9b8;--faint:#727b8b;--line:#2a3039;--chip:#252a33;--acc:#8fa6ff;--accsoft:#28304a;--bar:#2c323c;
--farm:#8fa6ff;--builder:#4cc3b0;--polished:#e6a253;--wiki:#b99af0;--davinci:#ef7f9b}}
:root[data-theme="dark"]{--bg:#121519;--panel:#1b1f26;--ink:#e7eaf0;--sub:#a1a9b8;--faint:#727b8b;--line:#2a3039;--chip:#252a33;--acc:#8fa6ff;--accsoft:#28304a;--bar:#2c323c;
--farm:#8fa6ff;--builder:#4cc3b0;--polished:#e6a253;--wiki:#b99af0;--davinci:#ef7f9b}
*{box-sizing:border-box}html,body{height:100%}body{margin:0;font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--ink)}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
.app{display:grid;grid-template-columns:268px 1fr;height:100vh}
aside{border-right:1px solid var(--line);background:var(--panel);overflow-y:auto;padding:18px 12px 24px}
.brand{padding:0 8px 14px}.brand h1{font-size:17px;margin:0}.brand p{margin:2px 0 0;color:var(--sub);font-size:12.5px}
.nav-o{display:flex;align-items:center;gap:8px;width:100%;padding:7px 8px;border-radius:7px;color:var(--ink);font-weight:600}
.lvl{margin:16px 8px 4px;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--faint);font-weight:600}
.nav-c{display:grid;grid-template-columns:1fr auto;gap:2px 8px;padding:6px 8px;border-radius:7px;color:var(--ink)}
.nav-c:hover,.nav-o:hover{background:var(--chip);text-decoration:none}.nav-c.on,.nav-o.on{background:var(--accsoft)}
.nav-c .k{font-size:12px;color:var(--sub);font-variant-numeric:tabular-nums}
.mini{grid-column:1/-1;height:3px;border-radius:3px;background:var(--bar);overflow:hidden}.mini i{display:block;height:100%;background:var(--acc)}
main{overflow-y:auto}
.top{position:sticky;top:0;z-index:3;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(6px);border-bottom:1px solid var(--line);
padding:10px 28px;display:flex;gap:10px 14px;align-items:center;flex-wrap:wrap}
.top input{font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink);width:260px;max-width:100%}
.chips{display:flex;gap:6px;flex-wrap:wrap}.chips button{font:inherit;font-size:12.5px;padding:4px 10px;border-radius:99px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer;display:flex;align-items:center;gap:6px}
.chips button[aria-pressed="true"]{border-color:var(--acc);background:var(--accsoft)}
.dot{width:8px;height:8px;border-radius:50%;display:inline-block;flex:none}
.view{padding:22px 28px 48px;max-width:1400px}
.vh h2{margin:0;font-size:22px}.vh p{margin:4px 0 0;color:var(--sub)}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:18px 0 22px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px}.stat b{display:block;font-size:22px;font-variant-numeric:tabular-nums}.stat span{color:var(--sub);font-size:12.5px}
h3.sec{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--faint);margin:26px 0 10px}
table{width:100%;border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
th,td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:middle}th{font-size:12px;color:var(--faint);font-weight:600;background:var(--panel)}
tr:last-child td{border-bottom:0}tbody tr{cursor:pointer}tbody tr:hover td{background:var(--chip)}td.num{font-variant-numeric:tabular-nums;white-space:nowrap}
.cov{display:flex;align-items:center;gap:8px;min-width:170px}.cov .b{flex:1;height:6px;border-radius:6px;background:var(--bar);overflow:hidden;max-width:140px}.cov .b i{display:block;height:100%;background:var(--acc)}
.srcs{display:flex;gap:10px;flex-wrap:wrap;color:var(--sub);font-size:12.5px}.srcs span{display:flex;align-items:center;gap:5px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:9px;overflow:hidden;display:flex;flex-direction:column;position:relative}
.card:hover{border-color:var(--acc)}.card img,.card .ph{width:100%;aspect-ratio:16/10;object-fit:cover;display:block;background:var(--chip)}
.card .ph{display:flex;align-items:center;justify-content:center;color:var(--faint);font-size:12px}
.card .b{padding:8px 10px 9px;display:flex;flex-direction:column;gap:2px;flex:1}
.card h4{margin:0;font-size:13.5px;line-height:1.3}.card h4 a{color:var(--ink)}.card h4 a::after{content:"";position:absolute;inset:0}
.card .a{color:var(--sub);font-size:12px;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.card .m{margin-top:auto;padding-top:5px;display:flex;align-items:center;gap:6px;font-size:11.5px;color:var(--sub);white-space:nowrap}
.card .m .tag{background:var(--chip);border-radius:4px;padding:0 5px}.card .m .art{margin-left:auto;position:relative;z-index:1}
.card .x{font-size:11.5px;color:var(--polished)}
.chead{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:flex-end;justify-content:space-between}
.chead .meta{display:flex;gap:14px;align-items:center;flex-wrap:wrap;color:var(--sub)}
.jump{display:flex;gap:6px;flex-wrap:wrap;margin:14px 0 4px}.jump a{font-size:12px;padding:3px 9px;border-radius:99px;background:var(--panel);border:1px solid var(--line);color:var(--ink)}
.jump a.zero{color:var(--faint)}
.mod{margin-top:22px;scroll-margin-top:64px}.mod h3{font-size:15px;margin:0 0 8px;display:flex;gap:8px;align-items:baseline}.mod h3 small{color:var(--faint);font-weight:500;font-size:12.5px}
details.miss{margin-top:8px;font-size:12.5px;color:var(--sub)}details.miss summary{cursor:pointer;color:var(--sub)}
details.miss ul{margin:6px 0 0;padding:0;list-style:none;columns:3 240px;column-gap:24px}details.miss li{padding:1px 0}
.empty{color:var(--sub);padding:24px 0}.only-m{display:none}
@media (max-width:860px){.app{display:block;height:auto}aside{border-right:0;border-bottom:1px solid var(--line);padding:12px 16px;overflow:visible}
aside .navlist{display:none}.only-m{display:block}.brand{padding:0 0 8px}.only-m select{font:inherit;width:100%;padding:7px 10px;border-radius:8px;border:1px solid var(--line);background:var(--panel);color:var(--ink)}
main{overflow:visible}.top{padding:10px 16px;position:static}.view{padding:16px 16px 40px}.top input{width:100%}.grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
th.hm,td.hm{display:none}}
</style></head><body><div class="app">
<aside><div class="brand"><h1>Article simulations</h1><p id="bsub"></p></div>
<div class="only-m"><select id="msel" aria-label="Course"></select></div><nav class="navlist" id="nav"></nav></aside>
<main id="main"><div class="top"><input id="q" type="search" placeholder="Search every sim: title, article, number" aria-label="Search">
<div class="chips" id="chips" role="group" aria-label="Source"></div></div><div class="view" id="view"></div></main></div>
<script id="data" type="application/json">__DATA__</script>
<script>
(function(){
var D=JSON.parse(document.getElementById('data').textContent), L=D.labels, SH=D.short, src='all', q='';
var courses=[]; D.levels.forEach(function(l){l.courses.forEach(function(c){c.level=l.name;courses.push(c);});});
var all=[]; courses.forEach(function(c){c.modules.forEach(function(m){m.sims.forEach(function(s){s.c=c;all.push(s);});});});
function h(s){return String(s==null?'':s).replace(/[&<>"']/g,function(ch){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch];});}
function pct(c){return c.total?Math.round(100*c.done/c.total):0;}
function ok(s){return (src==='all'||s.s===src)&&(!q||(s.t+' '+s.a+' '+s.n+' '+s.c.full).toLowerCase().indexOf(q)>=0);}
function card(s,showCourse){
  return '<article class="card"><img loading="lazy" src="'+h(s.th)+'" alt="" onerror="this.outerHTML=\'<div class=ph>no picture</div>\'">'+
  '<div class="b"><h4><a href="'+h(s.f)+'">'+h(s.t)+'</a></h4><div class="a">'+h(s.n)+' · '+h(s.a)+(showCourse?' · '+h(s.c.name):'')+'</div>'+
  (s.x?'<div class="x">'+h(s.x)+'</div>':'')+
  '<div class="m"><span class="dot" style="background:var(--'+s.s+')" title="'+h(L[s.s])+'"></span><span title="'+h(L[s.s])+'">'+h(SH[s.s])+'</span><span class="tag">'+h(s.lv)+'</span>'+
  (s.g?'<span class="tag">'+h(s.g)+'</span>':'')+(s.u?'<a class="art" href="'+h(s.u)+'" target="_blank" rel="noopener">Article ↗</a>':'')+'</div></div></article>';}
function covCell(c){return c.total?'<div class="cov"><span class="b"><i style="width:'+pct(c)+'%"></i></span><span class="num">'+c.done+' / '+c.total+'</span></div>':'<span style="color:var(--faint)">not a stage course</span>';}
function srcs(o){return '<div class="srcs">'+Object.keys(o).map(function(k){return '<span><i class="dot" style="background:var(--'+k+')"></i>'+o[k]+' '+h(L[k])+'</span>';}).join('')+'</div>';}
function nav(){
  var cur=location.hash.slice(1)||'overview', html='<a class="nav-o'+(cur==='overview'?' on':'')+'" href="#overview">Overview</a>', opts='<option value="overview">Overview</option>';
  D.levels.forEach(function(l){ html+='<div class="lvl">'+h(l.name)+'</div>'; opts+='<optgroup label="'+h(l.name)+'">';
    l.courses.forEach(function(c){ html+='<a class="nav-c'+(cur===c.id?' on':'')+'" href="#'+h(c.id)+'"><span>'+h(c.name)+'</span><span class="k">'+(c.total?c.done+'/'+c.total:c.count)+'</span>'+
      (c.total?'<span class="mini"><i style="width:'+pct(c)+'%"></i></span>':'')+'</a>'; opts+='<option value="'+h(c.id)+'"'+(cur===c.id?' selected':'')+'>'+h(c.full)+'</option>';});
    opts+='</optgroup>';});
  document.getElementById('nav').innerHTML=html; document.getElementById('msel').innerHTML=opts;
}
function overview(){
  var stageC=courses.filter(function(c){return c.total;}), tot=0, dn=0; stageC.forEach(function(c){tot+=c.total;dn+=c.done;});
  var recent=all.filter(function(s){return s.s==='farm';}).sort(function(a,b){return b.o-a.o;}).slice(0,8);
  var o='<div class="vh"><h2>Overview</h2><p>Every simulation built for a stage article, placed by the curriculum. Pick a course on the left, or search above.</p></div>'+
  '<div class="stats"><div class="stat"><b>'+D.count+'</b><span>simulations</span></div><div class="stat"><b>'+D.farm+'</b><span>built on the farm</span></div>'+
  '<div class="stat"><b>'+dn+' / '+tot+'</b><span>articles covered in '+stageC.length+' stage courses</span></div><div class="stat"><b>'+courses.length+'</b><span>courses and wiki domains</span></div></div>'+
  '<h3 class="sec">Courses</h3><table><thead><tr><th>Course</th><th class="hm">Level</th><th>Sims</th><th>Coverage</th><th class="hm">Sources</th></tr></thead><tbody>'+
  courses.map(function(c){return '<tr data-go="'+h(c.id)+'"><td><a href="#'+h(c.id)+'">'+h(c.full)+'</a></td><td class="hm">'+h(c.level)+'</td><td class="num">'+c.count+'</td><td>'+covCell(c)+'</td><td class="hm">'+srcs(c.src)+'</td></tr>';}).join('')+
  '</tbody></table>';
  if(recent.length) o+='<h3 class="sec">Latest farm builds</h3><div class="grid">'+recent.map(function(s){return card(s,true);}).join('')+'</div>';
  return o;
}
function course(c){
  var o='<div class="chead"><div class="vh"><h2>'+h(c.full)+'</h2><p>'+h(c.level)+' · '+c.count+' sim'+(c.count===1?'':'s')+'</p></div><div class="meta">'+
    (c.total?covCell(c)+'<span>articles have a sim</span>':'')+(c.stage?'<a href="'+h(c.stage)+'" target="_blank" rel="noopener">Course on stage ↗</a>':'')+'</div></div>';
  o+='<div class="jump">'+c.modules.map(function(m){return '<a href="#'+h(c.id)+'~m'+m.no+'" class="'+(m.sims.length?'':'zero')+'">'+m.no+'. '+h(m.name)+' <b>'+m.sims.length+'</b></a>';}).join('')+'</div>';
  var any=false;
  c.modules.forEach(function(m){
    var sims=m.sims.filter(ok); if(src!=='all'&&!sims.length) return; any=true;
    o+='<section class="mod" id="'+h(c.id)+'~m'+m.no+'"><h3>'+m.no+'. '+h(m.name)+' <small>'+m.sims.length+' sim'+(m.sims.length===1?'':'s')+(m.missing.length?' · '+m.missing.length+' to build':'')+'</small></h3>'+
      (sims.length?'<div class="grid">'+sims.map(function(s){return card(s,false);}).join('')+'</div>':'')+
      (m.missing.length?'<details class="miss"><summary>'+m.missing.length+' article'+(m.missing.length===1?'':'s')+' without a sim</summary><ul>'+
        m.missing.map(function(a){return '<li>'+h(a.n)+' '+h(a.t)+'</li>';}).join('')+'</ul></details>':'')+'</section>';});
  if(!any) o+='<p class="empty">No '+h(L[src])+' sims in this course.</p>';
  return o;
}
function results(){
  var r=all.filter(ok);
  return '<div class="vh"><h2>'+r.length+' sim'+(r.length===1?'':'s')+(q?' for “'+h(q)+'”':'')+(src!=='all'?' · '+h(L[src]):'')+'</h2><p>Across every course. Clear the search to go back.</p></div>'+
    (r.length?'<div class="grid" style="margin-top:16px">'+r.map(function(s){return card(s,true);}).join('')+'</div>':'<p class="empty">Nothing matches.</p>');
}
function render(){
  var hs=location.hash.slice(1), id=hs.split('~')[0]||'overview', c=courses.filter(function(x){return x.id===id;})[0], v=document.getElementById('view');
  nav();
  if(q||(src!=='all'&&!c)) v.innerHTML=results(); else v.innerHTML=c?course(c):overview();
  var anchor=hs.indexOf('~')>0&&document.getElementById(hs);
  if(anchor) anchor.scrollIntoView(); else document.getElementById('main').scrollTop=0, window.scrollTo(0,0);
}
document.getElementById('bsub').textContent=D.count+' sims · '+courses.length+' courses';
var cnt={}; all.forEach(function(s){cnt[s.s]=(cnt[s.s]||0)+1;});
document.getElementById('chips').innerHTML='<button type="button" data-s="all" aria-pressed="true">All</button>'+Object.keys(L).filter(function(k){return cnt[k];}).map(function(k){
  return '<button type="button" data-s="'+k+'" aria-pressed="false"><i class="dot" style="background:var(--'+k+')"></i>'+h(L[k])+' <span style="color:var(--faint)">'+cnt[k]+'</span></button>';}).join('');
document.getElementById('chips').addEventListener('click',function(e){var b=e.target.closest('button'); if(!b) return; src=b.dataset.s;
  [].forEach.call(this.querySelectorAll('button'),function(x){x.setAttribute('aria-pressed',String(x===b));}); render();});
document.getElementById('q').addEventListener('input',function(e){q=e.target.value.trim().toLowerCase(); render();});
document.getElementById('msel').addEventListener('change',function(e){location.hash=e.target.value;});
document.getElementById('view').addEventListener('click',function(e){var tr=e.target.closest('tr[data-go]'); if(tr&&!e.target.closest('a')) location.hash=tr.dataset.go;});
window.addEventListener('hashchange',render); render();
})();
</script></body></html>
"""
(OUT / "index.html").write_text(PAGE.replace("__DATA__", blob))
print("index:", len(cat["sims"]), "rows,", sum(len(l["courses"]) for l in levels), "courses")
