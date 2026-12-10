#!/usr/bin/env node
// Solix Empower 2026 – 8-second LinkedIn session post renderer.
//
//   node render.mjs                      # render every row of sessions.csv
//   node render.mjs --only K01,P01       # render selected ids
//   node render.mjs --csv other.csv --out ../output/social_posts
//
// Each row -> <out>/<id>_<format>.mp4 (8 s, 30 fps, H.264 + AAC) and a <id>_<format>_thumb.jpg
import { createRequire } from "node:module";
import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { fileURLToPath, pathToFileURL } from "node:url";

const { chromium } = createRequire(import.meta.url)("playwright");
const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const CSV = path.resolve(HERE, opt("--csv", "sessions.csv"));
const OUT = path.resolve(HERE, opt("--out", "../output/social_posts"));
const ONLY = (opt("--only", "") || "").split(",").map(s => s.trim()).filter(Boolean);
const EVENT = JSON.parse(fs.readFileSync(path.join(HERE, "event.json"), "utf8"));
const FPS = 30, DUR = 8, MEDIA_IN = 1.0, MEDIA_DUR = 5.0;
const SIZES = { "4x5": [1080, 1350], "1x1": [1080, 1080] };

function parseCSV(text) {
  const rows = []; let row = [], f = "", q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { f += '"'; i++; } else if (c === '"') q = false; else f += c; }
    else if (c === '"') q = true;
    else if (c === ",") { row.push(f); f = ""; }
    else if (c === "\n" || c === "\r") { if (c === "\r" && text[i + 1] === "\n") i++; row.push(f); rows.push(row); row = []; f = ""; }
    else f += c;
  }
  if (f.length || row.length) { row.push(f); rows.push(row); }
  const head = rows.shift().map(h => h.trim().replace(/^﻿/, "").toLowerCase());
  return rows.filter(r => r.some(x => x.trim())).map(r => Object.fromEntries(head.map((h, i) => [h, (r[i] || "").trim()])));
}

const VIDEO = /\.(mp4|mov|m4v|mkv|webm|avi|mxf)$/i, IMAGE = /\.(jpe?g|png|webp)$/i;
const hasAudio = f => /audio/.test(spawnSync("ffprobe", ["-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", f]).stdout + "");

