#!/usr/bin/env node
// @qualixar/brief2mp4 CLI: install the brief2mp4 skill into coding-agent harnesses
// (Claude Code, Codex, Cursor, Windsurf, Antigravity, Hermes, Qoder) or run doctor / anime-probe.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PKG_ROOT = path.resolve(HERE, '..');
const SKILL_SRC = path.join(PKG_ROOT, 'plugin', 'skills', 'brief2mp4');
const PKG = JSON.parse(fs.readFileSync(path.join(PKG_ROOT, 'package.json'), 'utf8'));
const HOME = os.homedir();

const HARNESSES = [
  { id: 'claude', flag: '--claude', label: 'Claude Code', probe: path.join(HOME, '.claude'), dest: path.join(HOME, '.claude', 'skills', 'brief2mp4') },
  { id: 'codex', flag: '--codex', label: 'Codex', probe: path.join(HOME, '.codex'), dest: path.join(HOME, '.codex', 'skills', 'brief2mp4') },
  { id: 'cursor', flag: '--cursor', label: 'Cursor', probe: path.join(HOME, '.cursor'), dest: path.join(HOME, '.cursor', 'skills', 'brief2mp4') },
  { id: 'windsurf', flag: '--windsurf', label: 'Windsurf', probe: path.join(HOME, '.codeium', 'windsurf'), dest: path.join(HOME, '.codeium', 'windsurf', 'skills', 'brief2mp4') },
  { id: 'antigravity', flag: '--antigravity', label: 'Antigravity', probe: path.join(HOME, '.gemini'), dest: path.join(HOME, '.gemini', 'config', 'skills', 'brief2mp4') },
  { id: 'hermes', flag: '--hermes', label: 'Hermes', probe: path.join(HOME, '.hermes'), dest: path.join(HOME, '.hermes', 'skills', 'brief2mp4') },
  { id: 'qoder', flag: '--qoder', label: 'Qoder', probe: path.join(HOME, '.qoder'), dest: path.join(HOME, '.qoder', 'skills', 'brief2mp4') },
  { id: 'agents', flag: '--agents', label: 'Agent Skills (~/.agents)', probe: path.join(HOME, '.agents'), dest: path.join(HOME, '.agents', 'skills', 'brief2mp4') },
];

function usage() {
  console.log(`@qualixar/brief2mp4 v${PKG.version}
Write a plain brief, get a finished, verified MP4 motion graphic, anime movie, documentary, or 3D animation.

Usage:
  npx @qualixar/brief2mp4 [install] [options]    Install brief2mp4 into detected AI harnesses
  npx @qualixar/brief2mp4 doctor                 Check Node.js, Python, FFmpeg, and optional packs
  npx @qualixar/brief2mp4 anime-probe [args]     Inspect OS/RAM/GPU and show tailored Anime Mode lanes

Install options:
  --all                 Install into every harness folder that exists on this machine (default)
  --claude --codex --cursor --windsurf --antigravity --hermes --qoder --agents
  --target <dir>        Copy the skill directly into a custom folder
  --dry-run             Show what would be installed without writing files
  -v, --version         Print version
  -h, --help            Show this help`);
}

function copyDirClean(src, dest) {
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  fs.rmSync(dest, { recursive: true, force: true });
  fs.cpSync(src, dest, { recursive: true });
}

function runInstall(args) {
  const dryRun = args.includes('--dry-run');
  const targetIdx = args.indexOf('--target');
  const customTarget = targetIdx >= 0 ? args[targetIdx + 1] : null;
  if (targetIdx >= 0 && !customTarget) {
    console.error('Error: --target requires a directory path.');
    process.exit(2);
  }

  let targets = [];
  if (customTarget) {
    targets = [{ label: 'Custom target', dest: path.resolve(customTarget) }];
  } else {
    const explicit = HARNESSES.filter((h) => args.includes(h.flag));
    if (explicit.length > 0) {
      targets = explicit;
    } else {
      targets = HARNESSES.filter((h) => fs.existsSync(h.probe));
      if (targets.length === 0) {
        targets = [HARNESSES.find((h) => h.id === 'agents')];
      }
    }
  }

  console.log(`\n@qualixar/brief2mp4 v${PKG.version}`);
  console.log(dryRun ? 'Dry run (no files written):' : 'Installing brief2mp4 skill:');
  for (const t of targets) {
    if (!dryRun) copyDirClean(SKILL_SRC, t.dest);
    console.log(`  ${dryRun ? '[dry-run]' : '✓'} ${t.label} -> ${t.dest}`);
  }
  console.log('\nNext steps:');
  console.log('  1. Restart or open a new session in your coding agent so it loads brief2mp4.');
  console.log('  2. Check machine requirements: npx @qualixar/brief2mp4 doctor');
  console.log('  3. Check Anime Mode lanes for your OS/GPU: npx @qualixar/brief2mp4 anime-probe');
  console.log('  4. Also install the sister website motion skill: npx @qualixar/brief2motion\n');
}

const argv = process.argv.slice(2);
const cmd = argv[0];

if (argv.includes('-v') || argv.includes('--version')) {
  console.log(PKG.version);
  process.exit(0);
}
if (argv.includes('-h') || argv.includes('--help')) {
  usage();
  process.exit(0);
}

if (!cmd || cmd === 'install' || cmd.startsWith('--')) {
  runInstall(cmd === 'install' ? argv.slice(1) : argv);
} else if (cmd === 'doctor') {
  if (process.platform === 'win32') {
    console.log(`Node.js: ${process.version}`);
    console.log('Install Python 3.12+ and FFmpeg (winget install Gyan.FFmpeg), then run:');
    console.log('  python plugin/skills/brief2mp4/scripts/anime_probe.py');
    process.exit(0);
  }
  const r = spawnSync('bash', [path.join(SKILL_SRC, 'scripts', 'doctor.sh')], { stdio: 'inherit' });
  process.exit(r.status ?? 1);
} else if (cmd === 'anime-probe') {
  const py = process.platform === 'win32' ? 'python' : 'python3';
  const r = spawnSync(py, [path.join(SKILL_SRC, 'scripts', 'anime_probe.py'), ...argv.slice(1)], { stdio: 'inherit' });
  process.exit(r.status ?? 1);
} else {
  console.error(`Unknown command: ${cmd}\n`);
  usage();
  process.exit(2);
}
