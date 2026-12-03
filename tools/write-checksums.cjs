#!/usr/bin/env node
'use strict';

/**
 * Write a SHA-256 manifest for the installers a release job produced.
 *
 * Usage: node tools/write-checksums.cjs <label> <file> [file...]
 *
 * Reads from `dist/` and writes `dist/SHA256SUMS-<label>.txt` in the exact
 * format `sha256sum -c` and `shasum -a 256 -c` both accept. Node's crypto keeps
 * the job identical on macOS, Windows and Linux — no `shasum` vs `sha256sum`
 * branch inside a workflow.
 */
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const [, , label, ...names] = process.argv;
if (!label || names.length === 0) {
  console.error('usage: node tools/write-checksums.cjs <label> <file> [file...]');
  process.exit(2);
}

const dir = path.join(__dirname, '..', 'dist');
const lines = [];
for (const name of names) {
  const file = path.join(dir, name);
  if (!fs.existsSync(file)) {
    console.error(`missing artifact: ${file}`);
    process.exit(1);
  }
  const hash = crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
  lines.push(`${hash}  ${name}`);
}

const out = path.join(dir, `SHA256SUMS-${label}.txt`);
fs.writeFileSync(out, `${lines.join('\n')}\n`);
console.log(lines.join('\n'));
console.log(`wrote ${out}`);
