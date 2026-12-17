# Light tutor files for the article sims

Each sim with a light tutor has a `tutor/` folder beside its `sim.html`. The `sim.html` itself is never edited.

```
<level>/<course>/<NN-module>/<no>-<article>/[<hs|ugi|uga>/]
  sim.html          the sim (unchanged)
  tutor/
    light.json      the intro, the walkthrough and its spotlights   ← what the player reads
    check.json      what it was checked against (sim sha256, date, result)
tutor/index.json    every sim that has a tutor (fields below)
tutor/player/       the one player page for every sim: play.html, share-lab.js, share-lab.css
```

`index.json`: `{version, rules, player, count, sims: {<sim path>: {tutor, sim_sha256, sim_git_blob, lines, voiced, checked_at}}}`, where `lines` is the number of spoken lines (2 intro + walkthrough) and `voiced` says whether clips exist. `check.json`: `{status, sim, sim_sha256, sim_git_blob, checked_at, viewport}`.

Nothing is written to `meta.json` or `catalog.json`, because the farm rewrites both on every cycle. The tutor is found by convention: the folder of the catalog row's `file`, plus `tutor/light.json`.

## The experience

The reference is the golden sample, Swings in Valleys, locked on 16 Dec 2026. The rules every file follows are in `RULES.md`, which sits beside this README.

1. The sim opens playable. The orb rises into the lower-left corner, and a box grows out of it: "Would you like a quick intro?" It offers **Start intro (N s)** and **Explore freely**. Touching the sim counts as Explore freely.
2. **Start intro** plays `intro[0]` (what the sim shows), then `intro[1]` (a question the sim can settle).
3. "What would you like to start with?" then offers **Walkthrough (~N min)** and **Explore freely**.
4. **Walkthrough** plays `tour`. Each `say` is one bubble and one clip, with its spotlights set about 450 ms before the voice. A `chapter` gives a short pause and the section label.

All flow decisions belong to the player and need no change to these files. That covers what to offer again, what to remember, and when to show the orb menu. The texts "Would you like a quick intro?" and "What would you like to start with?" are player text too.

## `light.json`

```json
{
  "intro":  ["This simulation shows …", "<question>?"],
  "settle": {"use": ["<control id>" | "play"], "look": [{"part": "…"} | {"readout": "…"}], "note": "how the sim answers it"},
  "tour": [
    {"chapter": "The circuit", "short": "Circuit"},
    {"say": "…", "marks": [{"kind": "spot", "at": {"part": "capacitor"}}, {"kind": "spot", "at": {"ctl": "resistance"}}]},
    …
  ],
  "voice": {"voice_id": "…", "model": "eleven_v4", "clips": [{"text": "…", "file": "voice/<sha1>.mp3", "seconds": 4.8}]}
}
```

- **`voice`** appears once the clips are recorded. The clips are NOT in this repo: they are in the products' content bucket, one folder per sim, `simulations/<uuid>/tutor/voice/<NN>-<intro|tour>-<key>.mp3` (+ `.timing.json`), beside a copy of this light.json and a `manifest.json`; `simulations/_tutor/index.json` lists them all (a sim not yet uploaded to the products is under `simulations/_tutor/pending/<sim dir>/`). Each clip in the block has `n`, `part`, `text`, `key`, `file` (relative to the sim's S3 `tutor/` folder), `timing`, `seconds` and `s3_key`; the block also names `bucket` and `prefix`. Voice: George – Teacher (`jaJPMbicLce0HUswUo6w`), `eleven_v4`, stability 0.5, similarity 0.8, MP3 44.1 kHz 128 kbps, the golden sample's voice. There is one clip per line the player says: each intro sentence, and each walkthrough `say`. Without it the player decides how to speak a line: show the bubble timed by its length (about 2.5 words a second), or speak it with the site's live voice. The "Start intro (N s)" and "Walkthrough (~N min)" labels can be estimated the same way, from `index.json` `lines` or from the word count. The clip key is `sha1("<voice_id>|<model>|<text>")`, and the paths are relative to `tutor/`, so the folder can be uploaded anywhere.
- **`settle`** is for us, not the player. It records how the sim answers the intro's question.
- **Before line 1**, the player silently puts the sim at its defaults: paused, default view, readout sections open. The files carry no setup steps.

## Playing it: `tutor/player/play.html`

One page plays every sim's tutor, so a new sim needs nothing but its `tutor/` folder:

```
https://capacity-simulations.github.io/simulations/article-sims/tutor/player/play.html?sim=<sim path>
e.g. …/play.html?sim=high-school/mechanics/06-work-energy-and-power/6.5-energy-diagrams-and-stability/sim.html
```

