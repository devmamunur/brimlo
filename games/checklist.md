# 10-minute test

Which game to pick: `/pick-game` (points 0–10, new rules 31 Dec 2026). The old scoring list is in `archive/2026-12-31-old-game-picking/checklist.md`.

**Browser game:** open it in Chrome, press play, check sound, smoothness, and that your progress saves. Play one upgrade. Then the OBS check.

## Mac test (10 minutes)

1. **Start in CrossOver Steam** (the main way, Mamunur 25 Oct 2026: it often runs smoother than Mac Steam; Seabun failed on Mac Steam but runs in CrossOver). Use Mac Steam only if CrossOver has problems.
2. Problems in CrossOver? Check the CodeWeavers compatibility DB for tips.
3. CrossOver → Windows Steam → install → launch.
4. Play one upgrade loop. Check sound and mouse.
5. OBS: is the game window captured? Is the mic on its own track?
6. **Game crashes on launch?** CrossOver → Quit All Applications → Bottle → Graphics: try **DXMT** (fixed I Am Plague), then D3DMetal, DXVK, WineD3D. Max 30 minutes, then drop it.
6b. **Game starts, but the 3D world is blank / all one colour (menus and text work)?** Often a **Godot** game (folder has a `.pck` file and `libgodot…dll`) trying Vulkan, which fails on the Mac (log `%APPDATA%\<Game>\logs\godot.log`: "Couldn't create Vulkan graphics pipelines"). Fix (Peel These Walls, Tue 22 Dec 2026, worked first try): CrossOver → Quit All Applications → bottle **Graphics: D3DMetal** → Steam → game → Properties → Launch Options: `--rendering-driver d3d12` → Play **from Steam**. Still blank → `--rendering-driver opengl3`. (Mailed It, also Godot, ran on D3D12 too.)
7. Pass → write "CrossOver ✅ [date] + graphics mode" in [backlog.md](backlog.md). Fail → write ❌ and why.
