# Playing FireRescue in a browser (UE 5.9 Wasm export) — guide for later

> **Current state, 2026-12-27:** the web build exists and plays from start to ending in Edge on the gaming PC (deferred
> web renderer; on the forward fallback only the hallway, mouse look and thermal were checked). Start it with `G:/UE5/FireRescueWebOut/Play_FireRescue.bat`. It is not hosted anywhere. Not tested: sound,
> Chrome, other computers. Visual Studio and a C++ class were not needed: the content-only project packages as it is.

Status: **built and playable locally, not hosted** — sections 1 to 6 were written before the build, as a checklist. UE 5.9 (10 Dec 2026) added an
experimental web target: WebAssembly (`Wasm` platform) + WebGPU. No third-party plugins. Chrome on
Windows is the reference browser; iPhone / Android work where the browser has WebGPU.
Sources: Epic "Packaging your project for WebAssembly" + release notes + TweakTown / Wccftech coverage.

## What it costs you
- One-time setup on the gaming PC: **Git**, **Visual Studio with the C++ workload**, **Emscripten SDK
  6.0.10 exactly** (a few GB, mostly downloading).
- The game renders with the **mobile renderer** for web builds: **no Nanite, no virtual shadow maps,
  no hardware ray tracing**. Expect a different, simpler look from the desktop build — plan a small
  lighting pass for the web build (do it on a copy of the project, never on the main one).
- Experimental: hotfixes may change details. Test on a copy.

## 1. Prerequisites (PC)
1. Install **Git for Windows** (needed for emsdk, and gives the project version control at last).
2. Install **Visual Studio** (Community) with the **Desktop development with C++** workload.
3. Install **Emscripten SDK 6.0.10** — type the version, do NOT use `latest`:
   ```shell
   git clone https://github.com/emscripten-core/emsdk C:\emsdk
   cd C:\emsdk
   emsdk install 6.0.10
   emsdk activate 6.0.10 --permanent
   ```
   `--permanent` sets `EMSDK` / `EMSDK_NODE` / `EMSDK_PYTHON` and adds emsdk to your PATH. Then
   **sign out and back in** (or open System Properties > Environment Variables > OK), quit the
   Epic Launcher and Visual Studio fully, and reopen the editor.
4. Verify: editor **Platforms > SDK Management > Wasm** should show 6.0.10 for allowed + installed, or
   from a command prompt in `C:\Epic Games\UE_5.9`:
   ```shell
   Engine\Build\BatchFiles\RunUAT.bat Turnkey -command=VerifySdk -platform=Wasm
   ```
   → `Status=Valid`, `Current_Sdk=6.0.10`. If a build fails SDK validation, an old `EMSDK` variable is
   pointing at another version — set `WASM_EMSDK_ROOT` to the 6.0.10 folder (it wins over `EMSDK`).

## 2. Make the project web-capable (on a COPY)
1. Copy the project folder (e.g. `G:/UE5/FireRescueWeb`). Never convert the main project in place.
2. Web packaging needs a **C++ project**; a Blueprint-only project needs one empty C++ class:
   **Tools > New C++ Class** (any name, e.g. `FireRescueWeb`). Preview 2 relaxed this; Epic's guide
   still asks for it, so add it either way.
3. Keep `AllToolsets` (editor AI tooling) editor-only — the .uproject entry should read:
   `{ "Name": "AllToolsets", "Enabled": true, "TargetAllowList": [ "Editor" ] }`
   (the MCP server can add AllToolsets without that line — check the file).

## 3. Project settings — Project Settings > Platforms > Wasm (Web)
Saved in `Config/DefaultEngine.ini` under `[/Script/WasmTargetPlatform.WasmTargetSettings]`:
- **Page Title**: `FireRescue`
- **Start Mode**: **Click** — a click also lets sound start (browsers block audio until a click/key).
- **Mobile Devices**: Block (desktop-only slice) unless you want phones too.
- **Required Texture Features**: default BC (desktop GPUs) — phones mostly need ASTC (second cook,
  `-cookflavor=ASTC`).
- **Target Mobile Deferred Tier**: leave on unless you want a smaller cook (forward only).
- **Page Args**: keep the defaults (they stop the browser thread limit being hit).
- **Inject Isolation Headers** (Data Cache): only for hosts that can't send headers (e.g. GitHub Pages).

## 4. Package
- Build target **Shipping**, platform **Wasm**, from the editor's Platforms menu or the standard
  `RunUAT BuildCookRun ... -platform=Wasm -clientconfig=Shipping` (check the docs page for the exact
  flags at that time — it is experimental and has changed between previews).
- Output: a `Wasm` folder; `index.html` sits at its top level.

