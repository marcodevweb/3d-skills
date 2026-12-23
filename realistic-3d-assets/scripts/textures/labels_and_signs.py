"""Seamless 360-degree wrap label, price rail, and digital display generators (Pillow + NumPy)."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def get_font(size: int, bold: bool = True):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\consolab.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def generate_seamless_bottle_label(out_path: str | Path, brand_top: str = "AQUA",
                                   brand_main: str = "SERRA", subtitle: str = "MINERAL WATER",
                                   volume: str = "400 ml", width: int = 2048, height: int = 512) -> Path:
    """Create a crisp seamless 360-degree bottle wrap label (periodic wave curves, zero seam)."""
    xs = np.arange(width, dtype=np.float32)
    ys = np.arange(height, dtype=np.float32)[:, None]
    theta = (xs / width) * 2.0 * np.pi

    t_sky = np.clip(ys / (height * 0.72), 0.0, 1.0)
    top_col = np.array([186, 227, 250], dtype=np.float32)
    mid_col = np.array([247, 252, 255], dtype=np.float32)
    arr = np.broadcast_to(top_col * (1.0 - t_sky[..., None]) + mid_col * t_sky[..., None],
                          (height, width, 3)).copy()

    y_hill = height * (0.65 + 0.05 * np.sin(theta * 2.0 + 0.8))
    y_wave = height * (0.77 + 0.03 * np.sin(theta * 2.0 - 0.9))
    arr = np.where((ys >= y_hill[None, :])[..., None], np.array([62, 162, 74]), arr)
    arr = np.where(((ys >= (y_wave[None, :] - 8)) & (ys < y_wave[None, :]))[..., None],
                   np.array([245, 251, 255]), arr)
    t_b = np.clip((ys - y_wave[None, :]) / (height * 0.24), 0.0, 1.0)
    col_b = (1.0 - t_b[..., None]) * np.array([27, 127, 212]) + t_b[..., None] * np.array([11, 78, 148])
    arr = np.where((ys >= y_wave[None, :])[..., None], col_b, arr)

    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)

    def center(text, cx, y, font, fill):
        bb = d.textbbox((0, 0), text, font=font)
        d.text((cx - (bb[2] - bb[0]) * 0.5 - bb[0], y), text, font=font, fill=fill)

    fcx = width // 2
    center(brand_top, fcx, 150, get_font(36, True), (28, 78, 118))
    center(brand_main, fcx, 192, get_font(96, True), (12, 54, 96))
    center(subtitle, fcx, 298, get_font(22, True), (24, 86, 128))
    d.rounded_rectangle((fcx - 94, 412, fcx + 94, 476), radius=28, fill=(8, 66, 134), outline=(140, 212, 252), width=3)
    center(volume, fcx, 422, get_font(40, True), (255, 255, 255))

    # Info panel on right & barcode placeholder on left
    d.rounded_rectangle((1330, 56, 1740, 324), radius=12, fill=(242, 250, 255), outline=(18, 102, 172), width=4)
    center("MINERAL COMPOSITION", 1535, 76, get_font(20, True), (14, 98, 173))
    for i, (k, v) in enumerate([("Calcium", "12.4 mg/L"), ("Magnesium", "4.8 mg/L"),
                                ("Sodium", "2.1 mg/L"), ("pH at 25C", "7.2")]):
        ry = 128 + i * 42
        d.text((1360, ry), k, font=get_font(20, False), fill=(24, 48, 76))
        d.text((1585, ry), v, font=get_font(20, True), fill=(12, 62, 114))

    d.rectangle((48, 56, 196, 360), fill=(255, 255, 255), outline=(18, 102, 172), width=3)
    for y_bar in range(74, 340, 9):
        bh = 3 if (y_bar // 9) % 3 else 6
        d.rectangle((72, y_bar, 176, y_bar + bh), fill=(18, 22, 28))

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


def generate_price_rail(out_path: str | Path, header: str = "PRICE", prices=None,
                        width: int = 1024, height: int = 128) -> Path:
    """Generate a repeating retail price-tag strip with crisp centered values."""
    if not prices:
        prices = ["R$ 5,00"] * 6
    img = Image.new("RGB", (width, height), (34, 36, 40))
    dr = ImageDraw.Draw(img)
    sw = width // len(prices)
    for i, pr in enumerate(prices):
        x0, x1 = i * sw + 10, (i + 1) * sw - 10
        dr.rounded_rectangle((x0, 12, x1, height - 12), radius=8, fill=(246, 216, 62), outline=(30, 30, 30), width=3)
        dr.rectangle((x0 + 8, 20, x1 - 8, 45), fill=(24, 24, 28))
        hf = get_font(16, True)
        hbb = dr.textbbox((0, 0), header, font=hf)
        dr.text((x0 + ((x1 - x0) - (hbb[2] - hbb[0])) // 2 - hbb[0], 23), header, font=hf, fill=(246, 246, 246))
        pf = get_font(28, True)
        pbb = dr.textbbox((0, 0), pr, font=pf)
        dr.text((x0 + ((x1 - x0) - (pbb[2] - pbb[0])) // 2 - pbb[0], 58), pr, font=pf, fill=(18, 18, 22))
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out
