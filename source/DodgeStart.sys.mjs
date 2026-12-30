/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

// The one place where the engine meets Dodge. Dodge's own part lies in a folder named "dodge" next to the program;
// without it, this is a plain browser. The AI Space runs the same engine without Dodge in it ("dodge.off").
export const DodgeStart = {
  start() {
    if (Services.prefs.getBoolPref("dodge.off", false)) return;
    const folder = Services.dirsvc.get("GreD", Ci.nsIFile);
    folder.append("dodge");
    if (!folder.exists()) return;
    Services.io
      .getProtocolHandler("resource")
      .QueryInterface(Ci.nsIResProtocolHandler)
      .setSubstitution("dodge", Services.io.newFileURI(folder));
    try {
      ChromeUtils.importESModule("resource://dodge/Dodge.sys.mjs").Dodge.start(folder);
    } catch (e) {
      console.error("Dodge did not start:", e);
    }
  },
};
