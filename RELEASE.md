<!-- RELEASE RUNNER: releases are built by .github/workflows/release.yml, which attaches the installers and their checksums to this release. Pushing a v* tag publishes this file as the release body. This comment is not rendered in the published notes. -->
# Minions v0.6.2

**This build stands on its own.** The app, the update feed, the model catalog and every help link
now point at this repository. Nothing is read from, or sent to, the project this code started from.

---

## What changed in 0.6.2

### The fork is the product now

- **Updates come from here.** The update check polls this repository's releases, and a notice opens
  this repository's release page. Installed copies will no longer be offered a build from anywhere
  else.
- **The model catalog and the Settings hero load from here.** They are read from `docs/` on `main`,
  so a model or a piece of plan copy ships as an edit to this repository, with no upstream in the
  path.
- **Links inside the app stay inside the app.** The local-models help links open the source files in
  this repository instead of a vendor blog.
- **One identity file.** The name, the repository, the release URLs and the HTTP user agent live in
  `src/shared/identity.ts`. Moving this project to another repository is an edit there, not a hunt
  through the main process.

### Releases carry installers again

- Every `v*` tag builds macOS, Windows and Linux in CI and attaches the installers plus a SHA-256
  checksum file per platform. macOS ships one build per architecture, each signed ad-hoc at the
  end of packaging, because a universal merge happens after the point where a hook can sign.
- Releases before this one were source-only. From 0.6.2 the download table below is the supported
  way to install without a toolchain.

### Fixed while doing it

- The release gate understands the `Minions-` artifact prefix, checks the README version badge, and
  refuses a release note that points back at the old vendor hosts.
- `package.json` now declares the MIT licence and this repository as its home, and the README no
  longer advertises a paid edition or a community the fork does not run.

---

## Download

| Platform | File |
| --- | --- |
| macOS, Apple Silicon | [Minions-0.6.2-mac-arm64.dmg](https://github.com/pixu1980/minions/releases/latest/download/Minions-0.6.2-mac-arm64.dmg) |
| macOS, Intel | [Minions-0.6.2-mac-x64.dmg](https://github.com/pixu1980/minions/releases/latest/download/Minions-0.6.2-mac-x64.dmg) |
| Windows (installer) | [Minions-0.6.2-win-x64-setup.exe](https://github.com/pixu1980/minions/releases/latest/download/Minions-0.6.2-win-x64-setup.exe) |
| Linux (AppImage) | [Minions-0.6.2-linux-x86_64.AppImage](https://github.com/pixu1980/minions/releases/latest/download/Minions-0.6.2-linux-x86_64.AppImage) |

Each build is attached with a `SHA256SUMS-*.txt`. Verify before you run:

```bash
shasum -a 256 -c SHA256SUMS-macos.txt
```

> [!WARNING]
> **These builds are not signed with an Apple Developer ID and are not notarized.** On macOS the
> first open needs right click → **Open**, or `xattr -dr com.apple.quarantine /Applications/Minions.app`.
> On Windows, SmartScreen asks for **More info → Run anyway**. Verify the checksum first.

---

## Build from source

```bash
git clone https://github.com/pixu1980/minions.git
cd minions
nvm use
npm install
npm run dev
```

`npm run dist` builds for the current system. `npm run dist:mac`, `dist:win` and `dist:linux` build
a specific one. The result is unsigned for the same reason the downloads are.

---

## Credits

Minions is MIT-licensed. The bundled pixel art is by [LimeZu](https://limezu.itch.io/) under its
Complete Version licence, carved out of the MIT grant in `LICENSE-ASSETS`. It is an affectionate
parody and is not affiliated with NBC's *The Office* or Dunder Mifflin.
