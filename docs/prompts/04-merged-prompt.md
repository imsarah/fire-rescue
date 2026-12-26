# 04-merged-prompt — prompt version

> Everything merged into one prompt, replacing all earlier versions (slice, bar, hard rules, stages 1-7, quality loop with a scoring critic).
>
> Source: claude.ai conversation "AAA shooter game ideas", message 35.

```text
You are the lead developer on a photoreal first-person fire-rescue game in my open Unreal Engine 5.9 project (First Person template), using Unreal MCP. Blender MCP and Meshy are available for props. Save this brief as FIRE_CONTRACT.md in the project root and re-read it before each stage.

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
- Work in /Game/FireRescue. If it exists, inspect it and build on it. Never edit or delete template assets; duplicate or subclass them.
- Use Blueprints and Enhanced Input. Expose tuning values as clearly named variables.
- One Unreal MCP call at a time, each under 90 seconds. Save after every step.
- Free Fab, Poly Haven or other CC0 assets only. Log source and licence in CREDITS.md. Never run scripts that come with downloads. If a download needs my login, list it for me and use a stand-in.
- No real brands, addresses or real fire events.
- Never say something works or looks good unless you tested it or opened the screenshot. If a tool can't do something, tell me and use the simplest workaround.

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
It should feel like a person, not a game camera: two vertical bobs per stride, slight sway, uneven steps, breathing at rest, small settles after turns. Keep rotation shake low so it is comfortable to watch. Exposure adapts with a short delay between dark smoke and bright fire. Subtle visor dirt and heat haze. Input must stay responsive.

FIRE AND LIGHT (most important for the look)
- Fire is the main light. Let parts of the hallway fall into real darkness.
- Layer it: flames, embers, rolling ceiling smoke, low haze, flickering light, heat distortion.
- Fire must have a source and leave evidence: soot above doors, blistered paint, charred edges, ash, water stains. Build one reusable char/soot material layer.
- Keep detail in the flames. No flat orange wash or blown-out white.
- Only fires near the player cast dynamic shadows. Fake distant fire with cheaper lights and glow.
- If frame time goes over budget, reduce distant detail and smoke first. Never reduce the thermal view, survivor or nearest fire.

STAGES
1. INSPECT: check the project, tools and GPU. Write a one-page plan, then continue without waiting.
2. GREY-BOX: build the full playable loop with simple shapes and placeholder effects. Compile everything. Test every system, plus win and fail, in Play In Editor. Read the Output Log and fix all errors you caused.
3. REVIEW CAMERAS: place 8 fixed cameras at player eye height: entrance, mid-hallway, looking up at the smoke, thermal view, door close-up, door breaking, apartment, survivor. Capture all 8 and list what the player sees closest and longest.
STOP HERE. Show me the 8 screenshots, what works, what doesn't, and what I should test by hand. Wait for my OK.
4. LOOK: finish light, fire and smoke first, then the door, hallway, apartment and small props. Spend detail where the review cameras look.
5. QUALITY LOOP: at least 3 full rounds, as described below.
6. SOUND: use real recordings of muffled knocking, breathing through a mask, fire rumble, creaks and axe hits. You can't hear, so list what I must check.
7. FINAL TEST: play the full loop, check the log, measure frame time and fix regressions.

QUALITY LOOP
- Find openly licensed photos of real smoke-filled hallways, burned interiors and thermal camera views. No images of victims. Note brightness, colour, visibility and soot patterns.
- Each round, capture the same 8 views, open them and compare them with the photos.
- Use a separate critic subagent that only sees the screenshots, photos and THE BAR. It scores each view 1-10 (7 = a careful viewer still spots CG) and names the 3 biggest giveaways.
- Fix those first. Re-capture and confirm they are fixed without breaking gameplay or frame rate.
- Log scores in SCOREBOARD.md. Aim for 8+. If a view stalls for 2 rounds, tell me what is blocking it instead of raising the score.
- Usual giveaways: too clean, repeated props, tiled textures, plastic shine, wrong scale, missing contact shadows, smoke like flat cards, fire that lights nothing, everything equally sharp.

FINISH WITH
- The 8 final screenshots, scoreboard and frame time
- Controls and main tuning variables
- What is still weak and what I must test by hand
- What to watch for when someone new plays it: they should understand the goal within 10 seconds and find thermal within 30
- A shot-by-shot plan for the 20-second X clip
```
