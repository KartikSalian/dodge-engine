#!/bin/bash
# finish.sh PACKAGE OUT: takes the packaged browser apart, removes what Dodge does not use, and puts Dodge's name and icon
# into the program. Stops with an error if anything called Firefox is left where a user would see it.
set -euo pipefail
package=$(realpath "$1"); out=$(realpath -m "$2"); work=$(mktemp -d)
cd "$(dirname "$0")"
unzip -q "$package" -d "$work"
root="$work/firefox"
version=$(sed -n 's/^Version=//p' "$root/application.ini")
IFS=. read -r a b c _ <<< "$version.0.0"
cd "$root"
# Reports to Mozilla, Mozilla's updater and what only Firefox's own installer needs. Dodge brings its own.
rm -rf crashreporter.exe crashhelper.exe crashreporter.ini pingsender.exe updater.exe updater.ini update-settings.ini maintenanceservice*.exe default-browser-agent.exe defaultagent*.ini \
  private_browsing.exe private_browsing.VisualElementsManifest.xml firefox.VisualElementsManifest.xml desktop-launcher uninstall installation_telemetry.json removed-files precomplete postSigningData ./*.sig browser/VisualElements browser/features/*.sig
mv firefox.exe dodge.exe
cd - > /dev/null
# The signature says "Mozilla" and is about the untouched file, so it goes too.
osslsigncode remove-signature -in "$root/dodge.exe" -out "$work/bare.exe" > /dev/null 2>&1 && mv "$work/bare.exe" "$root/dodge.exe" || true
x86_64-w64-mingw32-gcc -O2 -Wall -municode rebrand.c -o "$work/rebrand.exe"
x86_64-w64-mingw32-windres -c 65001 -DVNUM="$a,$b,$c,0" -DVTEXT="\\\"$version\\\"" donor.rc -O coff -o "$work/donor.o"
x86_64-w64-mingw32-gcc -shared -nostdlib "$work/donor.o" -o "$work/donor.dll"
WINEDEBUG=-all wine "$(winepath -w "$work/rebrand.exe")" "$(winepath -w "$root/dodge.exe")" "$(winepath -w "$work/donor.dll")"
# Dodge's own name and settings folder, away from any Firefox. Websites are still told "Firefox" (UAName): it is what the engine is, and
# Google and others need to know it.
sed -e 's/^Vendor=.*/Vendor=Dodge/' -e 's/^Name=.*/Name=Dodge\nUAName=Firefox/' -e 's/^CodeName=.*/CodeName=Dodge/' "$root/application.ini" > "$root/browser/application.ini"
grep -q '^UAName=Firefox$' "$root/browser/application.ini"
# Mozilla's archives, without the fox. They come back as ordinary ones: Mozilla's special order of files could not be added to,
# and Dodge's own part goes in later.
for part in . browser; do
  mkdir -p "$work/omni/$part.d" && (unzip -q "$root/$part/omni.ja" -d "$work/omni/$part.d" 2> /dev/null || true)
  [ "$(find "$work/omni/$part.d" -type f | wc -l)" -gt 1000 ]
done
python3 pictures.py ../branding/logo.svg ../branding/logo.png "$work/omni"
for part in . browser; do
  rm "$root/$part/omni.ja" && (cd "$work/omni/$part.d" && find . -type f | sed 's|^\./||' | LC_ALL=C sort | zip -q -X -0 -@ "$root/$part/omni.ja")
done
rm -rf "$work/omni"
[ ! -f "$root/browser/confused_fox.pdf" ] || cp "$root/browser/blank.pdf" "$root/browser/confused_fox.pdf"
kit="$root/browser/components/shell/assets/kit.gif" # Not in every version.
[ ! -f "$kit" ] || python3 -c 'import sys; from PIL import Image; Image.new("P", (1, 1)).save(sys.argv[1])' "$kit"
python3 check.py "$root"
mkdir -p "$(dirname "$out")"; rm -f "$out"
mv "$root" "$work/engine"
(cd "$work" && 7z a -t7z -mx=9 -ms=on -bso0 -bsp0 "$out" engine)
ls -l "$out"; du -sh "$work/engine"
rm -rf "$work"
