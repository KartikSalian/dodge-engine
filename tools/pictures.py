"""pictures.py LOGO_SVG LOGO_PNG FOLDER...: puts Dodge's logo where Mozilla's fox and logos were. They are Mozilla's own and may not be passed on."""
import re, shutil, sys
from pathlib import Path
from PIL import Image

svg, logo = sys.argv[1], Image.open(sys.argv[2]).convert("RGBA")
MINE = re.compile(r"fox|mascot|mozilla|nightly|splash-logo|(^|[-_])kit([-_.0-9]|$)", re.I)
done = 0
for folder in map(Path, sys.argv[3:]):
    for file in folder.rglob("*"):
        kind = file.suffix.lower()
        if not file.is_file() or not MINE.search(file.name) or kind not in {".svg", ".png", ".webp", ".gif", ".jpg", ".jpeg", ".avif", ".ico"}:
            continue
        if kind == ".svg":
            shutil.copy(svg, file)
        else:
            with Image.open(file) as old:
                size, form = old.size, old.format
            side = min(size)
            new = Image.new("RGBA", size, (0, 0, 0, 0))
            small = logo.resize((side, side), Image.LANCZOS)
            new.paste(small, ((size[0] - side) // 2, (size[1] - side) // 2), small)
            (new.convert("RGB") if form == "JPEG" else new).save(file, format=form)
        done += 1
        print("  ", file.relative_to(folder))
print(done, "pictures replaced")

# Mozilla stands behind Firefox, not behind Dodge; and a new Dodge starts without Mozilla's bookmarks.
def change(name, pattern, new):
    found = [f for folder in map(Path, sys.argv[3:]) for f in folder.rglob(name)]
    hits = 0
    for file in found:
        text, n = re.subn(pattern, new, file.read_text(encoding="utf-8"), flags=re.S)
        hits += n
        file.write_text(text, encoding="utf-8")
    if not hits:
        sys.exit(f"{name} has changed: nothing matches {pattern!r}")

change("onboarding.ftl", r", backed by the Mozilla Foundation\. With your support, we’re working to make", ". It helps to make")
change("certError.ftl", r"is backed by the non-profit Mozilla, which administers", "uses the store of the non-profit Mozilla, which administers")
change("default-bookmarks.html", r"(<h1[^>]*>[^<]*</h1>\s*).*?(</body>)", r"\1<dl><p></dl>\n\2")
# Dodge has no accounts and no Sync: nothing that speaks of them, not even that they are missing.
change("preferences.ftl", r"(account-sync-section =\n    \.heading = )Account and sync", r"\1General")
change("preferences.ftl", r"(pane-account-sync-title2 = )Account and sync(\n    \.title = )Account and sync", r"\1General\2General")
change("account-sync.mjs", r"(accountDisabled: \{[^{}]*?\bhidden: )accountsEnabled", r"\1true")
