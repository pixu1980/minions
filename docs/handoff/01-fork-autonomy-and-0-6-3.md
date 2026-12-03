# Session handoff 01 — fork autonomy and the 0.6.3 release

- Branch: `main`
- Range: `48e0cce7e..307aee2d2` (16 commits)
- Date: 2026-12-03
- Repository: `pixu1980/minions`

## Goal

Make this fork behave as its own product. No runtime or distribution dependency on
`HarnessMD/munder-difflin`, `munderdiffl.in` or `harnessmd.com`. Releases ship from this
repository. A later move to another repository must cost one edit.

## Shipped

### Releases

- `v0.6.2` published with installers built by CI. Ten assets: macOS `arm64` and `x64`
  (`.dmg` and `.zip` each), Windows `setup.exe` and `portable.exe`, Linux `.AppImage`,
  and three `SHA256SUMS-*.txt`.
- `v0.6.3` published the same way, with the data-folder migration.
- Both releases are non-prerelease and are what `releases/latest` returns.

### Product identity

`src/shared/identity.ts` holds the name, repository, release URLs, raw docs base, source
base, HTTP user agent and Slack handle. These now read from it:

- `src/shared/updateState.ts` (re-exports `REPO`)
- `src/main/updater.ts`
- `src/main/fetchText.ts`
- `src/main/integrationBroker.ts`
- `src/main/usageLimits.ts`
- `src/main/modelCatalog.ts`
- `src/main/hero.ts`
- `src/shared/slackManifest.ts`
- `src/shared/ossModels.ts`

The packaged `app.asar` contains 5 references to `pixu1980/minions` and 0 to the upstream
repositories.

### Data folder migration

`src/main/legacyHome.ts`, called from `src/main/electronPaths.ts` before any other
main-process module reads the path.

- Electron creates `userData` before the main script runs. Emptiness of this app's own
  files (`config.json`, `harness.db`, `floors/`), not of the folder, decides adoption.
- Empty or missing target: rename, atomic.
- Target with leftovers: copy without overwriting, leave the legacy folder in place.
- `--user-data-dir` passed: do nothing, the caller chose the folder.

### Release pipeline

- `.github/workflows/release.yml` builds macOS, Windows and Linux on every `v*` tag, writes
  `SHA256SUMS-<platform>.txt` with `tools/write-checksums.cjs`, and uploads with `gh`.
- `--publish never` on all `dist:*` scripts. electron-builder no longer asks for a token.
- Windows job pinned to `windows-2022`. The 2026 image ships Visual Studio 18 and the
  bundled node-gyp cannot identify it.
- `build/adhoc-sign.cjs` runs in `afterPack` and signs every macOS slice ad-hoc. Signing
  unconditionally is deliberate: `codesign -dv` succeeds on the stale signature left after
  electron-builder rewrites `Info.plist`.
- macOS ships one build per architecture. A universal merge runs after `afterPack`, so a
  signature there makes the two trees differ and `@electron/universal` refuses to merge.
- `tools/check-release-links.cjs` accepts the `Minions-` prefix, checks the README version
  badge, and fails when a release note points at a vendor host.

### CI and repository hygiene

- `.github/dependabot.yml`: weekly grouped minor and patch updates for the app, the blog
  and the workflows. Majors keep their own pull request.
- `pr-evidence.yml` waives Dependabot. A dependency bump has no screen to photograph.
- `.github/workflows/wall-sync.yml` deleted. It synced a Razorpay account this repository
  does not have and failed every 30 minutes.
- All 51 direct dependencies pinned to exact versions. No resolved version changed.
- `package.json`: `license: MIT`, `repository` / `homepage` / `bugs` for this repository.
- `docs/CNAME` removed. Vendor Discord badge, Razorpay funding link, CODEOWNERS, issue
  templates and security advisory now point at this repository.

### Docs and blog

- `RELEASE.md` rewritten for 0.6.3, `CHANGELOG.md` has 0.6.2 and 0.6.3 sections.
- Download links on the static pages, the retired download redirect, the blog data and 341
  posts point at `https://github.com/pixu1980/minions/releases/latest`.
- Vendor blog paths rewritten to local `/blog/...`. Generated `docs/blog` rebuilt twice.
- `Build blog` is green. It was red because committed output still carried heading anchors
  from before the rename.

## Verified

