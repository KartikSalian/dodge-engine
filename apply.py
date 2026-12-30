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
        text = re.sub(r"\b(Firefox )?Nightly\b|Mozilla Developer Preview", "Dodge", text)
        text = re.sub(r"(-brand-product-name = )Firefox", r"\1Dodge", text)
        text = re.sub(r"(-vendor-short-name = )Mozilla", r"\1Dodge", text)
        text = re.sub(r'(CompanyName +)"mozilla.org"', r'\1"Dodge"', text)
        text = text.replace("https://nightly.mozilla.org", "https://github.com/KartikSalian/dodge")
        file.write_text(text, encoding="utf-8")
    print("branded", file.relative_to(brand))

# Parts of the browser that Mozilla named after Firefox. Mozilla's own services (Monitor, Relay, VPN) keep their names.
names = source / "toolkit/locales/en-US/toolkit/branding/brandings.ftl"
text = names.read_text(encoding="utf-8")
text = re.sub(r"= Firefox (View|Home|Labs|Suggest|Screenshots|Translations|Profiler)\b", r"= Dodge \1", text)
names.write_text(text, encoding="utf-8")

# Dodge's own part is started from inside the browser, early, before the first window.
shutil.copy(here / "source/DodgeStart.sys.mjs", source / "browser/modules/DodgeStart.sys.mjs")

def edit(file, old, new):
    text = (source / file).read_text(encoding="utf-8")
    if text.count(old) != 1:
        sys.exit(f"{file} has changed: {old!r} is there {text.count(old)} times")
    (source / file).write_text(text.replace(old, new), encoding="utf-8")

# The list of modules has to stay in the order of the alphabet, and it differs between versions.
listing = source / "browser/modules/moz.build"
text = listing.read_text(encoding="utf-8")
found = re.search(r'EXTRA_JS_MODULES \+= \[\n((?:    "[^"\n]+",\n)+)\]', text)
if not found:
    sys.exit("browser/modules/moz.build has changed: no list of modules")
names = sorted([*found[1].splitlines(), '    "DodgeStart.sys.mjs",'], key=str.lower)
listing.write_text(text[:found.start(1)] + "\n".join(names) + "\n" + text[found.end(1):], encoding="utf-8")
line = "category browser-before-ui-startup resource:///modules/BuiltInThemes.sys.mjs BuiltInThemes.maybeInstallActiveBuiltInTheme\n"
edit("browser/components/BrowserComponents.manifest", line, line + "category browser-before-ui-startup resource:///modules/DodgeStart.sys.mjs DodgeStart.start\n")
