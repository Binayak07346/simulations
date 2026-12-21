# Light tutor: rules for every sim's intro and walkthrough

**v1 draft, 16 Dec 2026.**
**Reference:** the golden sample, Swings in Valleys (`~/sim-builder-data/golden/swings-in-valleys-light-v1/`).
Where these rules and the golden sample disagree, the golden sample wins and the rule gets fixed.

## 1. What the student gets

The player fixes the frame around the content and is the same for every sim.

1. The sim opens ready to use. The orb rises into the lower-left corner.
2. A box grows out of the orb: "Would you like a quick intro?" It offers **Start intro (N s)** and **Explore freely**. Touching the sim counts as Explore freely.
3. **Start intro** plays the two intro lines.
4. "What would you like to start with?" then offers **Walkthrough (~N min)** and **Explore freely**. Nothing is spoken about the choice.
5. **Walkthrough** plays the walkthrough.
6. The orb's menu offers the intro again later.

Each sim gets its own two intro lines, the question's settle record, the walkthrough with its spotlights, and one voice clip per line. Guided inquiry, the simulation guide and the physics sheet are dropped, and nothing in the light tutor offers them.

## 2. Intro: exactly two sentences

- **I1. Line 1 says what the sim shows.** It is a physical scene a student can picture, starting "This simulation shows…".
  Example: "This simulation shows two beads swinging back and forth in two identical valleys."
- **I2. Line 2 is the question.** One sentence ending in "?". See section 3.
- **I3. Nothing else.** No numbers, no starting values, no names of controls, and no words for the screen itself (slider, button, panel, readout, graph). No hint at the answer, no reasoning toward it, and no handoff ("you can control…", "let's find out").
- **I4. Short, plain words.** Each line is 20 words or fewer. A technical term is allowed only if the sim shows it on screen.

## 3. The question

- **Q1. Physics, not picture.** It asks about a physical result a student could genuinely wonder about before seeing the sim, never about a feature of the drawing.

  | No | Yes |
  |---|---|
  | Where do the field lines crowd together? | Can two charges ever cancel each other's push on a third charge completely? |
  | What shape is the orbit? | Does a planet move at the same speed all the way round? |

- **Q2. The sim must be able to settle it.** The student answers it with this sim's own controls and sees the answer in its own parts, graph or readouts.
  - The generator writes a `settle` record: which controls to use, and where the answer shows (part names, readout ids or a graph).
  - A check rejects the question if any of those does not exist in the sim.
  - If the sim has no probe, no test charge can be placed, so a question that needs one is not allowed.
- **Q3. Both answers are plausible to a student.** The question is not settled by common sense alone, and its wording does not lean toward one answer.
- **Q4. One thing to find out.** Yes/no and which-one questions are fine.
- **Q5. On topic.** It is about the idea the sim was built to teach, not a side feature.
- **Q6. Not already on screen.** If a graph or readout shows the answer at load without the student doing anything, pick a question that needs a change first.
  For example, a range-against-angle graph already peaks at load, so "Which angle goes farthest?" is out. "Is the farthest angle the same from a high platform?" is fine.

## 4. Walkthrough

**Its job:** show what is on screen, what each control changes, and where to look for results.

- **W1. Order:**
  1. the scene's main objects;
  2. the controls, in groups;
  3. what Play will show and where;
  4. the readouts as a group;
  5. the handover.

  Section titles name what the section shows ("The beads", "The controls", "The graph", "The readouts"), with a one-word short label for each.
- **W2. Every control is covered, none skipped.** That includes buttons such as Freeze or Clear earlier shots.
  The one exception is the layout-only view switch (`view`, hidden on desktop), which the golden sample does not describe either. A **shown** control with id `view` is a physics control, such as a frame of reference or a viewing direction, and is covered like any other.
- **W3. Group controls that work together** in one line: both height sliders, or slit separation with screen distance.
  - A line names at most 3 controls.
  - Display-only controls (view, freeze, clear) can share one line near the end.
- **W4. A control line says what the control changes in the scene,** and lights both the control and the thing it changes, for example the slider and the bead it raises.
- **W5. The tutor takes no action.** It never presses Play, moves a control, switches view or picks an option.
  - Before line 1, the player silently puts the sim in its default state: defaults, paused, default view, readout sections open.
  - Opening a collapsed section to show it is allowed. Changing the sim is not.
- **W6. What Play does is described, not shown.** Use "When you press Play, …", lighting Play and the place where the result will appear.
- **W7. No numbers or results.** The walkthrough never quotes a value, never shows a result and never answers the question.
  - Readouts are described as a group by what they measure, never by what they read.
  - Starting settings are not described either ("the red one is positive" is a starting value).
- **W8. One "watch" line.** It says once where to look for the question's answer ("Watch whether the two beads get back to their walls at the same moment"), without saying what will happen.
- **W9. The last line hands over.**
  - For a sim that plays: "Press Play whenever you're ready, then try <what to change, in plain words>. If anything puzzles you, just ask me." It lights Play.
  - For a sim where Play only draws something, or there is nothing to play, it names what to change instead.
- **W10. Length.** 5 to 9 spoken lines, each 22 words or fewer, about 180 words in all (about a minute).
- **W11. Words.** Use "this", "these" or "here" only for something lit at that moment. Name a control by what it does or by its on-screen label, never by its id.