| Check | Result |
| --- | --- |
| `npm run typecheck` | pass |
| `npm run check:links` | `release links consistent at v0.6.3` |
| `node --test test/*.test.cjs` | 943 tests, 846 pass, 96 fail |
| The 96 failures | identical to the pre-existing baseline |
| `test/legacy-user-data.test.cjs` | 8 of 8 pass |
| Published mac arm64 DMG | checksum OK, version 0.6.3, ad-hoc signature verifies |
| Published Linux and Windows assets | checksums equal the digests GitHub stores |
| Migration on a real launch | `Munder Difflin` adopted into `Minions`, hive present |
| `releases/latest` | `v0.6.3`, not prerelease, 10 assets |
| Blog check on `main` | green after each regeneration |

## Open

### Blocked on a decision

- **Blog and static site prose.** 29 links still name the old homepage, and the pricing,
  sign-in and Pro pages describe a paid edition this fork does not run. The blog canonical
  origin in `blog/src/_data/site.js` stays on the old domain until a new one exists. A
  rewrite needs the new domain plus a decision on pricing and payments.
- **Legal pages.** `docs/contact.html`, `terms`, `privacy` and `refund` name
  `HarnessMD Inc.` and `support@harnessmd.com`. Not rewritable without the owner's details.
- **`docs/connect.html`** documents `https://mcp.harnessmd.com/mcp`, a relay this project
  does not operate.

### Blocked on infrastructure

- **No Developer ID.** The only signing identity is a self-signed `Outscribe Dev`
  certificate. Notarization cannot succeed. CI signs ad-hoc and the notes say so.
- **`CI` workflow queues.** Runs sit for ten minutes or more before a runner is assigned.
  Not a code problem.
- **`.git` is 671 MB** because of 464 backup refs created during branch consolidation
  (`refs/backup-*`). Removing them needs the owner's confirmation.

### Kept for compatibility

- `HIRE_SPEC_V1 = 'munder-difflin/hire@1'` in `src/shared/hire.ts`. Changing it breaks
  hire links that are already in the wild.
- `~/.codex/sessions/munder-difflin/...` in `src/main/codexSessionPrune.ts` and
  `src/main/historyService.ts`. These are data paths that already exist on disk.

## Commits in range

```
307aee2d2 chore(deps): pin every direct dependency to an exact version
a9fdda7f0 chore(release): 0.6.3
6839976a5 docs(blog): point posts at this repository's downloads and source
ed94dd9c3 ci(deps): watch dependencies and waive evidence on their pull requests
24332bd94 feat(app): adopt the data folder from before the rename
f7d8a987b ci(wall): drop the scheduled payment sync
d02fa29b1 build(release): ship macOS per architecture and sign every slice
6f2644c4b docs(blog): link downloads and the source to this repository in the shared chrome
5c7d704b9 docs(changelog): note the ad-hoc signature on CI macOS builds
00a28be30 chore(blog): rebuild the generated site for the Minions anchors
490a87fb5 docs(site): send every download link to this repository's releases
c1abf95f8 build(release): make the CI build reproducible on every runner
ec936cbfc docs(readme): drop the vendor Discord badge
65cfb2068 docs(brand): drop the vendor from metadata and release notes
4af3cb832 build(release): build installers and checksums on every tag
a5f4d745a feat(identity): read updates and catalogs from this repository
```

### Resume Prompt

```text
You are continuing work on pixu1980/minions, a local-first desktop app that runs a team of
AI coding agents. The fork no longer depends on the project it started from.

Read this first: docs/handoff/01-fork-autonomy-and-0-6-3.md
Then: src/shared/identity.ts, RELEASE.md, CHANGELOG.md.

State: v0.6.3 is published from this repository with macOS arm64/x64, Windows and Linux
installers plus checksums. typecheck and check:links pass. The test suite has 96 failures
that predate this work. Releases are CI-built and macOS is ad-hoc signed, not notarized.

First step: ask the owner for the new project home — domain, repository name and whether a
paid edition exists — because the remaining work is the editorial rewrite of the blog and
the static site, and it cannot start without those answers. Do not invent a domain, a price
or support details.

Constraints:
- Do not push. Leave commits local for review.
- Every commit needs a Conventional Commit scope.
- Pin dependencies exactly.
- Never reintroduce a link that depends on harnessmd.com or munderdiffl.in.
```
