# Article simulations

Every simulation built for a stage article, filed by the stage curriculum tree. Open `index.html` for the gallery.

## Layout

One folder per article, placed the way stage lists it: level, course, module, article number and slug.

```
high-school/<course>/<NN-module>/<no>-<article-slug>/        sim.html, thumb.*, meta.json
undergraduate/<course>/<NN-module>/<no>-<article-slug>/
graduate/<course>/<NN-module>/<no>-<article-slug>/
wiki/<domain>/<NN-module>/<no>-<article-slug>/<hs|ugi|uga>/  the wiki tree: one article, a sim per level
catalog.json                                                 one row per sim (and per level that shares one)
index.html                                                   the gallery, made from catalog.json by tools/make_index.py
```

- The course and module names are stage's (`/api/study/subjects`, each article's `listings`). Example:
  `high-school/mechanics/03-vectors-and-motion-in-a-plane/3.4-uniform-circular-motion/` is
  `https://stage.fermi.ai/study/hs-mechanics/hs-mechanics--uniform-circular-motion`.
- The sim is always `sim.html`, so a link to an article's sim never changes when it is rebuilt. Old versions live in git history.
- `alt-<name>.html` beside a `sim.html` is another version of the same article's sim (one so far: the Da Vinci lab swing).
- A wiki level that shares another level's sim has a `meta.json` and no `sim.html`; its catalog row points at the shared file.

## catalog.json

Each row: `path`, `file`, `thumb`, `tree` (course or wiki), `level` (HS, UGI, UGA, GRAD), `course` or `domain`, `module_no`,
`module`, `number`, `article`, `stage_url`, `set`, `built`, `quality`, `source`. `quality` is `bar` for the hand-polished sets
the owner's grade (A to B−) for pipeline builds, and `farm` for a farm build not graded yet (its row also has `farm_id`, the farm item, and `title`). `article_match: "probable"` marks a placement not yet confirmed from the
build's own article.

## What is here (12 Dec 2026)

| Set | Sims | Built |
|---|---|---|
| Wiki golden set: 15 wiki articles, live on stage | 20 (21 levels) | 20–24 Nov |
| QuantSim classical mechanics (graduate); its old gallery page (`../Fermi_QuantSim_Mechanics_sims/`) is retired and forwards here; its sim files stay so old links work | 20 | 9–10 Dec |
| Da Vinci lab demo sims (one is the swing's alternative version; Escape Velocity dropped, it was made for a modern physics course) | 8 | 4–9 Dec |
| Sim builder farm run, one-call design planner, HS and UG courses | 15 | 12 Dec |
| Farm, stage's sim pipeline after the merge (PR #1759), free play: HS and UG articles, then UG Mechanics in course order; replaces the run above where both built an article | 1076 | 12–13 Dec |

Not filed: builds from the older planner (11 Dec day batch, 11 Dec farm test, November pilots), which are below the bar and
will be rebuilt.

## Adding sims

Pipeline deliveries are filed by article slug and level into the same folders (a farm build replaces an older build of the
same article; git keeps the old one), then:

```
python3 tools/stage_courses.py .   # stage's course lists -> courses.json (modules, article titles, coverage)
python3 tools/make_index.py .      # thumbnails into the catalog, then index.html
```

`index.html` is the one internal page for every article sim: level, course, module, article in stage's order, each stage
course's coverage (and, with "Show articles without a sim", the articles still to build), a search box and source filters.
It replaces the QuantSim Mechanics gallery, which now forwards here.
