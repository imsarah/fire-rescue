# Progress log

UTC dates. Newest at the bottom.

## 2026-12-22 — the idea

In a claude.ai chat ("AAA shooter game ideas"), the game was chosen by elimination:

- Started from "a shooter with AAA graphics that goes viral on X".
- Rejected shooters, rejected several first-person ideas, kept the investigator shape.
- **"what about a game saving people from fire"** → *Search & Rescue*: a 10-minute
  first-person fire rescue in an apartment building, one burning hallway, thermal
  camera, axe, air tank, survivors to find and lead out.
- Decision: **Unreal Engine 5.9** (fire, smoke and lighting are the point), built by
  Claude Code through Unreal MCP.

## 2026-12-23 — the first prompt

- Prompt v1 asks for a grey-box vertical slice: hallway, one apartment, breakable
  door (3 axe hits), thermal post-process camera, air timer, one survivor, wind/fail.
- References collected: BACKYARD POV (contract), then the Squirrel View artifact.
- The prompt is reworked twice: BACKYARD POV's contract format (`02`), then a game
  design addendum after Squirrel View (`03`).

## 2026-12-24 — final prompt + first real run

- Prompt merged into one file (`04`), then improved with:
  - subscription rules: `PROGRESS.md`, stop after each stage (`05`);
  - headless Blender for props from stage 4 (`06`);
  - the Lace glove quality loop: fresh critic, blind A/B, weakest-area score,
    surprise angles, one target photo (`07`);
  - Fab/CC0 background assets allowed (`08`), then **overturned**:
    all models and textures made by Claude, max 20 models, door pilot first (`09`);
  - open-source release rules: MIT code, CC BY 4.0 assets, no Fab/Megascans/Meshy,
    no dependency on template/Starter Content/mannequin, Git LFS, LICENSE files (`10`).
- Final prompt `11` = `FIRE_CONTRACT.md` (11.5 KB).
- **Run started** — Claude Code (Opus 5.5, effort medium) on the work machine,
  Unreal MCP over the tailnet tunnel, executing **stages 1–3 only**:
  1. INSPECT project, GPU, Blender, Git LFS, disk;
  2. GREY-BOX the full playable loop and test it in PIE;
  3. place 8 review cameras, capture 8 screenshots, then STOP.
- Screenshots go to `shots/`; status notes in `PROGRESS.md`; raw CLI output in
  `run_stage123.out`.

## 2026-12-24 — stage 1 done; model correction

- First run (Claude Code 2.1.353) started and **finished stage 1** before being stopped:
  - GPU: **RTX 5070 12 GB**, 24 threads, 720 GB free on `G:`
  - UE 5.9 project `G:/UE5/FireRescue/FireRescue.uproject` (First Person template)
  - Blender 5.3 found at `C:/Program Files/Blender Foundation/Blender 5.3/blender.exe`
  - **Git + Git LFS not installed on the PC** — user must install Git for Windows
  - architecture written to `PLAN.md`; `PROGRESS.md` created
- The run was stopped: it resolved `--model opus` to `claude-opus-5-5`. After
  `claude update` (2.1.353 → **2.1.358**) the `opus` alias resolves to
  **`claude-opus-5-6`**; verified with `--output-format json`.
- Run 2 started with Opus 5.6 medium, resuming at stage 2.


## 2026-12-25 — stages 2–3: grey-box and review cameras

- Stage 2: playable grey-box. Map `/Game/FireRescue/Maps/L_FR_Apartment`; everything
  built by Python scripts run inside the editor (`fr_10` … `fr_90`), all under
  `/Game/FireRescue`. A bot played it in PIE: win, fail + restart, the 3-hit door,
  thermal + battery, the flare (stand / crouch / back off / close the door), fire
  contact, survivor follow, the ending.
- Stage 3: eight fixed review cameras plus the data asset that holds them; screenshots
  in `shots/`. The user picked the visual target: **photo A**, a soot-lined corridor
  (Wikimedia Commons, CC BY 3.0) — soot as a horizontal band, sharp line at chest
  height, thin vertical drips below it.

## 2026-12-25 — stage 4: door pilot (approved)

- One lit hallway section and one fully textured door, to prove the pipeline before
  the full look pass.
- Door `SM_FR_Door`: 48k triangles, 14 break pieces (99k total), 2K textures. Hit 1
  cracks, hit 2 opens a hole and wakes the apartment fire, hit 3 breaks the door.
- Frame time 9.5–10.5 ms median (GPU 7.3–8.0 ms), bot win 38.3 s.

## 2026-12-25 — stage 5: the look

- Fire, smoke rolling at the ceiling, soot materials, the hallway kit (walls, floor,
  ceiling, trim, pipes, lights, debris), interior doors, weak helmet lamp, axe, gloves,
  furniture, the survivor in the closet — all from headless Blender scripts and Unreal
  materials.
- Look-check captures showed the look; the quality loop then took over.

## 2026-12-25 → 26 — Loop A: the quality loop (baseline 1 → 5.5)

- First round: every area scored, the weakest set the round score, blind A/B against
  the best version so far, keep or undo. The ledger is in `scoreboard.md`.
- **Survivor** was the anchor: an own sculpt read as a mannequin (1 → 3). Switched to
  **MakeHuman / MPFB2** (CC0). The first three MakeHuman attempts *lost* the blind A/B
  (3 vs 5): doll-like face, helmet hair. Then the *staging* changed — sitting on two
  travel cases, turned 26° away, a bigger, thicker blanket, fists inside it, a hood
  over the face — and it won 60%, new best 5.5. The face stays covered: the contract
  says "wrapped in a wet blanket with the face covered … no visible face".
- **Axe + glove** 2 → 6: bigger, worn axe head; baggy oversized gloves instead of
  tight ones; sleeve folds.
