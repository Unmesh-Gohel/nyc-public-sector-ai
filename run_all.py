"""Rebuild every project's output files from its saved query results."""
import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).parent / "projects"
ARG = {"311-service-gap-finder", "heat-season-tenant-watch", "permit-wait-tracker"}  # older scripts take their folder
for p in sorted(d for d in ROOT.iterdir() if d.is_dir() and (d / "build.py").exists()):
    cmd = [sys.executable, str(p / "build.py")] + ([str(p) + "/"] if p.name in ARG else [])
    print("==", p.name); subprocess.run(cmd, check=True)
