"""Download CC0 1K/2K/4K PBR texture sets from the public Poly Haven API."""
import json
from pathlib import Path
import requests


API_BASE = "https://api.polyhaven.com/files/{asset_id}"


def fetch_polyhaven_pbr(asset_id: str, out_dir: str | Path, resolution: str = "2k",
                        maps=("Diffuse", "nor_gl", "Rough", "ao", "Metal", "Displacement")) -> dict:
    """Download CC0 PBR maps for a Poly Haven texture asset and return local file paths."""
    out = Path(out_dir) / asset_id
    out.mkdir(parents=True, exist_ok=True)
    resp = requests.get(API_BASE.format(asset_id=asset_id), timeout=30)
    resp.raise_for_status()
    data = resp.json()
    saved = {}
    for m in maps:
        entry = data.get(m, {}).get(resolution)
        if not entry:
            continue
        fmt = "jpg" if "jpg" in entry else ("png" if "png" in entry else None)
        if not fmt:
            continue
        url = entry[fmt]["url"]
        dest = out / f"{asset_id}_{m}_{resolution}.{fmt}"
        if not dest.exists():
            with requests.get(url, stream=True, timeout=60) as r:
                r.raise_for_status()
                with open(dest, "wb") as f:
                    for chunk in r.iter_content(1024 * 256):
                        f.write(chunk)
        saved[m] = str(dest)
    (out / "manifest.json").write_text(json.dumps({"asset_id": asset_id, "license": "CC0 1.0",
                                                   "resolution": resolution, "maps": saved}, indent=2), encoding="utf-8")
    return saved
