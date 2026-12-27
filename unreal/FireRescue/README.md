# Fire Rescue

A 60-90 second first-person fire rescue for Unreal Engine 5.9. "You have two minutes of air. Someone is knocking."

You enter a smoke-filled apartment hallway, find the person behind the door with a thermal camera, axe the door open, survive the flare and lead them out.

## Setup

1. Install Unreal Engine **5.9**. Everything else — the map, meshes, textures, materials, sounds and the nine Blueprints — is in this repository (no Git LFS, no template or marketplace content).
2. Open `FireRescue.uproject` in the editor. The first start compiles shaders and can take a while.
3. The project starts on `/Game/FireRescue/Maps/L_FR_Apartment` (`EditorStartupMap` and `GameDefaultMap` are set in `Config/DefaultEngine.ini`); press Play.
- Prefer to just play? The packaged build is in the [Releases](https://github.com/imsarah/fire-rescue/releases) of the parent repository.

- The thermal view needs `r.CustomDepth=3`, already set in `Config/DefaultEngine.ini`.
- Developed on an RTX 5070 (12 GB) at 1920x1080.
- Blender 5.3 is only needed to rebuild models, not to play.

## Controls

| Control | Key |
|---|---|
| Walk / look | WASD / mouse |
| Crouch (toggle) | C or Left Ctrl |
| Interact | E |
| Swing axe | Left mouse |
| Thermal | T |
| Restart (end screens) | R |

## Tuning

All values are Blueprint variables in the `Tuning` categories.

| Where | Variables |
|---|---|
| `BP_FR_Character` | `AirMax`, `FireDrainMultiplier`, `LowAirSeconds`, `ThermalBatteryMax`, `ThermalRechargePerSecond`, `WalkSpeed`, `CrouchSpeed`, `BobHeight`, `BobSway`, `MaxRoll`, `HelmetLampIntensity`, `HintDelay`, `WarnHintRange`, `EndingTurnDelay`, `StepVolume` |
| `BP_FR_Fire` | `FlareRadius`, `FlareAirLoss`, `SafeHeadHeight`, `WarnDuration`, `FlareIntervalMin`, `FlareIntervalMax`, `RumbleVolume` |
| `BP_FR_BreakableDoor` | `HitsToBreak`, `BreakImpulse`, `BreakFlareWarn`, `DoorMeshOverride` (your own door model) |
| `BP_FR_Survivor` | `Data` (a `PDA_FR_SurvivorData` asset per person: walk speed, follow distance, knocking), `CoughGapMin`, `CoughGapMax` |
| `DA_FR_Layout` | All building dimensions |

## Source files

- `Tools/`: scripts that build the Blueprints, materials and level, plus the play-test bot.
- `Tools/blender/`: one script per model. `SourceArt/`: the .blend files.
- `Tools/audio/`: builds every sound from the credited recordings.

## Licences

- Code, scripts and Blueprints: MIT (`LICENSE`).
- Our models, textures and sounds: CC BY 4.0 (`LICENSE-ASSETS`).
- Sound recordings and the survivor's MakeHuman parts: CC0, listed in `CREDITS.md`.
