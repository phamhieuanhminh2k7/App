// Lets an agent that can only look at single pictures see what happens in a public YouTube video (private study).
// It opens the public watch page in a fresh, visible Chrome window like any visitor, and pictures what the page's own player shows.
// No sign-in, no cookies of another browser, no download of the video. If the page does not simply play, it says why and stops.
// usage: node tools/watch.mjs <youtube url or id> [--every 1] [--out cache/watch]
// writes <out>/<id>/sheet NN.png (frames in time order, second in the corner, yellow = added at a cut), words.txt, info.json
import { spawn } from "node:child_process";
import { mkdtempSync, mkdirSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

const APP = resolve(decodeURIComponent(new URL("..", import.meta.url).pathname).replace(/^\/([A-Za-z]:)/, "$1"));
const sleep = ms => new Promise(f => setTimeout(f, ms));
const STEP = 0.25, CUT = 30, NEAR = 0.3;   // seconds between compared pictures; mean colour change (0-255) that counts as a cut; no extra frame this close to another

const args = process.argv.slice(2), opt = { every: "1", out: "cache/watch", wide: "" }; let what = "";
for (let i = 0; i < args.length; i++) { if (args[i] === "--every" || args[i] === "--out" || args[i] === "--wide") opt[args[i].slice(2)] = args[++i]; else what = args[i]; }
const id = /^[\w-]{11}$/.test(what) ? what : (what.match(/(?:[?&]v=|youtu\.be\/|\/shorts\/|\/live\/|\/embed\/)([\w-]{11})(?![\w-])/) || [])[1];
const every = Number(opt.every);
if (!id || !(every > 0) || !opt.out) { console.log("usage: node tools/watch.mjs <youtube url or id> [--every 1] [--out cache/watch]"); process.exit(1); }

// ---- these run inside the page ----
function setup() {
  const W = window.__watch = { frames: [], cuts: [], last: null };
  const small = document.createElement("canvas"); small.width = small.height = 32;
  const sg = small.getContext("2d", { willReadFrequently: true }), wait = ms => new Promise(f => setTimeout(f, ms));
  const player = () => document.querySelector("#movie_player"), video = () => player()?.querySelector("video");
  W.ad = () => !!player()?.classList.contains("ad-showing");
  // what the page says when it does not play ("" = nothing in the way)
  W.wall = () => {
    if (!/(^|\.)youtube\.com$/.test(location.hostname) || location.hostname.startsWith("consent.")) return "the page went to " + location.hostname + ": " + document.body.innerText.slice(0, 300);
    const c = document.querySelector("ytd-consent-bump-v2-lightbox"); if (c && c.getClientRects().length && c.innerText.trim()) return "a consent question is in the way: " + c.innerText.trim().slice(0, 300);
    let p; try { p = player()?.getPlayerResponse?.()?.playabilityStatus; } catch { }
    if (p && p.status !== "OK") return p.status + ": " + [p.reason, ...(p.messages || [])].filter(Boolean).join(" ");
    const e = document.querySelector("#movie_player .ytp-error"); return e && e.getClientRects().length ? e.innerText.trim() : "";
  };
  W.state = () => {
    const v = video(); let d; try { d = player()?.getPlayerResponse?.()?.videoDetails; } catch { }
    if (v) { v.muted = true; if (v.paused) v.play().catch(() => { }); }
    return { wall: W.wall(), ad: W.ad(), ready: !!(v && v.readyState >= 2 && v.videoWidth && isFinite(v.duration)), live: !!d?.isLive, duration: v?.duration, w: v?.videoWidth, h: v?.videoHeight,
      details: d && { id: d.videoId, title: d.title, channel: d.author, seconds: Number(d.lengthSeconds), views: Number(d.viewCount) } };
  };
  W.pause = () => video().pause();
  W.size = (fw, fh) => { W.fw = fw; W.fh = fh; };
  // look at the given moments ({t, keep}); stops early when an advertisement or a wall comes up
  W.look = async (moments, CUT, NEAR) => {
    let done = 0;
    for (const { t, keep } of moments) {
      const v = video(); if (!v || W.ad()) return { done, ad: W.ad(), wall: W.wall() };
      v.muted = true; v.pause();
      if (Math.abs(v.currentTime - t) > 0.001 || v.seeking) {
        const ok = await new Promise(f => { const on = () => { clearTimeout(k); f(true); }, k = setTimeout(() => { v.removeEventListener("seeked", on); f(false); }, 20000); v.addEventListener("seeked", on, { once: true }); v.currentTime = t; });
        if (!ok) return { done, ad: W.ad(), wall: W.wall() || (W.ad() ? "" : "the player did not reach second " + t + " within 20 s") };
      }
      await wait(120); if (W.ad()) return { done, ad: true, wall: "" };
      sg.drawImage(v, 0, 0, 32, 32); const now = sg.getImageData(0, 0, 32, 32).data; let sum = 0;
      if (W.last) for (let i = 0; i < now.length; i += 4) sum += Math.abs(now[i] - W.last[i]) + Math.abs(now[i + 1] - W.last[i + 1]) + Math.abs(now[i + 2] - W.last[i + 2]);
      const cut = !!W.last && sum / (32 * 32 * 3) > CUT; W.last = now; if (cut) W.cuts.push(t);
      if (keep || (cut && !W.frames.some(f => Math.abs(f.t - t) <= NEAR) && !moments.some(m => m.keep && Math.abs(m.t - t) <= NEAR))) {
        const c = document.createElement("canvas"); c.width = W.fw; c.height = W.fh; const g = c.getContext("2d"); g.imageSmoothingQuality = "high"; g.drawImage(v, 0, 0, W.fw, W.fh);
        W.frames.push({ t, c, added: !keep });
      }
      done++;
    }
    return { done, ad: false, wall: "" };
  };
  W.sheet = (n, cols, rows) => {
    const part = W.frames.slice(n * cols * rows, (n + 1) * cols * rows), c = document.createElement("canvas");
    c.width = Math.min(cols, part.length) * W.fw; c.height = Math.ceil(part.length / cols) * W.fh;
    const g = c.getContext("2d"); g.fillStyle = "#222"; g.fillRect(0, 0, c.width, c.height); g.font = "bold 15px Arial"; g.textBaseline = "top";
    part.forEach((f, i) => {
      const x = (i % cols) * W.fw, y = Math.floor(i / cols) * W.fh, s = String(f.t); g.drawImage(f.c, x, y);
      g.strokeStyle = "#222"; g.strokeRect(x + .5, y + .5, W.fw - 1, W.fh - 1);
      g.fillStyle = "#000"; g.fillRect(x, y, g.measureText(s).width + 8, 20); g.fillStyle = f.added ? "#ffe000" : "#fff"; g.fillText(s, x + 4, y + 3);
    });
    return c.toDataURL("image/png");
  };
  W.words = async () => {
    const open = () => [...document.querySelectorAll("ytd-engagement-panel-section-list-renderer")].find(p => (p.getAttribute("target-id") || "").includes("transcript") && (p.getAttribute("visibility") || "").endsWith("EXPANDED"));
    document.querySelector("#description #expand, #expand")?.click(); await wait(1000);
    for (let i = 0; i < 3; i++) {
      const b = [...document.querySelectorAll("button")].filter(b => b.textContent.trim() === "Show transcript").pop();
      if (b) b.click(); await wait(4000);
      const s = open()?.innerText.trim() || ""; if (/\d:\d\d/.test(s)) return s;
    }
    return "";
  };
}

// ---- Chrome ----
const dir = mkdtempSync(join(tmpdir(), "watch-"));
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--remote-debugging-port=0", `--user-data-dir=${dir}`, "--mute-audio", "--no-first-run", "--no-default-browser-check", "--lang=en-US", "--window-size=1300,900", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
let code = 0;
try {
  const port = await new Promise((f, r) => { let s = ""; chrome.on("error", r); chrome.stderr.on("data", d => { s += d; const m = s.match(/127\.0\.0\.1:(\d+)/); if (m) f(m[1]); }); setTimeout(() => r(new Error("Chrome did not start")), 15000); });
  let page; for (let i = 0; i < 20 && !page; i++) { page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(p => p.type === "page"); if (!page) await sleep(250); }
  if (!page) throw new Error("Chrome opened no page");
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise((f, r) => { ws.onopen = f; ws.onerror = () => r(new Error("could not talk to Chrome")); });
  let n = 0; const calls = new Map();
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { calls.get(d.id)?.f(d); calls.delete(d.id); } };
  ws.onclose = () => { for (const c of calls.values()) c.r(new Error("the Chrome window was closed")); };
  const call = (method, params = {}) => new Promise((f, r) => { calls.set(++n, { f, r }); ws.send(JSON.stringify({ id: n, method, params })); });
  const run = async expression => {
    const d = await call("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (d.error || d.result.exceptionDetails) throw new Error("in the page: " + (d.error?.message || d.result.exceptionDetails.exception?.description || d.result.exceptionDetails.text));
    return d.result.result.value;
  };

  await call("Page.navigate", { url: `https://www.youtube.com/watch?v=${id}` });
  // wait until the page plays the video itself (an advertisement before it simply runs to its end)
  const ready = async () => {
    let s, idle = 0;
    for (const end = Date.now() + 240000; Date.now() < end; await sleep(1000)) {
      try { s = await run(`(() => { if (location.href === "about:blank" || !document.body) return null; if (!window.__watch) (${setup})(); return __watch.state(); })()`); } catch (e) { if (/closed/.test(e.message)) throw e; continue; }   // the page is still changing
      if (s?.wall) throw new Error("the page did not play. It said: " + s.wall);
      if (s?.ready && !s.ad && s.details?.id === id && Math.abs(s.duration - s.details.seconds) < 3) return s;
      if (s?.live) throw new Error("this is a live broadcast, not a finished video");
      idle = s?.ad ? 0 : idle + 1; if (idle > 45) break;
    }
    throw new Error("the page did not play the video." + (await run("document.hidden") ? " Its window was not visible (screen off, or covered by another window), and Chrome loads no video then." : "") + " It showed: " + String(await run("document.title + ' | ' + document.body.innerText.slice(0, 300)")).replace(/\s+/g, " "));
  };
  const s = await ready(); await run("__watch.pause()");
  const upright = s.h > s.w, fw = Number(opt.wide) || (upright ? 120 : 200), fh = Math.round(fw * s.h / s.w), cols = Math.max(1, Math.floor((opt.wide ? 1620 : 1200) / fw)), rows = Math.max(1, Math.floor((opt.wide ? 960 : 900) / fh));   // --wide 270: larger stills, for watchers that have to read them
  await run(`__watch.size(${fw}, ${fh})`);

  const last = s.duration - 0.3, moments = new Map(), r3 = x => Math.round(x * 1000) / 1000;   // never touch the very end: the page would go on to another video
  for (let i = 0; i * STEP <= last; i++) moments.set(r3(i * STEP), false);
  for (let i = 0; i * every <= last; i++) moments.set(r3(i * every), true);
  const list = [...moments].map(([t, keep]) => ({ t, keep })).sort((a, b) => a.t - b.t);
  console.error(`${s.details.title} (${s.details.seconds} s): looking at ${list.length} moments`);
  let stuck = 0;
  for (let i = 0; i < list.length;) {
    const d = await run(`__watch.look(${JSON.stringify(list.slice(i, i + 20))}, ${CUT}, ${NEAR})`);
    if (d.wall) throw new Error("the page stopped playing: " + d.wall);
    stuck = d.done ? 0 : stuck + 1; if (stuck > 5) throw new Error("the page stopped playing at second " + list[i].t);
    i += d.done; if (d.done < 20 && i < list.length) { await ready(); await run("__watch.pause()"); }
    if (Math.floor(i / 200) > Math.floor((i - d.done) / 200)) console.error(`  second ${Math.round(list[Math.min(i, list.length - 1)].t)}`);
  }

  const out = resolve(APP, opt.out, id); mkdirSync(out, { recursive: true });
  for (const f of readdirSync(out)) if (/^sheet \d+\.png$/.test(f) || f === "words.txt" || f === "info.json") rmSync(join(out, f));
  const put = (name, data) => { writeFileSync(join(out, name), data); console.log(join(opt.out, id, name).replaceAll("\\", "/")); };
  const got = await run("({ frames: __watch.frames.map(f => f.t), cuts: __watch.cuts })"), sheets = Math.ceil(got.frames.length / (cols * rows));
  for (let i = 0; i < sheets; i++) put(`sheet ${String(i + 1).padStart(2, "0")}.png`, Buffer.from((await run(`__watch.sheet(${i}, ${cols}, ${rows})`)).split(",")[1], "base64"));
  const words = await run("__watch.words()"); if (words) put("words.txt", words + "\n"); else console.error("the page showed no transcript");
  put("info.json", JSON.stringify({ id, title: s.details.title, channel: s.details.channel, seconds: s.details.seconds, views: s.details.views, width: s.w, height: s.h, every, wide: fw, sheets, transcript: !!words, frames: got.frames, cuts: got.cuts }, null, 1));
  await Promise.race([call("Browser.close"), sleep(3000)]).catch(() => { });
} catch (e) { console.log("Could not watch " + id + ": " + e.message); code = 1; }
if (chrome.exitCode === null && chrome.pid) await new Promise(f => spawn("taskkill", ["/T", "/F", "/PID", String(chrome.pid)], { stdio: "ignore", windowsHide: true }).on("close", f).on("error", f));
for (let i = 0; i < 10; i++) { try { rmSync(dir, { recursive: true, force: true }); break; } catch { await sleep(500); } }
process.exit(code);