## 5. Host it
- Needs **HTTPS** + **cross-origin isolation headers** (COOP `same-origin`, COEP `require-corp`) so the
  page can use SharedArrayBuffer. If the host can't send headers, either turn on *Inject Isolation
  Headers* (browser-side service worker) or host elsewhere.
- Options: **itch.io** (zip with `index.html` at the top, tick "This file will be played in the
  browser"; or `butler push <Out>\Wasm <user>/fire-rescue:html`), or a static host (Cloudflare Pages
  with a `_headers` file), or a tailnet-only host for private testing.
- Check: open in Chrome, F12 → console context **index.html** → `crossOriginIsolated` must be `true`.

## 6. Web-build look pass (expect this)
- Nanite / virtual shadow maps / hardware ray tracing are unavailable → check shadows, bounce light,
  the thermal effect, the HUD text and frame time on the web target.
- Budget: aim for the same 60 fps feel; water down shadows/smoke first, keep the soot band + lamps.
- Known gotchas from Epic: phones mostly mobile-forward; iPhone single-threaded; on iOS 26 turn off
  *Audio Thread (single-threaded)* in Wasm settings (Threading and Sound > iOS).

## Checklist when you decide to do it
- [x] Git, emsdk 6.0.10 and the Wasm module installed on the PC (VS not installed; SDK check still to run)
- [x] Copy of the project created (no C++ class needed)
- [x] Wasm settings set (title, Click start, Block phones)
- [x] Shipping Wasm build packaged
- [ ] Hosted with HTTPS + isolation headers; `crossOriginIsolated === true`
- [ ] Web look pass on the copy (round 1 done: magenta fixed, desktop untouched; colour near the fires still flat)

## The launcher's real path, already done (only needed again after a reinstall)
- No "Options" item exists in the Epic Games Launcher 0.139: open **Develop > Tools**, click the
  three-dot next to the Unreal Engine 5.9 Launch button -> **Manage modules and plugins**. The
  dialog has Modules and Plugins tabs; scroll to **TARGET PLATFORM** and the card is called
  **platform_Wasm** (4.6 GB, toggle switch).
- Toggle platform_Wasm ON, then press the blue **Modify** button (nothing is applied until Modify).
- If the Unreal Editor is open you get the error toast "Couldn't change the components of Unreal
  Engine 5.9.0: An Unreal Editor is using these files. Close it and try again." — the editor has to
  be closed (the dialog also closes when the launcher loses it... so do it in this order: close the
  editor first, then open the dialog).
- Everything can be driven without a remote-desktop tool: PowerShell (spawned from Unreal's Python
  or any shell on the PC) can screenshot the desktop (System.Drawing CopyFromScreen, needs
  SetProcessDPIAware) and click with user32 SetCursorPos/mouse_event, and read/toggle controls with
  UI Automation (UIAutomationClient). Notes: screen is 2560x1440 with DPI awareness; PS without DPI
  awareness reports 2048x1152 (virtualised). CEF buttons expose TogglePattern (platform_Wasm) and
  InvokePattern (Modify). Helper scripts used: tools/web_install_wasm*.ps1,
  tools/web_quit_and_watch*.py (log in Saved/web_install*.log on the PC).

## If the 3D view is solid magenta (fixed 2026-12-27)
- **Cause:** a post-process material with a Custom node that calls `SceneTextureLookup(uv, id, filtered)`. That version
  exists only on the desktop shading path. For the web the shader fails, the packager replaces it with an empty one and
  still reports success.
- **Fix:** call `SceneTextureLookupCommon(Parameters, uv, id, filtered)`. It works on desktop and web. Do not read GBuffer
  textures (world normal, base colour) either: the forward web renderer has none. Thermal now gets its normal from depth.
- **How to spot it:** search the package log for `stub`. The warning appears only the first time a shader is compiled; later
  packages take it from the cache without a word.
- **Script:** `tools/web/fix/web_01_postprocess.py`, run on the web copy with
  `UnrealEditor-Cmd <project> -run=pythonscript -script=<file> -AllowCommandletRendering` (it fails with `-nullrhi`).
- **After copying the desktop project again**, run that script again: the desktop materials still use the old call.

## Testing the web build
- `?tier=forward` or `?tier=deferred` picks the renderer; `?debug=1` shows an overlay with frame rate and engine lines.
- `tools/web/test/cdp.js` plays the page through Edge's remote debugging port and saves screenshots and the console log. Use
  a throwaway browser profile with `--disable-extensions --disable-sync`, otherwise Edge pulls in your own extensions.
- Quick test packages can skip Brotli with `"-AdditionalPackageOptions=-WasmNoBrotli"` (not tried yet).
