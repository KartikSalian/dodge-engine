"""Turns a copy of Firefox's source into Dodge's engine: our name and pictures instead of Mozilla's, which may not be used here."""
import re, shutil, sys
from pathlib import Path
from PIL import Image

here, source = Path(__file__).parent, Path(sys.argv[1])
brand = source / "browser/branding/dodge"
if brand.exists():
    shutil.rmtree(brand)
shutil.copytree(source / "browser/branding/unofficial", brand)
logo = Image.open(here / "branding/logo.png").convert("RGBA")

def picture(size, background=None):
    """The logo, as large as fits, in the middle of a picture of this size."""
    side = min(size)
    canvas = Image.new("RGBA", size, background or (0, 0, 0, 0))
    small = logo.resize((side, side), Image.LANCZOS)
    canvas.paste(small, ((size[0] - side) // 2, (size[1] - side) // 2), small)
    return canvas

for file in sorted(brand.rglob("*")):
    kind = file.suffix.lower()
    if kind == ".png":
        picture(Image.open(file).size).save(file)
    elif kind == ".bmp":
        picture(Image.open(file).size, (255, 255, 255, 255)).convert("RGB").save(file)
    elif kind == ".ico":
        shutil.copy(here / "branding/dodge.ico", file)
    elif kind == ".svg":
        shutil.copy(here / "branding/logo.svg", file)
    elif kind in {".sh", ".ftl", ".properties", ".js", ".nsi", ".nsh", ".dtd"}:
        text = file.read_text(encoding="utf-8")
        text = text.replace("MOZ_MACBUNDLE_ID=nightlyunofficial", "MOZ_MACBUNDLE_ID=dodge")
        text = re.sub(r"\b(Firefox )?Nightly\b", "Dodge", text)
        text = text.replace("https://nightly.mozilla.org", "https://github.com/KartikSalian/dodge")
        file.write_text(text, encoding="utf-8")
    print("branded", file.relative_to(brand))
