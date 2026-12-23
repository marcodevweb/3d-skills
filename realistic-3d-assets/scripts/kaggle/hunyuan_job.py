"""Optional Kaggle CLI wrapper for Hunyuan3D-2mini shape-only reconstruction on Tesla T4 16GB.
Zero credentials or tokens are stored here; uses the user's existing `kaggle` CLI authentication.
"""
import json
import subprocess
from pathlib import Path


def run_kaggle(args: list[str]) -> str:
    proc = subprocess.run(["kaggle", *args], capture_output=True, text=True, check=True)
    return proc.stdout


def check_quota() -> str:
    """Return the user's current weekly Kaggle GPU/TPU quota."""
    return run_kaggle(["quota"])


def push_dataset(folder: str | Path, slug: str, title: str) -> str:
    """Create a private dataset containing reference images for a Hunyuan3D-2mini job."""
    p = Path(folder)
    meta = {
        "title": title,
        "id": slug,
        "licenses": [{"name": "CC0-1.0"}],
    }
    (p / "dataset-metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return run_kaggle(["datasets", "create", "-p", str(p), "--dir-mode", "zip"])


def check_kernel_status(kernel_slug: str) -> str:
    return run_kaggle(["kernels", "status", kernel_slug])


def pull_kernel_output(kernel_slug: str, out_dir: str | Path) -> str:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    return run_kaggle(["kernels", "output", kernel_slug, "-p", str(out)])
