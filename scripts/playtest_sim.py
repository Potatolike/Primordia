#!/usr/bin/env python3
"""
Primordia v7.0 — Schlanker Wrapper um den einheitlichen JavaScript-Simulator.
Nutzt EXAKT dieselbe website/engine.js & website/data.js wie die Browser-App!
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def find_node() -> str:
    try:
        import nodejs_wheel.executable as nw_exe
        cand = Path(nw_exe.ROOT_DIR) / ("node.exe" if sys.platform == "win32" else "node")
        if cand.is_file():
            return str(cand)
    except Exception:
        pass
    node = shutil.which("node")
    if node:
        return node
    raise SystemExit("Node.js nicht gefunden! Installiere nodejs-wheel-binaries in .venv.")


def main() -> None:
    node = find_node()
    sim = ROOT / "scripts" / "sim_runner.js"
    # Leite alle CLI-Argumente direkt an sim_runner.js durch
    res = subprocess.run([node, str(sim), *sys.argv[1:]], cwd=ROOT)
    raise SystemExit(res.returncode)


if __name__ == "__main__":
    main()
