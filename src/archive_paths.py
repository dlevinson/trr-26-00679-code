"""Resolve external private input and work directories; keep data outside code."""
from pathlib import Path
import os
CODE_ROOT=Path(__file__).resolve().parents[1]
def _path(key):
    value=os.environ.get(key)
    if not value: raise RuntimeError(f"Set {key}; see README.md")
    p=Path(value).expanduser().resolve()
    if p==CODE_ROOT or CODE_ROOT in p.parents:
        raise ValueError(f"{key} must be outside the code repository")
    return p
def data_root():return _path("WINGROVE_DATA_ROOT")
def work_root():return _path("WINGROVE_WORK_ROOT")
