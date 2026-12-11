# Workspace layout
- CaveTest - web page to run in a CAVE display for VR
- CaveTest/SyncModules - shared js library. no editing
- CaveJS - shared js library. Only place where CaveJS are edited

# Rules
- Never edit files inside the submodule copies of the server or clients.
- Keep the  styling code of SyncModules
- Document using JSDoc-style and Class-based documentation
- To update a submodule: cd into it, `git fetch <relative path to workspace/submodules> <branch>`, `git checkout FETCH_HEAD`, then `git add` the submodule path in the parent repo.
- Work on branch `refactor` in all repos.
- Commit and update pointers yourself. Never push; I push myself.
- Tests will not require require testing SyncModules, so no need to run a server.

# Goals
- rework CaveJS to improve readability and performance and eliminate bugs.
- rework and isolate the multi display rendering in CaveTest
- work on a scheduler to synchronize stereo rendering with the display (without vsync?)

# Resuming
- Read HANDOFF.md first: current state, next steps, CAVE test procedure. Update it when they change.
- On a fresh clone or after a pull, run `python setup.py` (checks only: `python setup.py --check`).