async function renderOne(browser, row, format) {
  const id = row.id || "post";
  const [W, H] = SIZES[format];
  const people = [];
  for (let i = 1; i <= 6; i++) if (row[`name${i}`]) people.push({ name: row[`name${i}`], designation: row[`designation${i}`] || "", company: row[`company${i}`] || "" });

  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "solixpost-"));
  let frames = [], image = "", mediaFile = "", start = parseFloat(row.media_start || "0") || 0;
  if (row.media) {
    mediaFile = path.resolve(HERE, row.media);
    if (!fs.existsSync(mediaFile)) throw new Error(`media not found: ${mediaFile}`);
    if (VIDEO.test(mediaFile)) {
      const r = spawnSync("ffmpeg", ["-v", "error", "-y", "-ss", String(start), "-t", String(MEDIA_DUR), "-i", mediaFile,
        "-vf", `fps=${FPS},scale='min(1600,iw)':-2`, "-q:v", "2", path.join(tmp, "f%04d.jpg")]);
      if (r.status) throw new Error("ffmpeg extract failed: " + r.stderr);
      frames = fs.readdirSync(tmp).filter(f => f.endsWith(".jpg")).sort().map(f => pathToFileURL(path.join(tmp, f)).href);
    } else if (IMAGE.test(mediaFile)) image = pathToFileURL(mediaFile).href;
    else throw new Error("unsupported media type: " + mediaFile);
  }

  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.addInitScript(() => { window.__RENDERER__ = true; });
  await page.goto(pathToFileURL(path.join(HERE, "template.html")).href);
  await page.evaluate(cfg => window.setup(cfg), {
    ...EVENT, format, type: (row.type || "keynote").toLowerCase(), label: row.label || "", title: row.title || "",
    people, frames, image, fps: FPS, cutout: /\.png$/i.test(row.media || "") && row.cutout !== "no", focus: row.media_focus ? row.media_focus.trim().split(/\s+/).concat("40").slice(0, 2).map(v => v.replace(/%?$/, "%")).join(" ") : "", zoomTo: row.zoom_to ? row.zoom_to.trim().split(/\s+/).map(v => v.replace(/%?$/, "%")).join(" ") : ""
  });

  fs.mkdirSync(OUT, { recursive: true });
  const base = path.join(OUT, `${id}_${format}`);
  const audio = mediaFile && VIDEO.test(mediaFile) && row.keep_audio !== "no" && hasAudio(mediaFile);
  const ff = ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-"];
  // optional background music (column "music", e.g. ../source/audio/music12.wav, with "music_start" seconds)
  const musicFile = row.music ? path.resolve(HERE, row.music) : "";
  const chains = [], labels = [];
  let n = 1;
  if (audio) { ff.push("-ss", String(start), "-t", String(MEDIA_DUR), "-i", mediaFile);
    chains.push(`[${n}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.3,afade=t=out:st=${MEDIA_DUR - 0.6}:d=0.6,adelay=${MEDIA_IN * 1000}|${MEDIA_IN * 1000},apad,atrim=0:${DUR}[c]`); labels.push("[c]"); n++; }
  if (musicFile) { ff.push("-ss", String(parseFloat(row.music_start || "0") || 0), "-t", String(DUR), "-i", musicFile);
    chains.push(`[${n}:a]aresample=48000,aformat=channel_layouts=stereo,volume=${audio ? 0.35 : 0.85},afade=t=in:d=0.4,afade=t=out:st=${DUR - 1.2}:d=1.2,apad,atrim=0:${DUR}[m]`); labels.push("[m]"); n++; }
  if (labels.length) ff.push("-filter_complex", chains.join(";") + ";" + (labels.length > 1 ? `${labels.join("")}amix=inputs=2:normalize=0,alimiter=limit=0.9[a]` : `${labels[0]}anull[a]`), "-map", "0:v", "-map", "[a]");
  else ff.push("-f", "lavfi", "-t", String(DUR), "-i", "anullsrc=r=48000:cl=stereo");
  ff.push("-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-r", String(FPS),
    "-c:a", "aac", "-b:a", "192k", "-t", String(DUR), "-movflags", "+faststart", base + ".mp4");
  const enc = spawn("ffmpeg", ff, { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise((res, rej) => enc.on("close", c => c ? rej(new Error("ffmpeg exit " + c)) : res()));

  for (let f = 0; f < FPS * DUR; f++) {
    await page.evaluate(t => window.renderAt(t), f / FPS);
    const buf = await page.screenshot({ type: "jpeg", quality: 95 });
    if (!enc.stdin.write(buf)) await new Promise(r => enc.stdin.once("drain", r));
    if (f === Math.round(4.2 * FPS)) fs.writeFileSync(base + "_thumb.jpg", buf);
  }
  enc.stdin.end(); await done;
  await page.close();
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log("✔", path.relative(process.cwd(), base + ".mp4"));
}

const rows = parseCSV(fs.readFileSync(CSV, "utf8")).filter(r => !ONLY.length || ONLY.includes(r.id));
if (!rows.length) { console.error("No rows to render."); process.exit(1); }
const browser = await chromium.launch();
let failed = 0;
for (const row of rows) {
  const fmts = (row.format || "4x5").toLowerCase() === "both" ? ["4x5", "1x1"] : [(row.format || "4x5").toLowerCase()];
  for (const fmt of fmts) {
    if (!SIZES[fmt]) { console.error(`✘ ${row.id}: format must be 4x5, 1x1 or both`); failed++; continue; }
    try { await renderOne(browser, row, fmt); } catch (e) { failed++; console.error(`✘ ${row.id} ${fmt}: ${e.message}`); }
  }
}
await browser.close();
process.exit(failed ? 1 : 0);
