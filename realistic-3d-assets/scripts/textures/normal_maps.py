"""Procedural tangent-space normal map generators (NumPy + OpenCV Sobel)."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image


def height_to_normal(height: np.ndarray, strength: float = 1.0) -> np.ndarray:
    """Convert a float32 heightmap into an RGB uint8 OpenGL tangent-space normal map."""
    gx = cv2.Sobel(height.astype(np.float32), cv2.CV_32F, 1, 0, ksize=3) * strength
    gy = cv2.Sobel(height.astype(np.float32), cv2.CV_32F, 0, 1, ksize=3) * strength
    nz = np.ones_like(gx)
    norm = np.sqrt(gx * gx + gy * gy + nz * nz) + 1e-8
    nrm = np.stack([(-gx / norm) * 0.5 + 0.5,
                    (-gy / norm) * 0.5 + 0.5,
                    (nz / norm) * 0.5 + 0.5], axis=-1)
    return np.clip(nrm * 255.0, 0, 255).astype(np.uint8)


def generate_condensation_normal(out_path: str | Path, size: int = 512, count: int = 480,
                                 seed: int = 2026, strength: float = 0.65) -> Path:
    """Generate a seamless tileable cold water droplet normal map."""
    rng = np.random.default_rng(seed)
    hmap = np.zeros((size, size), dtype=np.float32)
    for _ in range(count):
        cx = int(rng.integers(0, size))
        cy = int(rng.integers(0, size))
        rad = float(rng.uniform(1.8, 6.2))
        amp = float(rng.uniform(0.55, 1.35))
        ri = int(np.ceil(rad))
        yy, xx = np.mgrid[-ri:ri + 1, -ri:ri + 1]
        dist = np.sqrt((xx * 1.05) ** 2 + (yy * 0.85) ** 2) / rad
        dome = np.clip(1.0 - dist * dist, 0.0, 1.0) * amp
        hmap[(cy + yy) % size, (cx + xx) % size] = np.maximum(hmap[(cy + yy) % size, (cx + xx) % size], dome)
    hmap = cv2.GaussianBlur(hmap, (0, 0), 0.7)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(height_to_normal(hmap, strength=strength)).save(out)
    return out


def generate_foil_crinkle_normal(out_path: str | Path, size: int = 512, seed: int = 99,
                                 strength: float = 1.1) -> Path:
    """Generate a seamless metallic foil crinkle normal map for snack/pouch packaging."""
    rng = np.random.default_rng(seed)
    grid = rng.normal(0.0, 1.0, (size // 8, size // 8)).astype(np.float32)
    h1 = cv2.resize(grid, (size, size), interpolation=cv2.INTER_CUBIC)
    grid2 = rng.normal(0.0, 1.0, (size // 16, size // 16)).astype(np.float32)
    h2 = cv2.resize(grid2, (size, size), interpolation=cv2.INTER_CUBIC)
    hmap = cv2.GaussianBlur(np.abs(h1) * 0.55 + h2 * 0.45, (0, 0), 1.0)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(height_to_normal(hmap, strength=strength)).save(out)
    return out