## 5. Spotlights

- **S1.** Every walkthrough line lights something. The intro lights nothing.
- **S2. Light exactly what the line points at.** Each thing the line points the student to (with this, these or here, or as the line's subject) gets its own spotlight, and nothing else is lit. Two controls get two spotlights. Something mentioned only in passing ("each held on the left wall of its valley") needs no spotlight.
- **S3. Targets:**

  | Target | Spotlight on |
  |---|---|
  | A control | its box (`ctl`) |
  | A readout | its row (`readout`) |
  | A scene object | its named part (`part`) |
  | A whole graph or panel | the chart element (`el`) |
  | Play | `#shell-play` |

- **S4. Fit, done by the player:**
  - A control's spotlight hugs what it shows, with an even 6 px margin.
  - A target under 64 px is lit as a circle.
  - "This graph" lights the whole chart, not its inner plot.
- **S5.** At most 4 spotlights in one line.
- **S6.** Each target must be visible in the default view at that moment, and no more than about half the screen. If not, rewrite the line to name something that is.
- **S7.** Something that only appears after Play (moving charge dots, a flight path, a landing flag) is never lit by its own part, because at that moment it is an empty strip. Mention it in the "When you press Play" line and light where it will show (the graph, Play).

## 6. What the generator reads from each sim

Every farm sim describes itself at runtime, so nothing is guessed from the picture:

| Source | What it gives |
|---|---|
| `window.__kit.parts` | every named part, which canvas it is on, and a one-line description of what it is (for example "capacitor: Two parallel plates with a gap that store charge…") |
| `#box-<id>` | each control: its label, kind (slider, switch, list, buttons) and options |
| `#row-<id>` | each readout's label |
| The sim's article | what the sim is meant to teach, for the question |

Some part names are made at runtime (for example "left charge"), so the parts are read in a browser, not from the file.

## 7. Per-sim file

The file is `tutor/light.json`, next to `sim.html`, which is never edited.

```json
{
  "intro": ["This simulation shows …", "<question>?"],
  "settle": { "use": ["<control id>", …], "look": [{"part": "…"}, {"readout": "…"}, {"el": "#graph"}] },
  "tour": [
    {"chapter": "The beads", "short": "Beads"},
    {"say": "…", "marks": [{"kind": "spot", "at": {"part": "red bead"}}]},
    …
  ]
}
```

The player adds the silent setup steps (defaults, pause, default view). The generator writes only `chapter` and `say` steps.
`check.json` records the precision check's result and the hash of the `sim.html` it was checked against.

## 8. Checks run on every sim

**By code, on the file:**
- 2 intro lines;
- line 2 ends in "?";
- no digits or units in any line;
- no UI words in the intro;
- each line within its word limit;
- 5 to 9 walkthrough lines;
- every control id covered;
- every spotlight target exists;
- every `settle` id exists;
- at most 4 spotlights per line;
- no forbidden phrasings ("let's", "click", "you can control").

**In a browser, on the sim:** every line is played and each spotlight is measured. It must:
- resolve to an element on screen;
- have a non-zero size;
- not cover more than about half the screen, unless it is a named graph;
- touching or overlapping spotlights are allowed; the player merges them into one.

A strip of screenshots is saved per sim.

**By a second reader, a model given the sim and the file:**
- Does line 1 match what is on screen?
- Can the question really be settled as recorded?
- Does any line give the answer away?
- Does every control line say correctly what the control changes?

**On failure:** a failing sim is regenerated with the failures attached (at most two rounds of the look-at-every-spotlight check). Owner, 17 Dec: nothing is left for a person. What still fails gets the fix a careful teacher would make by hand: a spotlight that cannot be right is dropped and the thing is said in words ("When you press Play, … appears", lighting Play and where it will show); a part the sim maps to the wrong place is not lit, and the control that changes it is lit instead. Fewer spotlights is fine; a wrong one never is.

- **Checked in the browser:** a scene-part spotlight whose area is empty at load (fewer than 0.6% of its pixels differ from the area's main colour) fails S7.

## 8. Voice (17 Dec 2026)

- **V1. The golden voice for every sim:** George – Teacher (`jaJPMbicLce0HUswUo6w`), `eleven_v4`, stability 0.5, similarity 0.8, MP3 44.1 kHz 128 kbps.
- **V2. One clip per line the player says:** each intro sentence (the player says the intro one sentence at a time, 650 ms apart) and each walkthrough `say`. The clip is found by `sha1("<voice_id>|<model>|<text>")` of exactly that text.
- **V3. A line's text is never changed after it is voiced** without voicing it again; a line with no clip is shown as a caption.
- **V4. Spoken lines have no numbers or symbols** (I3, W7), so the voice never reads a value or a sign.
- **V5. Where the clips are:** the products' content bucket, `simulations/<uuid>/tutor/voice/`, never this repo; `light.json`'s `voice` block names each clip's file and S3 key.

## 9. Lines without something to light (17 Dec 2026)

- A walkthrough line may have no spotlight when nothing on screen shows what it says (a sim that exposes no named parts, or a result that appears only after Play). It then uses no "this", "these" or "here".
- A sim without a graph or without readouts leaves those lines out.
- A tutor may be intro-only (no walkthrough) when the sim has nothing a walkthrough could point at; the player then offers no walkthrough.
