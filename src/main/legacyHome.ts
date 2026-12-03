/**
 * Carry an existing hive across the rename.
 *
 * 0.6.1 renamed the product, and Electron derives the userData folder from the
 * product name, so the folder moved with it. Without this an upgrade looks like
 * a first run: no config, no hive, no history, while the old folder sits on disk
 * under a name nothing reads any more.
 *
 * WHERE THIS RUNS: electronPaths.ts calls it while the main process is still
 * loading, before any other module reads the path. It has to be that early and it
 * cannot rely on the new folder being absent — Electron creates userData before
 * the main script runs, so the usual shape at this point is "the new folder
 * exists and is empty". Emptiness of *our* files, not of the folder, is what
 * decides.
 *
 * Kept free of `electron` on purpose: the interesting part is the filesystem
 * decision, and a module that imports electron cannot be exercised in a plain
 * node test. electronPaths.ts supplies the two inputs.
 */
import { cpSync, existsSync, mkdirSync, readdirSync, renameSync, rmdirSync } from 'node:fs';
import { dirname, join } from 'node:path';

/** Folder names this app used before it was called Minions, newest first.
 *  "Munder Difflin" is the packaged bundle's product name; "munder-difflin" is
 *  the package name a dev run used before the rename. */
const LEGACY_FOLDER_NAMES = ['Munder Difflin', 'munder-difflin'] as const;

/** Files and folders only this app writes. A folder holding one of them is an
 *  install with data in it, whatever else is beside them. */
const USER_DATA_MARKERS = ['config.json', 'harness.db', 'floors'] as const;

/** Does this folder hold an install, as opposed to an empty directory Electron
 *  made on the way in, or one with only Chromium's own caches in it? */
export function holdsUserData(dir: string): boolean {
  return USER_DATA_MARKERS.some((name) => existsSync(join(dir, name)));
}

/**
 * Move the legacy folder into `current` and return its old path, or null when
 * there is nothing to adopt.
 *
 * - `current` already holds an install: nothing to do, on every start after the
 *   first one.
 * - An explicit `--user-data-dir` was passed: the caller chose the folder, so
 *   moving another one into it would be a surprise. Floors use it.
 * - `current` is missing or empty: rename, which is atomic and instant.
 * - `current` has something else in it (a crash before setup, a cache): copy
 *   without overwriting and leave the legacy folder where it is. A duplicate is
 *   better than the only copy of someone's hive.
 */
export function adoptLegacyUserData(current: string, argv: readonly string[]): string | null {
  if (argv.some((arg) => arg === '--user-data-dir' || arg.startsWith('--user-data-dir='))) return null;
  if (holdsUserData(current)) return null;

  const parent = dirname(current);
  for (const name of LEGACY_FOLDER_NAMES) {
    const legacy = join(parent, name);
    if (!holdsUserData(legacy)) continue;

    if (existsSync(current) && readdirSync(current).length > 0) {
      try {
        cpSync(legacy, current, { recursive: true, force: false });
        return legacy;
      } catch {
        return null;
      }
    }

    try {
      if (existsSync(current)) rmdirSync(current); // Electron's empty folder
      renameSync(legacy, current);
      return legacy;
    } catch {
      try {
        mkdirSync(current, { recursive: true });
        cpSync(legacy, current, { recursive: true, force: false });
        return legacy;
      } catch {
        return null;
      }
    }
  }
  return null;
}
