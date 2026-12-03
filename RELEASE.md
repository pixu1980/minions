<!-- RELEASE RUNNER: releases are built by .github/workflows/release.yml, which attaches the installers and their checksums to this release. Pushing a v* tag publishes this file as the release body. This comment is not rendered in the published notes. -->
# Minions v0.6.3

**This build stands on its own.** The app, the update feed, the model catalog and every help link
now point at this repository. Nothing is read from, or sent to, the project this code started from.

---

## What changed in 0.6.3

### An upgrade keeps its hive

Electron derives the data folder from the product name, and the rename moved it. Anyone who had the
app installed before it was called Minions started 0.6.2 with an empty office while the real hive sat
on disk under the old name. On the first start of this version that folder is adopted — moved into
place, before anything reads it — so agents, memory, history and settings are all there.

If the new folder already holds something, nothing is overwritten: the old data is copied in beside
it and the original is left where it is.

### Links inside the posts

The blog's download links, cross-post links and repository links point at this repository now. The
prose that still names the old domains is the remaining editorial pass.

### Still true from 0.6.2

- Updates, the model catalog, the Settings hero and the in-app help links all read from here.
- One identity file (`src/shared/identity.ts`) holds the name, repository and URLs.
- Every release carries installers with a SHA-256 checksum per platform.

---

## Download

| Platform | File |
| --- | --- |
| macOS, Apple Silicon | [Minions-0.6.3-mac-arm64.dmg](https://github.com/pixu1980/minions/releases/latest/download/Minions-0.6.3-mac-arm64.dmg) |
| macOS, Intel | [Minions-0.6.3-mac-x64.dmg](https://github.com/pixu1980/minions/releases/latest/download/Minions-0.6.3-mac-x64.dmg) |
| Windows (installer) | [Minions-0.6.3-win-x64-setup.exe](https://github.com/pixu1980/minions/releases/latest/download/Minions-0.6.3-win-x64-setup.exe) |
| Linux (AppImage) | [Minions-0.6.3-linux-x86_64.AppImage](https://github.com/pixu1980/minions/releases/latest/download/Minions-0.6.3-linux-x86_64.AppImage) |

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
