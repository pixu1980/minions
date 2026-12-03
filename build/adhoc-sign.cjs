// electron-builder `afterPack` hook — give the macOS bundle an ad-hoc signature.
//
// WHY afterPack AND NOT afterSign: electron-builder skips the afterSign hook
// entirely when it found no identity ("skipping afterSign hook as no signing
// occurred"), so a CI machine with an empty keychain never reaches it. afterPack
// always runs. That matters because a bundle whose signature does not cover the
// files electron-builder just replaced is not launchable on Apple Silicon:
// Gatekeeper reports it as damaged, and right-click → Open does not get around it.
//
// WHY NOT CHECK FIRST: `codesign -dv` succeeds on a signature that is present
// but stale, which is exactly what the copied arm64 Electron app has after
// electron-builder rewrites its Info.plist. Reading the signature is not the same
// as having one that verifies, so this signs unconditionally instead.
//
// With a Developer ID in the keychain, electron-builder signs again after this
// hook and overwrites the ad-hoc signature, so this never weakens a real signing
// setup.
const { execFileSync } = require('node:child_process');
const path = require('node:path');

exports.default = async function adHocSign(context) {
  const { electronPlatformName, appOutDir } = context;
  if (electronPlatformName !== 'darwin') return;

  const appPath = path.join(appOutDir, `${context.packager.appInfo.productFilename}.app`);

  console.log('[adhoc-sign] signing ad-hoc — no certificate is required for this.');
  execFileSync('/usr/bin/codesign', ['--force', '--deep', '--sign', '-', appPath], { stdio: 'inherit' });
};
