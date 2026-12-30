/* This Source Code Form is subject to the terms of the Mozilla Public
 * License, v. 2.0. If a copy of the MPL was not distributed with this
 * file, You can obtain one at http://mozilla.org/MPL/2.0/. */

// The one place where the engine meets Dodge. Dodge's own part is added to the finished engine (modules/dodge,
// builtin-addons/dodge); without it, this is a plain browser. The AI Space runs the same engine with "dodge.off".
export const DodgeStart = {
  start() {
    if (Services.prefs.getBoolPref("dodge.off", false)) return;
    try {
      ChromeUtils.importESModule("resource:///modules/dodge/Dodge.sys.mjs").Dodge.start();
    } catch (e) {
      console.error("Dodge did not start:", e);
    }
  },
};
