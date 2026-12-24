"""Verify the public code release without observations, network access or model runs."""
import ast
import hashlib
import importlib
import importlib.metadata
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
for line in (root / "SHA256SUMS.txt").read_text().splitlines():
    digest, name = line.split("  ", 1)
    file = (root / name).resolve()
    if root not in file.parents or hashlib.sha256(file.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"File verification failed for {name}")
    if file.suffix == ".py":
        ast.parse(file.read_text(), filename=name)

modules = {"statsmodels": "statsmodels.api", "odfpy": "odf"}
for requirement in (root / "requirements.txt").read_text().splitlines():
    name, version = requirement.split("==")
    if importlib.metadata.version(name) != version:
        raise SystemExit(f"Install {requirement} to use the tested environment")
    importlib.import_module(modules.get(name, name))

for name in ("run_figures.py", "run_reproduction.py"):
    subprocess.run([sys.executable, "-B", str(root / name), "--help"],
                   check=True, stdout=subprocess.DEVNULL)
print("Checksums, Python sources, dependencies and runner help passed.")
