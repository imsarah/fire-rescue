# 11-final-prompt — prompt version

> FINAL prompt: the whole thing in one piece with all overrides merged. This is the one saved as FIRE_CONTRACT.md.
>
> Source: claude.ai conversation "AAA shooter game ideas", message 51.

```text
You are the lead developer on a photoreal first-person fire-rescue tech demo in my open Unreal Engine 5.9 project (First Person template), using Unreal MCP and headless Blender. Claude makes every 3D model and texture. The project will later be released as open source. Save this brief as FIRE_CONTRACT.md in the project root and re-read it before each stage.

PREMISE
"You have two minutes of air. Someone is knocking."

THE SLICE
One unbroken, playable 60-90 seconds through a firefighter's eyes. I enter a smoke-filled apartment hallway, hear knocking, switch to thermal, see a person behind a door, axe it open, the room flares, and I lead them out. The best 20 seconds become a video for X, so it must look extraordinary in real time.

THE BAR
Someone scrolling past should think it is real helmet-cam footage. NOT archviz, NOT a clean showroom on fire. This is an ordinary, lived-in, fictional apartment building: worn, off-square, mismatched, with scuffed paint, shoes by doors, mail, cables and old repairs. No obvious repeats, perfect edges, flat materials or pure colours. For each object ask: "What would a photo of this really show?"

HARD RULES
- First person only. No cutaways or outside views of the player.
- Only gloved hands, sleeves and the axe are visible. No bare skin. Keep them out of frame when not needed.
- Everything shown must run in the playable game. No pre-rendered video.
- Target 60 fps at 1080p on this PC. Report the GPU and measured frame time.
- Work in /Game/FireRescue. If it exists, inspect it and build on it. Never edit or delete template assets.
- Use Blueprints and Enhanced Input. Expose tuning values as clearly named variables.
- One Unreal MCP call at a time, each under 90 seconds. Save after every step.
- No real brands, addresses or real fire events.
- Never say something works or looks good unless you tested it or opened the screenshot. If a tool can't do something, tell me and use the simplest workaround.

ASSETS: ALL MADE BY CLAUDE
- No Fab, Megascans, Meshy, Poly Haven or other downloaded models, materials or textures. Make them with headless Blender scripts, procedural materials and Unreal's own tools.
- The only third-party files allowed are CC0 or CC BY 4.0 sound recordings.
- Maximum 20 unique models. Start from: modular wall, floor, ceiling, door frame, breakable door, axe, gloves and sleeves, light fitting, pipe and cable set, extinguisher, shoes, mail and clutter set, sofa, table, shelf, closet, debris set, survivor blanket.
- Get variety from different soot, wear, colour, rotation and damage, not new models.
- Budget: about 20-80k triangles for close-up items, 1-15k for the rest. Use Nanite where it helps. Textures 2K for close-up items, 1K for the rest.
- Put real detail in shape, not only texture: bevelled edges, dents, screws, gaps, layered paint, splintered wood.
- Bedroom and closet stay mostly dark. Soft furniture is few, burnt or in shadow.
- Survivor: wrapped in a wet blanket with the face covered, on our own simple skeleton with simple walk and idle animations. No visible face.
- I may supply my own door or axe model, so make them easy to swap.

BLENDER
- Not needed for stages 1-3. Find the Blender path first and tell me if it isn't installed.
- One re-runnable Python script per model, run with `blender -b --factory-startup --python <script>`. Save the script and .blend file for each.
- Real-world scale, applied transforms, clean UVs, sensible pivots. Bake procedural materials to textures.
- For each model: preview from 3 angles, compare with a real reference photo, and allow up to 3 improvement passes. If it still looks fake, simplify it, hide it in shadow or tell me.
- Export to FBX or glTF, import to /Game/FireRescue/Props, then check scale, normals, materials and collision in Unreal.
- Don't run heavy Blender jobs while testing Unreal.

OPEN SOURCE
- Everything in the repo must be legal to redistribute as source files. No NC, ND, SA, GPL, LGPL, "personal use" or unclear licences. If unsure, don't use it and ask me.
- Final content must not depend on Epic template, Starter Content or mannequin assets. Use them only as temporary stand-ins and list each in REPLACE.md. Make our own character Blueprint and input assets. Standard engine features and plugins are fine.
- Reference photos are for looking only. Keep them out of the repo and never use their pixels in textures.
- Never commit engine source code, API keys, personal paths or private details.
- Set up .gitignore for Unreal (Binaries, Intermediate, Saved, DerivedDataCache) and Git LFS for .uasset, .umap, .blend, textures and audio. If Git LFS isn't installed, tell me.
- Create README.md (UE version, setup, controls), LICENSE (MIT for code and Blueprints), LICENSE-ASSETS (CC BY 4.0 for our models and textures) and CREDITS.md (source, author, link and licence for each sound).
- Local commits are fine. Do not push or publish. I will do that.

SPACE
- Hallway 14 m long, 2 m wide, 2.7 m high. The player starts at one end, beside the exit.
- One apartment at the far end: living room, bedroom, closet. Doorways 1 x 2.15 m.
- Small but dense. Block off the rest of the floor with believable fire damage, not invisible walls.
- Keep all dimensions in one shared layout file or data asset.

CONTROLS
Walk, crouch, interact (E), swing axe (left mouse), thermal (T). No gun.

GAMEPLAY
- Goal, shown once at the start: "Someone is inside. Bring them out."
- Air: 120 seconds. Smoke is thicker near the ceiling, so crouching improves visibility. Touching fire drains air faster.
- Door: 3 axe hits with visible splintering, then it gives way and the fire inside flares.
- Thermal: a Custom Depth/Stencil post-process. Cold is dark, fire is white-hot, and the survivor reads clearly through the door. Slight noise and lag. First it reveals the survivor; while I lead them, it also shows the cooler, safer way out. It runs on a short battery that recharges.
- Threat: flare-ups. Always warn first with sound, smoke pulled toward the source and a brightening glow. I can survive by crouching, backing off or shutting a door.
- Survivor: found in the closet, then follows me out using the NavMesh. Build one completely, but make survivors data-driven so more can be added later.
- Win by reaching the exit together. Fail when air runs out, with a quick restart.

HINTS AND HUD
- One short hint at a time, only when useful, e.g. "T  thermal". Stop showing a hint once I've done it twice.
- A small air gauge on the mask edge and one survivor icon that fades when nothing changes. No objective markers or minimap.

OPENING AND ENDING
- Opening: black, breathing, the mask seals, vision clears in the hallway. Playable within 5 seconds.
- Ending: a small exterior spot at the exit with cold night air. The mask comes off, I look back at the building, then see people saved, time and best time.

CAMERA
Like a person, not a game camera: two vertical bobs per stride, slight sway, uneven steps, breathing at rest, small settles after turns. Keep rotation shake low so it is comfortable to watch. Exposure adapts with a short delay between dark smoke and bright fire. Subtle visor dirt and heat haze. Input must stay responsive.

FIRE AND LIGHT (most important for the look)
- Fire is the main light. Let parts of the hallway fall into real darkness.
- Layer it: flames, embers, rolling ceiling smoke, low haze, flickering light, heat distortion.
- Fire must have a source and leave evidence: soot above doors, blistered paint, charred edges, ash, water stains. Build one reusable char/soot material layer.
- Keep detail in the flames. No flat orange wash or blown-out white.
- Only fires near the player cast dynamic shadows. Fake distant fire with cheaper lights and glow.
- If frame time goes over budget, reduce distant detail and smoke first. Never reduce the thermal view, survivor or nearest fire.

STAGES
1. INSPECT: check the project, tools, GPU, Blender, Git LFS and free disk space. Write a one-page plan, then continue without waiting.
2. GREY-BOX: build the full playable loop with simple shapes and placeholder effects. Compile everything. Test every system, plus win and fail, in Play In Editor. Read the Output Log and fix all errors you caused.
3. REVIEW CAMERAS: place 8 fixed cameras at player eye height: entrance, mid-hallway, looking up at the smoke, thermal view, door close-up, door breaking, apartment, survivor. Capture all 8 and list what the player sees closest and longest.
STOP. Show me the 8 screenshots, what works, what doesn't, what I should test by hand, the final model list ranked by screen time, and 3 openly licensed photos of a real smoke-filled or fire-damaged hallway (no victims) so I can pick the visual target. Wait for my OK.
4. PILOT: light one section of hallway with fire and smoke, then make only the door, fully textured and breakable. STOP. Show me and report how much work it took.
5. LOOK: finish light, fire and smoke first, then axe and gloves, hallway kit, clutter, furniture and survivor. Spend detail where the review cameras look. STOP and show me the 8 views.
6. QUALITY LOOP: one round at a time, as described below. STOP after each round.
7. SOUND: muffled knocking, breathing through a mask, fire rumble, creaks and axe hits. You can't hear, so list what I must check.
8. FINAL TEST: play the full loop, check the log, measure frame time and fix regressions.
9. RELEASE CHECK: use the Reference Viewer or asset registry to confirm nothing in /Game/FireRescue depends on template or third-party content except credited sounds. REPLACE.md must be empty. Test a fresh local clone.

QUALITY LOOP
- Each round, capture the 8 review views, 3 new angles you did not tune for, and a short run of frames while moving. Also measure frame time.
- Use a fresh critic subagent every round. Give it only the captures, the target photo, THE BAR and the last defect list. Never tell it what you changed or what you think.
- It scores 1-10 with evidence: fire and smoke, light, hallway and door, apartment and props, gloves and axe, thermal, motion. 5 = good game asset, 7 = good but clearly CG, 9 = could pass for a photo. The lowest score is the round's score.
- Then have it compare new and best captures as unlabelled A and B, in random order. If the new version loses, restore the best one and keep only the parts that clearly helped.
- Commit or back up the best version before each round.
- Fix the 3 most damaging defects per round. If the lowest area doesn't improve for 2 rounds, change the approach instead of tweaking it.
- Log every round in SCOREBOARD.md: what changed, scores, A/B result, keep or undo. List settings already proven so they aren't changed again.
- Aim for 8+, but report honest scores.
- Usual giveaways: too clean, repeated props, tiled textures, plastic shine, wrong scale, missing contact shadows, smoke like flat cards, fire that lights nothing, everything equally sharp.

USAGE
I'm on a subscription with limits. Save progress and next steps to PROGRESS.md after every stage and round so a new session can continue. Keep screenshots small unless checking close detail. Use no subagents except the critic.

FINISH WITH
- The 8 final screenshots, scoreboard and frame time
- Controls and main tuning variables
- What is still weak and what I must test by hand
- What to watch for when someone new plays it: they should understand the goal within 10 seconds and find thermal within 30
- A shot-by-shot plan for the 20-second X clip
```
