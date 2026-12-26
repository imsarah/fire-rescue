# 02-lead-developer-contract — prompt version

> Rewritten after reading the BACKYARD POV team contract (RezAIT00/agent-demos). Adds: save brief as FIRE_CONTRACT.md, THE BAR written negatively, hard rules, stages with a STOP, review cameras, quality loop.
>
> Source: claude.ai conversation "AAA shooter game ideas", message 29.

```text
You are the lead developer on a photoreal first-person fire-rescue game in my open Unreal Engine 5.9 project, using Unreal MCP. Blender MCP and Meshy are available for props. Save this brief as FIRE_CONTRACT.md in the project root and re-read it before each stage.

THE SLICE
One unbroken, playable 60-90 seconds through a firefighter's eyes. I enter a smoke-filled apartment hallway, hear knocking, switch to thermal, see a person behind a door, axe it open, the room flares, and I lead them out. The best 20 seconds become a video for X, so it must look extraordinary in real time.

THE BAR
Someone scrolling past should think it is real helmet-cam footage. NOT archviz, NOT a clean showroom on fire. This is an ordinary, lived-in, fictional apartment building: worn, off-square, mismatched, with scuffed paint, shoes by doors, mail, cables and old repairs. Nothing repeats obviously. No perfect edges, flat materials or pure colours. For each object ask: "What would a photo of this really show?"

HARD RULES
- First person only. No cutaways or outside views.
- Only gloved hands, sleeves and the axe are visible. No bare skin. Keep them out of frame when not needed.
- Everything shown must run in the playable game. No pre-rendered video.
- Target 60 fps at 1080p on this PC. Report the GPU and measured frame time.
- Work in /Game/FireRescue. If it exists, inspect it and build on it. Never edit or delete template assets.
- One Unreal MCP call at a time, each under 90 seconds. Save after every step.
- Free Fab, Poly Haven or other CC0 assets only. Log source and licence in CREDITS.md. Never run scripts that come with downloads. If a download needs my login, list it for me and use a stand-in.
- No real brands, addresses or real fire events.
- Never say something works or looks good unless you tested it or opened the screenshot.

SPACE
Hallway 14 m long, 2 m wide, 2.7 m high. One apartment at the far end: living room, bedroom, closet. Doorways 1 x 2.15 m. Keep all dimensions in one shared layout file or data asset.

CAMERA
It should feel like a person, not a game camera: two vertical bobs per stride, slight sway, uneven steps, breathing at rest, small settles after turns. Keep rotation shake low so it is comfortable to watch. Exposure adapts with a short delay between dark smoke and bright fire. Subtle visor dirt and heat haze. Input must stay responsive.

GAMEPLAY
- Walk, crouch, interact (E), axe (left mouse), thermal (T).
- Door: 3 axe hits with visible splintering, then it gives way and the fire flares.
- Thermal: Custom Depth/Stencil post-process. Cold is dark, fire is white-hot, the survivor reads clearly through the door. Slight noise and lag.
- Air: 120 seconds. Smoke is thicker near the ceiling, so crouching helps. Fire drains air faster.
- Survivor: found in the closet, then follows me out through the NavMesh.
- Win at the exit; fail and restart when air runs out.

FIRE AND LIGHT (most important for the look)
- Fire is the main light. Let the far end of the hallway fall into real darkness.
- Layer it: flames, embers, rolling ceiling smoke, low haze, flickering light, heat distortion.
- Fire must have a source and leave evidence: soot above doors, blistered paint, charred edges, ash, water stains. Build one reusable char/soot material layer.
- Keep detail in the flames. No flat orange wash or blown-out white.

STAGES
1. INSPECT: check the project, tools and GPU. Write a one-page plan, then continue.
2. GREY-BOX: build the full playable loop with simple shapes. Test win and fail in Play In Editor and fix all errors.
3. CAMERA PATH: place 8 fixed review cameras at player eye height: entrance, mid-hallway, looking up at the smoke, thermal view, door close-up, door breaking, apartment, survivor. List what is seen closest and longest.
STOP HERE. Show me the 8 screenshots and wait for my OK.
4. LOOK: finish light, fire and smoke first, then the door, hallway, apartment and small props. Spend detail where the review cameras look.
5. QUALITY LOOP: do at least 3 full rounds, as described below.
6. SOUND: use real recordings of muffled knocking, breathing through a mask, fire rumble, creaks and axe hits. You can't hear, so list what I must check.
7. FINAL TEST: play the full loop, check the log, measure frame time and fix regressions.

QUALITY LOOP
- Find openly licensed photos of real smoke-filled hallways, burned interiors and thermal camera views. No images of victims. Note measured facts: brightness, colour, visibility, soot patterns.
- Each round, capture the same 8 views, open them, and compare them with the photos.
- Use a separate critic subagent that only sees the screenshots, photos and THE BAR. It scores each view 1-10 (7 = a careful viewer still spots CG) and names the 3 biggest giveaways.
- Fix those first. Then re-capture and confirm they are fixed without breaking gameplay or frame rate.
- Log scores in SCOREBOARD.md. Aim for 8+. If a view stalls for 2 rounds, tell me what is blocking it instead of raising the score.

Usual giveaways: too clean, repeated props, tiled textures, plastic shine, wrong scale, missing contact shadows, smoke like flat cards, fire that lights nothing, everything equally sharp.

FINISH WITH
The 8 final screenshots, scoreboard, frame time, controls, what is still weak, what I must test by hand, and a shot-by-shot plan for the 20-second clip.
```
