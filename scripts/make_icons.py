"""Build the Open3u icon set from ``assets/icon-source.jpg``.

Produces ``assets/icon.png`` (1024px master), ``assets/icon.ico`` for Windows and
``assets/icon.icns`` for the macOS bundle.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SOURCE = ASSETS / "icon-source.jpg"

MASTER = 1024
INSET = 0.045  # trim the padding that surrounds the generated squircle
CORNER = 0.235  # iOS style corner radius ratio


def squircle(image: Image.Image) -> Image.Image:
    """Trim the outer padding and mask the artwork with a rounded square."""
    image = image.convert("RGBA")
    side = min(image.size)
    left = (image.width - side) // 2
    top = (image.height - side) // 2
    image = image.crop((left, top, left + side, top + side))

    trim = int(side * INSET)
    image = image.crop((trim, trim, side - trim, side - trim)).resize(
        (MASTER, MASTER), Image.LANCZOS
    )

    mask = Image.new("L", (MASTER, MASTER), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, MASTER - 1, MASTER - 1),
        radius=int(MASTER * CORNER),
        fill=255,
    )
    image.putalpha(mask)
    return image


def main() -> int:
    if not SOURCE.is_file():
        print(f"Artwork non trovato: {SOURCE}")
        return 1

    icon = squircle(Image.open(SOURCE))

    png_path = ASSETS / "icon.png"
    icon.save(png_path)
    print(f"scritto {png_path.relative_to(ROOT)}")

    ico_path = ASSETS / "icon.ico"
    icon.save(
        ico_path,
        format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    print(f"scritto {ico_path.relative_to(ROOT)}")

    icns_path = ASSETS / "icon.icns"
    try:
        icon.save(icns_path, format="ICNS")
        print(f"scritto {icns_path.relative_to(ROOT)}")
    except Exception as exc:  # older Pillow builds cannot write ICNS
        print(f"ICNS non generato: {exc}")

    for size in (256, 512):
        icon.resize((size, size), Image.LANCZOS).save(ASSETS / f"icon-{size}.png")
    print("scritte le varianti 256/512 px")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
