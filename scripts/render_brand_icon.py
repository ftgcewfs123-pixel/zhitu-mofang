"""Rasterize the original 智图魔方 icon to PNG and multi-resolution ICO.

The SVG in assets/brand/icon.svg is the source artwork. This script draws the
same geometry with Pillow so the exported bitmaps keep a transparent corner.
"""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "brand"
PUBLIC = ROOT / "web_app" / "public"
SIZES = (16, 24, 32, 48, 64, 128, 256, 512, 1024)
ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)


def _scale(points, factor):
    return [(x * factor, y * factor) for x, y in points]


def render(size: int) -> Image.Image:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    factor = size / 1024.0
    radius = max(2, int(round(224 * factor)))
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=(28, 33, 43, 255))
    draw.polygon(_scale([(512, 236), (792, 392), (512, 548), (232, 392)], factor), fill=(142, 185, 255, 255))
    draw.polygon(_scale([(232, 392), (512, 548), (512, 836), (232, 680)], factor), fill=(59, 130, 246, 255))
    draw.polygon(_scale([(512, 548), (792, 392), (792, 680), (512, 836)], factor), fill=(29, 78, 216, 255))
    draw.polygon(_scale([(512, 300), (700, 408), (512, 516), (324, 408)], factor), fill=(248, 250, 252, 242))
    draw.polygon(_scale([(512, 348), (612, 406), (512, 464), (412, 406)], factor), fill=(29, 78, 216, 255))
    return image


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    PUBLIC.mkdir(parents=True, exist_ok=True)
    master = render(1024)
    pngs = []
    for size in SIZES:
        image = master if size == 1024 else master.resize((size, size), Image.Resampling.LANCZOS)
        path = OUT / f"icon-{size}.png"
        image.save(path, format="PNG")
        pngs.append(path)
        print(path)
    ico_path = OUT / "icon.ico"
    # Pillow only embeds every size when the source image is the largest one.
    master.resize((256, 256), Image.Resampling.LANCZOS).save(
        ico_path,
        format="ICO",
        sizes=[(size, size) for size in ICO_SIZES],
    )
    print(ico_path)
    (PUBLIC / "favicon.svg").write_text((OUT / "icon.svg").read_text(encoding="utf-8"), encoding="utf-8")
    (PUBLIC / "favicon.ico").write_bytes(ico_path.read_bytes())
    (PUBLIC / "favicon-32.png").write_bytes((OUT / "icon-32.png").read_bytes())


if __name__ == "__main__":
    main()
