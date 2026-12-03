'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const loadTs = require('./load-ts.cjs');

const { adoptLegacyUserData, holdsUserData } = loadTs(path.join(__dirname, '..', 'src', 'main', 'legacyHome.ts'));

/** A throwaway "Application Support" with the legacy folder already populated. */
function scaffold(legacyName) {
  const parent = fs.mkdtempSync(path.join(os.tmpdir(), 'minions-home-'));
  const legacy = path.join(parent, legacyName);
  fs.mkdirSync(path.join(legacy, 'floors', 'a'), { recursive: true });
  fs.writeFileSync(path.join(legacy, 'config.json'), '{"hive":"kept"}');
  fs.writeFileSync(path.join(legacy, 'floors', 'a', 'harness.db'), 'db');
  return { parent, legacy, current: path.join(parent, 'Minions') };
}

test('the packaged product name is adopted, files and all', () => {
  const { parent, legacy, current } = scaffold('Munder Difflin');
  assert.equal(adoptLegacyUserData(current, []), legacy);
  assert.equal(fs.existsSync(legacy), false, 'the old folder moved, it was not copied');
  assert.equal(fs.readFileSync(path.join(current, 'config.json'), 'utf8'), '{"hive":"kept"}');
  assert.equal(fs.readFileSync(path.join(current, 'floors', 'a', 'harness.db'), 'utf8'), 'db');
  fs.rmSync(parent, { recursive: true, force: true });
});

test('the pre-rename dev folder is adopted too', () => {
  const { parent, current } = scaffold('munder-difflin');
  assert.ok(adoptLegacyUserData(current, []));
  assert.equal(fs.existsSync(path.join(current, 'config.json')), true);
  fs.rmSync(parent, { recursive: true, force: true });
});

test('the empty folder Electron creates before the app loads does not block it', () => {
  // The real shape on macOS: userData exists and is empty before main.js runs.
  const { parent, legacy, current } = scaffold('Munder Difflin');
  fs.mkdirSync(current);
  assert.equal(adoptLegacyUserData(current, []), legacy);
  assert.equal(fs.readFileSync(path.join(current, 'config.json'), 'utf8'), '{"hive":"kept"}');
  fs.rmSync(parent, { recursive: true, force: true });
});

test('a folder holding an install is never overwritten', () => {
  const { parent, legacy, current } = scaffold('Munder Difflin');
  fs.mkdirSync(current, { recursive: true });
  fs.writeFileSync(path.join(current, 'config.json'), '{"hive":"current"}');
  assert.equal(adoptLegacyUserData(current, []), null);
  assert.equal(fs.readFileSync(path.join(current, 'config.json'), 'utf8'), '{"hive":"current"}');
  assert.equal(fs.existsSync(legacy), true, 'the legacy folder is left where it was');
  fs.rmSync(parent, { recursive: true, force: true });
});

test('a folder with only leftovers is merged into, and the legacy copy is kept', () => {
  const { parent, legacy, current } = scaffold('Munder Difflin');
  fs.mkdirSync(current, { recursive: true });
  fs.writeFileSync(path.join(current, 'SingletonLock'), ''); // Chromium's, not ours
  assert.equal(adoptLegacyUserData(current, []), legacy);
  assert.equal(fs.readFileSync(path.join(current, 'config.json'), 'utf8'), '{"hive":"kept"}');
  assert.equal(fs.existsSync(path.join(current, 'SingletonLock')), true, 'nothing was deleted');
  assert.equal(fs.existsSync(legacy), true, 'a partial folder is not a reason to delete the old one');
  fs.rmSync(parent, { recursive: true, force: true });
});

test('an explicit --user-data-dir is respected', () => {
  const { parent, legacy, current } = scaffold('Munder Difflin');
  assert.equal(adoptLegacyUserData(current, ['--user-data-dir=/tmp/floor-1']), null);
  assert.equal(fs.existsSync(legacy), true);
  assert.equal(fs.existsSync(current), false);
  fs.rmSync(parent, { recursive: true, force: true });
});

test('a first run with nothing to adopt stays empty', () => {
  const parent = fs.mkdtempSync(path.join(os.tmpdir(), 'minions-home-'));
  assert.equal(adoptLegacyUserData(path.join(parent, 'Minions'), []), null);
  fs.rmSync(parent, { recursive: true, force: true });
});

test('holder detection keys on this app\u2019s own files, not on the folder', () => {
  const parent = fs.mkdtempSync(path.join(os.tmpdir(), 'minions-home-'));

  const empty = path.join(parent, 'empty');
  fs.mkdirSync(empty);
  assert.equal(holdsUserData(empty), false, 'an empty folder is not an install');

  const withConfig = path.join(parent, 'config');
  fs.mkdirSync(withConfig);
  fs.writeFileSync(path.join(withConfig, 'config.json'), '{}');
  assert.equal(holdsUserData(withConfig), true, 'config.json');

  const withDb = path.join(parent, 'db');
  fs.mkdirSync(withDb);
  fs.writeFileSync(path.join(withDb, 'harness.db'), '');
  assert.equal(holdsUserData(withDb), true, 'harness.db');

  const withFloors = path.join(parent, 'floors-holder');
  fs.mkdirSync(path.join(withFloors, 'floors'), { recursive: true });
  assert.equal(holdsUserData(withFloors), true, 'floors/');

  fs.rmSync(parent, { recursive: true, force: true });
});