- **The player** is the golden sample's: `share-lab.js` and `share-lab.css` are the study-tools-v2 share build of `SimTutor` and the Da Vinci Lab with `VITE_SIM_LIGHT=1` (branch `binayak/inquiry-ui` @ `1b44d1415` plus the light-tutor edits; the source is kept with the golden sample). Same orb, same opening box, same spotlights.
- **`play.html`** fetches the sim's `sim.html` and `tutor/light.json`, makes the walkthrough into the lab the player reads (the setup before line 1, `defaults` and `pause`, is added here), and gives the player the sim in a same-origin frame. The `sim.html` file is never changed: the frame gets a copy with a `<base>` pointing at the sim's folder and the lab as an inert `<script id="sim-lab" type="application/json">` block.
- **The voice**: the bucket is private and sends no CORS headers, so `play.html` never downloads a clip; it hands the player each clip's URL to play. `&review=<name>` reads `review-<name>.json` (presigned GET URLs by S3 key, valid 7 days from when it was made; `expires_at` says when). Without a valid URL a line is shown as a caption timed by its length.
- **Not in this page:** live questions. The last line says "just ask me"; on the site the tutor answers, here the ask box is off.
- **The check** (`playcheck.py`, with the generator) opens each sim's player headless at 1440×820 and plays it through: the orb and the opening box show, both intro lines are said (with their clips), the walkthrough offer appears, every line is said, and while each is said every spotlight it names is drawn over that thing, on screen, with no page errors.

## Resolving a spotlight (`marks[].at`)

| `at` | Element | How |
|---|---|---|
| `{"ctl": id}` | a control | `#box-<id>`. The spotlight hugs the union of its visible children, plus a 6 px margin |
| `{"readout": id}` | a readout row | `#row-<id>` (or `#ro-<id>`) |
| `{"part": name}` | a scene object | `window.__kit.parts[name].canvas`, then `__kit.region(canvas, name)` gives its page rect. Some names exist only at runtime |
| `{"el": "#shell-play"}` | the Play button | the selector |

- **Shape:** a target under 64 px in both directions is lit as a circle.
- **Scrolling:** bring sidebar targets into view before lighting them.
- **Code:** a working implementation is study-tools-v2 `frontend/src/features/simulations/_components/SimTutor/lab/labMarks.ts` (`spotBox`, `bringIntoView`). It also merges spotlights that touch or overlap into one, which is why the files don't avoid overlaps.

## Checks every file passed

`check.json` `status: "pass"` means all four checks below passed.

1. **Rules by code:** two intro lines, line 2 a question, no numbers, word limits, 5 to 9 walkthrough lines, every shown control covered (the hidden view switch excepted), every id and part real, at most 4 spotlights a line.
2. **Spotlights in a browser** at 1440×820: every target resolves, is on screen, has a size, and is not oversized. No scene-part spotlight lands on an area that is empty at load, such as a label or arrow drawn only after Play.
3. **A look at every spotlight (a model reading a screenshot at load)** confirmed each one shows what its line names.
4. **A second reader (a model)** found nothing it judged must-fix: correct physics, a question the sim can settle, no answer given away, controls described correctly, nothing lit that isn't there.

**If a sim changes:** when its `sim.html` no longer matches `check.json` `sim_sha256` (the farm and review fixes change sims), treat the tutor as unchecked until it is re-checked.

**Not covered** (74 of the 776 sims on `main` when this ran, 17 Dec 2026, have no tutor):
- 48 skipped: 20 older-layout wiki sims (Guided inquiry and Simulation guide buttons), and 28 graduate quantsim and Da Vinci demo sims that expose no named parts to light;
- 26 held for a person: the checks still disagreed after the fix rounds. Most of these describe a graph or arrow that the sim draws only after Play. A few sims map a part name to the wrong place on screen, which is a sim fix.

Sims added to `main` after this date get tutors on the next run.

## Keeping it in step as sims are added or changed (toward ~1,000 sims)

The generator and checkers are kept outside this repo, with the Fermi content team.

1. **Generate:** `run.py <out> <list of catalog files>`. It skips any sim whose tutor already passed for the same `sim.html` (by sha256), so a re-run only does new or changed sims.
2. **Place:** `place.py <out> <checkout>`. It copies each passed `tutor/` beside its sim, after these checks:
   - the sim is on the branch;
   - its git blob equals the version that was checked;
   - otherwise it reports the sim and does not place it.
   It also removes tutor folders whose sims no longer qualify, and rewrites `tutor/index.json`. It works from git trees only, so no sim is downloaded, and it refuses to run in the farm's shared checkout.
3. **Commit:** commit on a branch of a clone of your own. Deliver it as its own PR, timed so it doesn't clash with the farm's article-sims PR.
