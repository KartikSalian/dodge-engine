"""Fails if the finished engine still shows Mozilla's names or pictures where a user would see them."""
import re, struct, sys, zipfile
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
    with zipfile.ZipFile(jar) as z:
        for name in z.namelist():
            if name.endswith("brand.ftl") or name.endswith("brand.properties"):
                text = z.read(name).decode()
                print(jar.name, name, re.findall(r"=\s*(.+)", text))
                if re.search(r"=\s*(Firefox|Nightly|Mozilla)", text):
                    bad.append(f"{name} still names Mozilla's product")
            if re.search(r"branding/.*\.png$", name) and z.read(name)[:8] != b"\x89PNG\r\n\x1a\n":
                bad.append(f"{name} is not a picture")
print("files:", *sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()), sep="\n  ")
if bad:
    sys.exit("\n".join(bad))
