"""Rebuild the committed webfonts with `uv run scripts/subset-fonts.py`."""

# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools==4.60.1", "Brotli==1.1.0"]
# ///

from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont


ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "app" / "fonts"


def main():
    sources = [ROOT / "data/activities.json"]
    for directory in ("app", "components", "context", "lib"):
        sources.extend((ROOT / directory).rglob("*.ts"))
        sources.extend((ROOT / directory).rglob("*.tsx"))
    characters = set(range(0x20, 0x7F))
    for source in sources:
        characters.update(map(ord, source.read_text(encoding="utf-8")))

    output = FONTS / "subsets"
    output.mkdir(exist_ok=True)
    license_text = (FONTS / "OFL.txt").read_text(encoding="utf-8")
    for weight in ("regular", "bold", "exbold"):
        source = FONTS / f"chill-huosong-{weight}.woff2"
        with TTFont(source, recalcTimestamp=False) as font:
            subsetter = subset.Subsetter()
            subsetter.populate(unicodes=characters)
            subsetter.subset(font)

            # Keep the upstream notice with the font served by the browser.
            names = font["name"]
            names.setName(license_text.splitlines()[0], 0, 3, 1, 0x409)
            names.setName(license_text, 13, 3, 1, 0x409)
            names.setName("https://openfontlicense.org/", 14, 3, 1, 0x409)
            font.save(output / source.name)


if __name__ == "__main__":
    main()
