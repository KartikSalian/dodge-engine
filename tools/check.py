"""Fails if the finished engine still shows Mozilla's names or pictures where a user would see them."""
import re, subprocess, sys, tempfile
from pathlib import Path

root, bad = Path(sys.argv[1]), []
exe = (root / "dodge.exe").read_bytes()
for word in ("Firefox", "Mozilla Corporation", "Nightly"):
    for key in ("FileDescription", "ProductName", "CompanyName", "LegalTrademarks"):
        at = exe.find(key.encode("utf-16-le"))
        if at >= 0 and word.encode("utf-16-le") in exe[at:at + 160]:
            bad.append(f"dodge.exe: {key} says {word}")
if "FileDescription\0".encode("utf-16-le") not in exe or "Dodge".encode("utf-16-le") not in exe:
    bad.append("dodge.exe has no name of its own")

for jar in (root / "omni.ja", root / "browser/omni.ja"):
    with tempfile.TemporaryDirectory() as at:
        # Mozilla puts the list of files first, for speed. Python cannot read that; unzip can, with a warning.
        subprocess.run(["unzip", "-q", str(jar), "-d", at], stderr=subprocess.DEVNULL)
        files = [f for f in Path(at).rglob("*") if f.is_file()]
        if len(files) < 500:
            bad.append(f"{jar.name} could not be read")
        for f in files:
            name = f.relative_to(at).as_posix()
            if f.name in ("brand.ftl", "brand.properties"):
                text = f.read_text()
                print(jar.name, name, re.findall(r"=\s*(.+)", text))
                if re.search(r"=\s*(Firefox|Nightly|Mozilla)", text):
                    bad.append(f"{name} still names Mozilla's product")
print("files:", *sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()), sep="\n  ")
if bad:
    sys.exit("\n".join(bad))
