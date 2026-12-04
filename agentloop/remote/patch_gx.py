#!/usr/bin/env python3
"""Runs ON the GX instance (shipped by agentloop). Agent code edits to GX go to a per-experiment copy, never to the
stock build in /workspace/gx (which the daily build check and every other experiment use).

  patch_gx.py prepare <exp_id>                         copy /workspace/gx -> /workspace/gx_var/<exp_id> (once; keeps objects)
  patch_gx.py apply   <exp_id> <relpath> <old> <new>   replace the exact text of file <old> by file <new> in <relpath>
                                                        (must occur exactly once); appends to AGENT_PATCH.diff
  patch_gx.py build   <exp_id>                         incremental make (geometry.cu recompiled so GX_PATH points here);
                                                        prints BUILD_OK / BUILD_FAILED and the log tail
Prints one json line for prepare/apply.
"""
import difflib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

STOCK = Path("/workspace/gx")
VAR = Path("/workspace/gx_var")


def vdir(exp: str) -> Path:
    if not exp or "/" in exp or exp.startswith("."):
        raise SystemExit(json.dumps({"ok": False, "error": "bad experiment id"}))
    return VAR / exp


def prepare(exp: str) -> dict:
    d = vdir(exp)
    if not (d / "Makefile").exists():
        VAR.mkdir(parents=True, exist_ok=True)
        if d.exists():
            shutil.rmtree(d)
        subprocess.run(["cp", "-a", str(STOCK), str(d)], check=True)
        (d / "AGENT_PATCH.diff").write_text("")
    return {"ok": True, "dir": str(d)}


def apply(exp: str, relpath: str, old_f: str, new_f: str) -> dict:
    d = vdir(exp)
    prepare(exp)
    rel = os.path.normpath(relpath.strip().lstrip("/").removeprefix("workspace/gx/"))
    target = (d / rel).resolve()
    if not str(target).startswith(str(d.resolve()) + "/") or "/.git" in str(target) or rel.startswith(("obj/", "gx")):
        return {"ok": False, "error": f"path not allowed: {relpath}"}
    if not target.is_file():
        return {"ok": False, "error": f"no such file in GX: {rel}"}
    old = Path(old_f).read_text()
    new = Path(new_f).read_text()
    text = target.read_text()
    n = text.count(old) if old else 0
    if n != 1:
        return {"ok": False, "error": f"old_text must occur exactly once in {rel}; found {n} times "
                                      "(copy it verbatim from the file, including indentation)"}
    after = text.replace(old, new, 1)
    target.write_text(after)
    stock = (STOCK / rel)
    base = stock.read_text() if stock.is_file() else ""
    diff = "".join(difflib.unified_diff(base.splitlines(True), after.splitlines(True), f"a/{rel}", f"b/{rel}"))
    with open(d / "AGENT_PATCH.diff", "a") as f:
        f.write(f"# edit of {rel}\n" + "".join(difflib.unified_diff(text.splitlines(True), after.splitlines(True),
                                                                      f"a/{rel}", f"b/{rel}")))
    (d / ".needs_build").write_text("1")
    return {"ok": True, "file": rel, "diff_vs_stock": diff[-1500:]}


def build(exp: str) -> int:
    d = vdir(exp)
    if not (d / "Makefile").exists():
        print("BUILD_FAILED: no patched copy (call gx_patch first)")
        return 1
    (d / "src" / "geometry.cu").touch()   # GX_PATH is baked in at compile time: make geometry scripts resolve to the copy
    # the Makefile's -DGX_PATH=\"${PWD}\" reads the PWD env var, which subprocess does not update: set it explicitly
    env = dict(os.environ, GK_SYSTEM="vast", PWD=str(d), PATH="/usr/local/cuda/bin:" + os.environ.get("PATH", ""))
    with open(d / "build.log", "w") as log:
        rc = subprocess.run(["make", f"-j{os.cpu_count() or 4}"], cwd=d, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    tail = "".join((d / "build.log").read_text(errors="replace").splitlines(True)[-25:])
    ok = rc == 0 and (d / "gx").is_file()
    if ok:
        (d / ".needs_build").unlink(missing_ok=True)
        (d / ".built").write_text("1")
    else:
        (d / ".built").unlink(missing_ok=True)
    print(("BUILD_OK" if ok else f"BUILD_FAILED rc={rc}") + "\n" + tail)
    return 0 if ok else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "prepare":
        print(json.dumps(prepare(sys.argv[2])))
    elif cmd == "apply":
        print(json.dumps(apply(*sys.argv[2:6])))
    elif cmd == "build":
        sys.exit(build(sys.argv[2]))
    else:
        print(__doc__)
        sys.exit(2)
