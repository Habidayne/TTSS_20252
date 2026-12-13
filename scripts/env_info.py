#!/usr/bin/env python3
"""Ghi moi truong thi nghiem vao results/env.json (CPU, RAM, OS, compiler, co toi uu...)."""
import json
import os
import platform
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cmd, shell=False):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=shell)
        return (out.stdout or "").strip()
    except Exception as e:  # noqa: BLE001
        return f"unavailable ({e})"


def powershell(expr):
    return run(["powershell", "-NoProfile", "-Command", expr])


def collect(cxx="g++", flags=None):
    info = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "os": platform.platform(),
        "python": sys.version.split()[0],
        "cpu_count_logical": os.cpu_count(),
        "compiler": run([cxx, "--version"]).splitlines()[0] if run([cxx, "--version"]) else "n/a",
        "flags": flags or "-O2 -std=c++17 -fopenmp -ffp-contract=off",
        "env_OMP": {k: v for k, v in os.environ.items() if k.startswith("OMP_")},
    }
    # OpenMP version cua compiler
    dm = run(f'echo | {cxx} -dM -E -fopenmp -x c++ -', shell=True)
    m = re.search(r"#define _OPENMP (\d+)", dm)
    info["openmp_macro"] = m.group(1) if m else "n/a"
    if os.name == "nt":
        info["cpu"] = powershell("(Get-CimInstance Win32_Processor).Name")
        info["cores_physical"] = powershell("(Get-CimInstance Win32_Processor).NumberOfCores")
        info["ram_gb"] = powershell("[math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB,1)")
        info["gpu"] = powershell("(Get-CimInstance Win32_VideoController).Name -join '; '")
        info["power_plan"] = run(["powercfg", "/getactivescheme"])
    else:
        info["cpu"] = run("grep -m1 'model name' /proc/cpuinfo | cut -d: -f2", shell=True)
        info["ram_gb"] = run("awk '/MemTotal/ {printf \"%.1f\", $2/1048576}' /proc/meminfo", shell=True)
    info["git_commit"] = run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"])
    return info


if __name__ == "__main__":
    out = ROOT / "results" / "env.json"
    out.parent.mkdir(exist_ok=True)
    info = collect()
    out.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=2))
