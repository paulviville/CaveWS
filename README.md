# CaveWS

Workspace for [CaveJS](https://github.com/paulviville/CaveJS) (CAVE rendering library) and
[CaveTest](https://github.com/paulviville/CaveTest) (the page that runs in the CAVE), as
submodules on branch `refactor`. Current state and next steps: [HANDOFF.md](HANDOFF.md).

## Install

Needs git, Python 3.8+, Chrome and internet access (three.js comes from a CDN). Node.js is
optional, for the CaveJS tests. Cloning needs no SSH key as long as the repositories are public.

```
git clone -b refactor <CaveWS url> CaveWS
cd CaveWS
python setup.py
```

Do not use `--recursive`: `setup.py` fetches the submodules over HTTPS, puts them on their
branch and checks that everything needed is there. Use `python3` where `python` is missing.

## Run

```
python CaveTest/stereoTest/server.py
```

- CAVE page: http://localhost:8123/CaveTest/
- stereo test: http://localhost:8123/CaveTest/?ramp
- configuration viewer: http://localhost:8123/CaveJS/viewer/

The CAVE page connects to a shared server; see [HANDOFF.md](HANDOFF.md) before opening it.

## Update

```
git pull
python setup.py
```

## Publish

The submodules go first: CaveWS points to commits that must already be on GitHub.

```
git -C CaveJS push -u origin refactor
git -C CaveTest push -u origin refactor
git push -u origin refactor
```