- **Thermal** 4 → 6: a real thermal look through the door; lens and battery HUD.
- **Fire/smoke, hallway, sofa, walls** each got their round; per-surface noise was cut
  back after the "too fake / too much noise" feedback.

## 2026-12-26 — stage 6: quality rounds, frozen at 6

- Ten consecutive rounds won (S30–S39): door tears in layers, the face cloth as a
  bound towel, looser gloves, a cleaner axe edge, charred wood with ash and embers, a
  checked blanket, a stamp removed from the floor. Motion frames entered the scoring
  for the first time (7).
- Best round score **6.5** (r51b); survivor **79,184 triangles** (under the 80k cap);
  frame time 11.4–12.0 ms median, worst 15.1 ms.
- Then two rounds on the survivor split 53% / 47% — the critic was guessing. **Froze
  the look at 6** and moved to sound.

## 2026-12-26 — stage 7: sound

- 32 clips, all CC0 1.0 (BigSoundBank, OpenGameArt; per-file credits in `credits.md`),
  cut, layered and levelled by a Python script; a few synthesised (thermal on/off,
  low-air buzzer, regulator hiss).
- Loudest event −7.1 dBFS (door break), no clipping; each trigger audible; 24 s fire
  loop; knocking attenuates over distance; bot win 37.6 s.

## 2026-12-26 — Loop B: the whole-run pass

- A fresh critic watched the full run with sound: **4.5** ("past a glance, is this a
  photo? — no"). Light 7, fire+smoke 6.5, hallway+door 6.5, survivor 4.5, gloves+axe 5.
- Flow fixes from the review: the door-break flare warning went 0.8 → 2.2 s, the "get
  low" prompt no longer missed, no flare after the run ends, the "E door" prompt no
  longer flickers, knocking stops once the survivor sees you, the ending turns back
  earlier so the survivor is in frame.
- Full run with sound: 61–64 s.

## 2026-12-26 — gameplay video

- 1080p60 H.264 + AAC capture (74 MB), a 720p30 share cut (6.1 MB, 72.4 s).
- Known: a ~0.1 s stutter at 30.6 s, before entering the apartment, in both takes.

## 2026-12-27 — bed and sofa rebuilds (user feedback)

- The user asked for a more realistic bed and said the sofa looked fake. The blind
  critic preferred the rebuilt bed by 93%: **bed 4 → 7** (29,257 triangles, 2K
  textures) — chipped steel-tube frame, bolts, rubber feet, a 6 cm sag, creased
  sheet, flattened seamed pillow, bunched wool blanket.
- The sofa took four tries (two wins at 62% and 60%), the fourth kept: sofa round
  score **5.5** (30,347 triangles) — stuffed cushions with piping, a sitting dent, a
  torn arm showing foam, cloth turning from clean to black char.
- Both rounds were captured in the web copy (the editor was on it at the time), then
  copied into the main project and the eight review cameras re-shot.

## 2026-12-27 — video 2, docs refresh

- Same game, new 1080p60 H.264 + AAC capture (79 MB, 73.5 s) and a 720p60 share cut
  (22.8 MB, 73.5 s) — human-paced bot, win at 64.0 s, the new sofa and bed in shot.
  The 0.1 s stutter did not come back.

## 2026-12-27 — browser (Wasm) build: packaged and playable

- The launcher's Wasm module (4.6 GB, 16,305 files) finished installing once the
  editor was closed. `BuildCookRun` for Wasm Shipping took 4m14s, 0 errors →
  `FireRescueWebOut` (64 files, 384 MB).
- First boot in Edge 159 (WebGPU on): everything ran — HUD, air timer, fail screen —
  except the whole 3D view was solid magenta.
- **Cause:** `M_FR_PP_Smoke` and `M_FR_PP_Thermal` call a 3-argument
  `SceneTextureLookup()` that exists only on the desktop shading path; on WebGPU the
  shader compiled to an empty one and both run every frame. **Fix:** two WebGPU-safe
  variants of those materials in the web copy only (`tools/web/fix/web_01_postprocess.py`).
- Verified in Edge at 1600×900 with real key + mouse input: full rescue to "People
  saved 1 of 1", thermal shows the survivor behind the door, 60 fps steady (worst
  frame 67 ms). Still weak: flat orange-brown right at the fires; thin lines on the
  door in thermal; sound and Chrome not tested.

## Status (2026-12-27)

- [x] Stage 1 (inspect) — RTX 5070 12 GB, Blender 5.3
- [x] Stage 2 (grey-box, bot-tested)
- [x] Stage 3 (8 review cameras) — user picked target photo A
- [x] Stage 4 (door pilot)
- [x] Stage 5 (look)
- [x] Stage 6 (quality loop) — frozen at round score 6 (best 6.5)
- [x] Stage 7 (sound) — 32 CC0 clips
- [x] Loop B (whole-run flow)
- [x] Gameplay video (video 2, 73.5 s 1080p60 + sound)
- [x] Bed and sofa rebuilds after user feedback
- [x] Browser (Wasm) build — plays start to ending in Edge on the PC; hosted: see README
- [ ] Listening test by a person (10-point check list)
- [ ] Git + Git LFS in the Unreal project, fresh-clone release check
- [ ] Stage 8 final test on the finished build, Stage 9 release check

## Open questions / knobs

- The game is 60–90 s, not the 20 minutes of the original daydream: that needs a new
  contract, 6–10 rooms, 3–5 survivors, spreading fire and air systems, 15–25× the
  content.
- Frame-time outliers: one 17–21 ms frame in early runs, cause unknown.
- Sound has never been checked by a human ear; walking bob and door-break feel have
  not been played by a person either.
