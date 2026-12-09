"""
Genera miniaturas WebP ligeras (max width 640px) de cache/maps/*.png
en cache/maps/thumbs/*.webp para carga instantánea en el directorio de Mapas.
"""
import os
import sys
from PIL import Image

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from core.config import CACHE_DIR


def build_all() -> None:
    maps_dir = os.path.join(CACHE_DIR, "maps")
    out_dir = os.path.join(maps_dir, "thumbs")
    os.makedirs(out_dir, exist_ok=True)
    if not os.path.isdir(maps_dir):
        print("No cache/maps directory found.")
        return

    built = 0
    for fn in sorted(os.listdir(maps_dir)):
        if not fn.lower().endswith(".png"):
            continue
        src = os.path.join(maps_dir, fn)
        if not os.path.isfile(src):
            continue
        stem = os.path.splitext(fn)[0]
        dst = os.path.join(out_dir, f"{stem}.webp")
        with Image.open(src) as im:
            rgb = im.convert("RGB")
            w, h = rgb.size
            if w > 640:
                nh = max(1, int(h * (640.0 / w)))
                rgb = rgb.resize((640, nh), Image.Resampling.LANCZOS)
            rgb.save(dst, format="WEBP", quality=82, method=4)
        built += 1
        print(f"  {stem}.webp -> {os.path.getsize(dst) / 1024:.1f} KB")
    print(f"Generated {built} map thumbnails in {out_dir}")


if __name__ == "__main__":
    build_all()
