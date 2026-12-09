#!/usr/bin/env node
'use strict';
// Electron-runtime compatibility shim for flyai.cjs
// LobsterAI runs node scripts inside its packaged Electron app (argv[0] = LobsterAI.exe).
// commander, bundled inside flyai.cjs, detects process.versions.electron and, when
// process.defaultApp is falsy, slices argv from index 1 instead of index 2. The script
// path then becomes the first command token and commander aborts with:
//   error: unknown command '<script path>'
// Setting process.defaultApp = true makes commander slice from index 2, as intended.
process.defaultApp = true;
require(require('node:path').join(__dirname, 'flyai.cjs'));
