// electron-builder `afterPack` hook — sign the macOS bundle ad-hoc when there is
// no certificate to sign it with.
//
// WHY afterPack AND NOT afterSign: electron-builder skips the afterSign hook
// entirely when it found no identity ("skipping afterSign hook as no signing
// occurred"), so a CI machine with an empty keychain never reaches it. afterPack
// always runs. That matters because an arm64 bundle with no signature at all is
// refused by the kernel as damaged — right-click → Open does not get around it —
// while an ad-hoc signature turns the first launch into the ordinary
// "unidentified developer" prompt the release notes describe.
//
// With a Developer ID in the keychain, electron-builder signs and notarizes after
// this runs and overwrites the ad-hoc signature, so this never weakens a real
// signing setup.
const { execFileSync } = require('node:child_process');
const path = require('node:path');

exports.default = async function adHocSign(context) {
  const { electronPlatformName, appOutDir } = context;
  if (electronPlatformName !== 'darwin') return;

  const appPath = path.join(appOutDir, `${context.packager.appInfo.productFilename}.app`);

  try {
    execFileSync('/usr/bin/codesign', ['-dv', '--verbose=0', appPath], { stdio: 'pipe' });
    return; // already signed — leave it alone
  } catch {
    // not signed at all
  }

  console.log('[adhoc-sign] no signing identity — applying an ad-hoc signature.');
  execFileSync('/usr/bin/codesign', ['--force', '--deep', '--sign', '-', appPath], { stdio: 'inherit' });
};
