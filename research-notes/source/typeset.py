"""Common fonts and output path for the optional research note renderers."""
import os
from pathlib import Path
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont

PAPERS = Path(__file__).resolve().parents[1]
FONTS = {
    "L": ("Lora_400Regular.ttf", "Lora-Regular.ttf"),
    "LB": ("Lora_700Bold.ttf", "Lora-Bold.ttf"),
    "LI": ("Lora_400Regular_Italic.ttf", "Lora-Italic.ttf"),
    "S": ("IBMPlexSans_400Regular.ttf", "IBMPlexSans-Regular.ttf"),
    "SB": ("IBMPlexSans_700Bold.ttf", "IBMPlexSans-Bold.ttf"),
    "SI": ("IBMPlexSans_400Regular_Italic.ttf", "IBMPlexSans-Italic.ttf"),
    "M": ("DMMono_400Regular.ttf", "DMMono-Regular.ttf"),
    "D": ("DejaVuSans.ttf",),
    "DB": ("DejaVuSans-Bold.ttf",),
}


def prepare(filename):
    roots = [Path(os.environ.get("PNP_FONTS", PAPERS / "fonts")),
             Path("/usr/share/fonts/truetype")]
    paths = {}
    for folder in roots:
        if folder.is_dir():
            for path in sorted(folder.rglob("*.ttf")):
                paths.setdefault(path.name, path)
    for name, variants in FONTS.items():
        path = next((paths[fn] for fn in variants if fn in paths), None)
        if path is None:
            raise FileNotFoundError(f"Missing {' or '.join(variants)}. See research-notes/source/README.md")
        fm.registerFont(TTFont(name, str(path)))
    fm.registerFontFamily("L", normal="L", bold="LB", italic="LI", boldItalic="LB")
    fm.registerFontFamily("S", normal="S", bold="SB", italic="SI", boldItalic="SB")
    out = PAPERS / "build"
    out.mkdir(exist_ok=True)
    return str(out / filename)
