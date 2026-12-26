# 01-first-ue-prompt — prompt version

> First prompt, written after the game idea was chosen (fire rescue) and after the Unreal-vs-Three.js decision. Scope: one grey-box vertical slice in the UE 5.9 First Person template.
>
> Source: claude.ai conversation "AAA shooter game ideas", message 27.

```text
You are working in my open Unreal Engine 5.9 project (First Person template) through the Unreal MCP tools.

GOAL
Build a grey-box vertical slice of a first-person fire-rescue game. I play a firefighter who enters a smoke-filled hallway, hears knocking, finds a survivor with a thermal camera, axes the door open and leads them out. It should take 60-90 seconds to play. This pass is about gameplay, not final art.

BEFORE BUILDING
1. Inspect the project: the first-person character, game mode, controller, input assets, maps and enabled plugins.
2. Give me a short plan, then continue without waiting.

RULES
- Put all new work in /Game/FireRescue. Don't edit or delete template assets; duplicate or subclass them.
- Use Blueprints and Enhanced Input. No paid assets or new plugins.
- Run MCP calls one at a time and keep each under 90 seconds. Save after each stage.
- Expose tuning values as variables with clear names.
- If a tool can't do something, tell me and use the simplest workaround. Never claim something works without testing it.

LEVEL: L_FireSlice (units in cm)
- Hallway: 1400 long, 200 wide, 270 high. Player starts at one end, beside the exit.
- One apartment off the far end: living room, bedroom and closet.
- Doorways: 100 x 215. Everything at real-world scale.
- Dark, with orange firelight as the main light source and a few dim emergency lights.

SYSTEMS, IN THIS ORDER
1. Player: no rifle. Walk, crouch, interact (E), swing axe (left mouse), toggle thermal (T).
2. Breakable door: takes 3 axe hits, with a visible change on each hit. On the third it breaks open and the fire inside flares up for 1 second.
3. Thermal camera: a post-process material using Custom Depth/Stencil. Cold areas are dark blue, fire is orange-white, and the survivor is bright and visible through the door and walls. Add slight noise and a short switch-on transition.
4. Fire and smoke: simple Niagara placeholders plus flickering lights and volumetric fog. Three fire points switch on over time. Smoke is thicker near the ceiling, so crouching improves visibility. Touching fire drains air faster.
5. Air supply: 120 seconds, shown on a minimal HUD. At zero, the player fails.
6. Survivor: a mannequin in the closet. Spatial knocking plays every few seconds until they are found; if no suitable sound exists, leave a clearly named slot and add a visual cue. Interact makes them follow the player using the NavMesh.
7. Ending: reaching the exit with the survivor shows "1 of 1 rescued" and the time. Failing shows a restart option.

TEST
- Compile every Blueprint and fix all errors and warnings you caused.
- Run Play In Editor and check the Output Log.
- Test each system, plus the full win and fail paths. List anything you couldn't test yourself.
- Take screenshots of the hallway in normal view, the same view in thermal, the door breaking and the apartment. Look at them and fix obvious problems with scale, darkness or readability.

FINISH WITH
- What works, what doesn't and what I need to test by hand
- The controls and the main tuning variables
- The 3 changes that would most improve a 20-second video clip

Stop there. Don't start on final art.
```
