"""Prepares a clone of the workspace, and checks that CaveTest can run from it.

Usage::

    python setup.py           # submodules, branches, then the checks
    python setup.py --check   # checks only, changes nothing

Safe to run again, after a pull for instance: local commits and edits are kept.
"""

import re
import shutil
import socket
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BRANCH = "refactor"
WORK_REPOS = ("CaveJS", "CaveTest")
# CaveTest pins an older SyncModules, without the files SyncModulesViews imports. Until that
# pointer is committed in CaveTest, this commit is checked out instead.
SYNC_MODULES = ROOT / "CaveTest" / "SyncModules"
SYNC_MODULES_COMMIT = "d24df3a67a40a9e3628d30b3a76619bff5a3c8fe"
ENTRY_POINTS = ("CaveTest/main.js", "CaveTest/renderWorker.js", "CaveJS/viewer/main.js")
THREE_CDN = "https://cdn.jsdelivr.net/npm/three@0.169.0/+esm"
TRACKER = ("localhost", 8000)
IMPORT = re.compile(r"""^\s*(?:import|export)\s(?:[^;"'`]*?\sfrom\s)?\s*["'](\.[^"']+)["']""", re.M)


class Workspace:
    """Submodule set-up and checks of the workspace."""

    def __init__(self):
        self.failures = 0

    @staticmethod
    def git(*args, cwd=ROOT, check=True):
        """Runs git, reading GitHub over HTTPS so that no SSH key is needed."""
        command = ["git", "-c", "url.https://github.com/.insteadOf=git@github.com:", *args]
        result = subprocess.run(command, cwd=cwd, text=True, stdout=subprocess.PIPE)
        if check and result.returncode:
            sys.exit(f"failed in {cwd}: git {' '.join(args)}")
        return result.stdout.strip() if check else result.returncode == 0

    def setup(self):
        # --merge keeps local commits; a missing submodule is simply checked out.
        self.git("submodule", "update", "--init", "--recursive", "--merge")
        for name in WORK_REPOS:
            self.use_branch(ROOT / name)
        self.use_sync_modules()

    def use_branch(self, repo):
        """Puts a freshly cloned (detached) repository on the work branch."""
        if self.git("branch", "--show-current", cwd=repo):
            return
        exists = self.git("show-ref", "-q", "--verify", f"refs/heads/{BRANCH}", cwd=repo, check=False)
        if exists and not self.git("merge-base", "--is-ancestor", BRANCH, "HEAD", cwd=repo, check=False):
            print(f"WARN  {repo.name}: detached, and branch {BRANCH} has other commits; left as is")
            return
        self.git("checkout", "-q", "-B", BRANCH, cwd=repo)
        if self.git("show-ref", "-q", "--verify", f"refs/remotes/origin/{BRANCH}", cwd=repo, check=False):
            self.git("branch", "-q", "-u", f"origin/{BRANCH}", cwd=repo)

    def use_sync_modules(self):
        """Moves SyncModules forward to the required commit, never backward."""
        head = self.git("rev-parse", "HEAD", cwd=SYNC_MODULES)
        if head == SYNC_MODULES_COMMIT:
            return
        if not self.git("cat-file", "-e", SYNC_MODULES_COMMIT, cwd=SYNC_MODULES, check=False):
            self.git("fetch", "-q", "origin", SYNC_MODULES_COMMIT, cwd=SYNC_MODULES)
        if self.git("merge-base", "--is-ancestor", head, SYNC_MODULES_COMMIT, cwd=SYNC_MODULES, check=False):
            self.git("checkout", "-q", "--detach", SYNC_MODULES_COMMIT, cwd=SYNC_MODULES)

    def report(self, ok, label, hint="", required=True):
        print(f"{'ok   ' if ok else 'FAIL ' if required else 'WARN '} {label}{'' if ok or not hint else ': ' + hint}")
        self.failures += not ok and required

    def check(self):
        missing = self.missing_imports()
        self.report(not missing, "JavaScript imports resolve", "\n        ".join(["", *missing]))
        if shutil.which("node"):
            tests = sorted(str(p) for p in (ROOT / "CaveJS" / "test").glob("*.test.js"))
            passed = bool(tests) and subprocess.run(["node", "--test", *tests], stdout=subprocess.DEVNULL).returncode == 0
            self.report(passed, "CaveJS tests", "see: node --test test/ (in CaveJS)")
        else:
            self.report(False, "CaveJS tests", "Node.js not found, skipped", required=False)
        self.report(self.reaches_cdn(), "three.js CDN", f"cannot load {THREE_CDN}; the pages need it")
        self.report(self.listens(TRACKER), "VRPN relay", "nothing on %s:%d, so no head tracking" % TRACKER, required=False)
        self.report(not self.listens(("localhost", 8123)), "port 8123", "in use; stop the other server first", required=False)
        return self.failures

    @staticmethod
    def missing_imports():
        """Follows the static relative imports from the entry points."""
        missing, seen = [], set()
        pending = [(ROOT / entry, "entry point") for entry in ENTRY_POINTS]
        while pending:
            path, importer = pending.pop()
            if path in seen:
                continue
            seen.add(path)
            if not path.is_file():
                missing.append(f"{path.relative_to(ROOT)} (from {importer})")
                continue
            for target in IMPORT.findall(path.read_text(encoding="utf-8")):
                pending.append(((path.parent / target).resolve(), path.relative_to(ROOT)))
        return missing

    @staticmethod
    def reaches_cdn():
        try:
            request = urllib.request.Request(THREE_CDN, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=10) as response:
                return response.status == 200
        except OSError:
            return False

    @staticmethod
    def listens(address):
        try:
            with socket.create_connection(address, timeout=1):
                return True
        except OSError:
            return False


def main():
    workspace = Workspace()
    if sys.argv[1:] not in ([], ["--check"]):
        sys.exit(__doc__)
    if not sys.argv[1:]:
        workspace.setup()
    sys.exit(1 if workspace.check() else 0)


if __name__ == "__main__":
    main()
