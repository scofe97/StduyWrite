#!/usr/bin/env node
/**
 * Deterministic Playwright + ffmpeg HiDPI flat-vector GIF renderer
 * Output: ../01-01.vmx-exit-entry.gif (2160x1216 @ 20 fps [50ms/frame], 0.8x speed ~19.75s active + 6.00s hold)
 *
 * Usage:
 *   NODE_PATH="$HOME/.nvm/versions/node/v20.18.1/lib/node_modules" \
 *   PLAYWRIGHT_BROWSERS_PATH="$HOME/Library/Caches/ms-playwright" \
 *   node ./vm-01-01.vmx-exit-entry.render-gif.js [--preview]
 */
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');

const WIDTH = 1080;
const HEIGHT = 608;
const DEVICE_SCALE_FACTOR = 2; // 2160x1216 Retina HiDPI capture
const FRAME_DELAY_CS = Number(process.env.FRAME_DELAY_CS || 5); // 50ms/frame (20 fps; exact multiple of GIF 10ms tick; <= 2.50 MiB optimal)
const FRAMERATE_ARG = `100/${FRAME_DELAY_CS}`;
const FRAME_DT_SEC = FRAME_DELAY_CS / 100;
const ACTIVE_DURATION_SEC = 15.8;
const PLAYBACK_SPEED = 0.8;    // 0.8x playback speed (19.75s target active)
const ACTIVE_PLAYBACK_SEC = ACTIVE_DURATION_SEC / PLAYBACK_SPEED;
const HOLD_DURATION_SEC = 6.0;

const GEN_DIR = __dirname;
const HTML_PATH = path.join(GEN_DIR, 'vm-01-01.vmx-exit-entry.html');
const OUT_GIF = process.env.OUT_GIF || path.resolve(GEN_DIR, '..', '01-01.vmx-exit-entry.gif');
const FRAMES_DIR = process.env.FRAMES_DIR || '/tmp/vpilot-vmexit-frames-raw';
const PREVIEW_DIR = '/tmp/vpilot-vmexit-preview';
const FFMPEG = process.env.FFMPEG_BIN || '/opt/homebrew/bin/ffmpeg';

const isPreview = process.argv.includes('--preview');

async function main() {
  const targetDir = isPreview ? PREVIEW_DIR : FRAMES_DIR;
  fs.mkdirSync(targetDir, { recursive: true });

  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({
    viewport: { width: WIDTH, height: HEIGHT },
    deviceScaleFactor: DEVICE_SCALE_FACTOR,
  });

  await page.goto(`file://${HTML_PATH}`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);

  if (isPreview) {
    const keyframes = [
      { name: 'preview-1a-problem.png',    t: 0.85 },
      { name: 'preview-1b-ortho.png',      t: 3.10 },
      { name: 'preview-1to2-breather.png', t: 3.95 },
      { name: 'preview-1to2-fadein.png',   t: 4.18 },
      { name: 'preview-2a-syscall.png',    t: 5.05 },
      { name: 'preview-2b-exit.png',       t: 6.10 },
      { name: 'preview-2c-hostload.png',   t: 8.45 },
      { name: 'preview-2to3-fade.png',     t: 9.60 },
      { name: 'preview-3a-kvm.png',        t: 10.60 },
      { name: 'preview-3b-qemu.png',       t: 12.15 },
      { name: 'preview-3c-resume.png',     t: 14.15 },
      { name: 'preview-3d-freeze.png',     t: 15.80 },
    ];
    for (const kf of keyframes) {
      await page.evaluate((sec) => window.setTime(sec), kf.t);
      await page.screenshot({ path: path.join(PREVIEW_DIR, kf.name) });
    }
    await browser.close();
    console.log(`Rendered ${keyframes.length} preview keyframes into ${PREVIEW_DIR}`);
    return;
  }

  for (const f of fs.readdirSync(FRAMES_DIR)) {
    fs.unlinkSync(path.join(FRAMES_DIR, f));
  }

  const activeFrames = Math.round(ACTIVE_PLAYBACK_SEC / FRAME_DT_SEC);
  const totalCaptured = activeFrames + 1;

  for (let i = 0; i < totalCaptured; i++) {
    const t = Math.min(ACTIVE_DURATION_SEC, i * FRAME_DT_SEC * PLAYBACK_SPEED);
    await page.evaluate((sec) => window.setTime(sec), t);
    const fname = `frame_${String(i).padStart(4, '0')}.png`;
    await page.screenshot({ path: path.join(FRAMES_DIR, fname) });
  }
  await browser.close();
  console.log(`Captured ${totalCaptured} frames (${WIDTH * DEVICE_SCALE_FACTOR}x${HEIGHT * DEVICE_SCALE_FACTOR}, ${FRAME_DELAY_CS * 10}ms/frame) into ${FRAMES_DIR}`);

  // Single-pass optimal global palette (stats_mode=full preserves static text AA)
  // + dither=none (zero Bayer grain on flat dark surfaces) + diff_mode=rectangle
  // + -final_delay in centiseconds for exact 6.00s freeze on last frame.
  const finalDelayCs = Math.round(HOLD_DURATION_SEC * 100);
  execFileSync(FFMPEG, [
    '-y',
    '-framerate', FRAMERATE_ARG,
    '-i', path.join(FRAMES_DIR, 'frame_%04d.png'),
    '-filter_complex',
    '[0:v]split[s0][s1];[s0]palettegen=max_colors=256:stats_mode=full[p];[s1][p]paletteuse=dither=none:diff_mode=rectangle',
    '-loop', '0',
    '-final_delay', String(finalDelayCs),
    OUT_GIF,
  ], { stdio: 'inherit' });

  const sizeBytes = fs.statSync(OUT_GIF).size;
  console.log(`Built ${path.basename(OUT_GIF)}: ${sizeBytes} bytes (${(sizeBytes / 1024 / 1024).toFixed(2)} MB)`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
