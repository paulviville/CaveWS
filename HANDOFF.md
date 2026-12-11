# Handoff

State on 2026-12-11. Rules and goals are in [CLAUDE.md](CLAUDE.md). Claude's memory stays on
the development PC, so what a new machine needs to know is here.

## Resume on the CAVE machine

1. `python setup.py`. It must report no `FAIL`.
2. A warning about the VRPN relay means no head tracking: start the relay (WebSocket,
   `ws://localhost:8000`).
3. Run the stereo test below. It is the next thing to do.

## Next: stereo test on the CAVE

The scheduler has only run on a 60 Hz desktop monitor, never on the 120 Hz CAVE.

Opening the page joins the shared instance on `wss://icos.univ-reims.fr` (last line of
`CaveTest/renderWorker.js`) and adds an avatar there. Fine for a normal run; comment the line
out, without committing, to test alone.

1. Stop anything on port 8123, then `python CaveTest/stereoTest/server.py`.
2. Open http://localhost:8123/CaveTest/?ramp in Chrome. Allow the popup, then click inside
   the CAVE window to send it full screen on its display (allow window management).
3. The user, glasses on: **O** swaps the eyes, **M** marks each moment the depth looks wrong.
   About 4.5 minutes; details in `CaveTest/stereoTest/README.md`.
4. `python CaveTest/stereoTest/analyze.py` reads the newest log.

Read the result in this order:

| Look at | Expected | Otherwise |
| --- | --- | --- |
| `canvas` / `resize` | 7200 x 1500 | wrong display, or not full screen (see `windows` in `caveConfig.js`) |
| `rateMismatch` event | absent | display or Chrome is not at 120 Hz; the rest is meaningless |
| `rep/s`, `drop/s` at load 0 | about 0 | scheduling problem unrelated to GPU cost |
| `gpu` per load level | under 8.3 ms | the first level above it is the GPU budget |
| `marker` events | none, or only near repeats | markers without repeats: frames shown late without rAF noticing |

Occasional skipped or inverted frames are acceptable to the user; the scheduler must stay
based on `requestAnimationFrame`.

Logs are ignored by git. To keep one, copy it to `results/` in this repository and commit it.

### Desktop baseline (2026-12-09)

60 Hz, RTX 5000 Ada, 2560 x 1440 full screen: no repeat in steady state up to 8192
iterations/pixel (15.4 ms GPU). At 16384 (31 ms, twice the 16.7 ms budget) 32 fps and 8
repeats/s, recovering once the load stops. This says nothing about 120 Hz or the CAVE's
resolution.

## Code state

Nothing here was pushed by Claude; the user pushes.

**CaveJS** `8cd1fbf` — restructured; layout in `CaveJS/README.md`. `core/` has no three.js,
`render/three/` is the only place that imports it. Tests: `node --test test/` in CaveJS.

**CaveTest** `99815e0` — ported to the new CaveJS, with the stereo test kit in `stereoTest/`.
`CaveTest/CaveJS` is a copy: edit `CaveJS/` at the workspace root, then update it as CLAUDE.md
describes.

**Active configuration**: `caveConfig.js` (one window, three 2400 x 1500 viewports side by
side, frame sequential, 120 Hz). `caveConfigReims.js` (three windows, side-by-side stereo) is
loaded but not used for rendering.

## Open issues

1. **SyncModules pointer.** CaveTest commits `99f4ef6`, which lacks `Core/uuid.js` and
   `NoteModule.js`, both imported by SyncModulesViews: the app does not load with it. The user
   has `d24df3a` checked out, uncommitted, and it is theirs to commit. `setup.py` checks
   `d24df3a` out, so `CaveTest` shows as modified in git: leave it. Once CaveTest commits the
   pointer, remove `use_sync_modules` from `setup.py`.
2. **Two three.js instances.** SyncModulesViews imports `CaveTest/three/three.module.js`, the
   rest imports the CDN (both r169). SyncModulesViews must not be edited. Either point
   CaveJS at the local copy, or make that file re-export the CDN. Ask the user.

## After the stereo test

1. Resolve the three.js duplication.
2. Rework and isolate multi-display rendering in CaveTest: `WindowsManager.js`,
   `renderWorker.js`, `ClientManager.js`.
