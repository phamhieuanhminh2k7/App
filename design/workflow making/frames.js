/* The small pictures: every frame of the made-up videos is drawn here. art = [paper, chart or figure, seed, opening words] */
const rnd = seed => { let a = seed * 7919 + 13; return () => (a = (a * 16807) % 2147483647) / 2147483647; };
const INK = "#2b2723", RED = "#cf3f2b", HAND = "'Ink Free','Segoe Print',cursive";
function shaky(P, r, j = .9) { let d = `M${P[0][0]} ${P[0][1]}`; for (let i = 1; i < P.length; i++) { const [a, b] = P[i - 1], [x, y] = P[i]; d += `Q${((a + x) / 2 + (r() - .5) * j * 3).toFixed(1)} ${((b + y) / 2 + (r() - .5) * j * 3).toFixed(1)} ${x} ${y}`; } return d; }
/** scene 0 = the opening, 1 to 7 = the film growing to its end */
function frame(v, n, box = "0 0 90 160") {
  const [world, what, seed, words] = v.art, r = rnd(seed), inner = world === "paper" ? paper(v, what, n, words, r) : sea(v, what, n, words, r, world === "green");
  return `<svg class="fr" viewBox="${box}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">${inner}</svg>`;
}
function headline(v, n) { return v.heads[Math.min(v.heads.length - 1, Math.floor(Math.max(0, n - 1) / 7 * v.heads.length))]; }
function paper(v, what, n, words, r) {
  let s = `<rect width="90" height="160" fill="#ece2cd" stroke="none"/><path d="M0 0h90v160h-90z" fill="#d8c9a8" opacity=".18" stroke="none"/>`;
  if (!n) { const size = Math.min(27, 116 / Math.max(...words.map(w => w.length))), y = 80 - (words.length - 1) * size * .56; return s + words.map((w, i) => `<text x="45" y="${y + i * size * 1.12}" font-family="${HAND}" font-weight="700" font-size="${size}" text-anchor="middle" fill="${INK}" stroke="none" dominant-baseline="middle">${w}</text>`).join(""); }
  const p = Math.min(1, n / 5.2), line = (d, w = 1.5, c = INK) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}"/>`; let ring = "";
  s += `<text x="45" y="30" font-family="${HAND}" font-weight="700" font-size="${Math.min(11.5, 136 / headline(v, n).length)}" text-anchor="middle" fill="${INK}" stroke="none">${headline(v, n)}</text>`;
  if (what === "grid") { for (let i = 0; i < 48; i++) { const x = 17 + i % 6 * 11.2, y = 50 + Math.floor(i / 6) * 10.6, full = i / 48 < p * 1.05; if (!full) continue; const on = i > 11 && r() > .22; s += `<circle cx="${x + r()}" cy="${y + r()}" r="3.3" fill="${on ? INK : "none"}" stroke="${INK}" stroke-width="1"/>`; } ring = "M12 53c-3-9 10-12 34-12s34 4 33 13-14 12-35 12-31-4-32-12"; }
  else {
    s += line(shaky([[14, 46], [13.5, 90], [14, 132]], r, .4), 1.2) + line(shaky([[14, 132], [48, 132.5], [80, 131.6]], r, .4), 1.2);
    if (what === "bars") { const H = Array.from({ length: 5 }, () => 18 + r() * 38); H[3] = 76; H.forEach((h, i) => { const g = Math.max(0, Math.min(1, p * 5.6 - i)); if (g) s += `<path d="${shaky([[20 + i * 12, 131], [20.5 + i * 12, 131 - h * g], [28 + i * 12, 130.4 - h * g], [28 + i * 12, 131]], r, .3)}" fill="${INK}" fill-opacity="${i === 3 ? .8 : .16}" stroke="${INK}" stroke-width="1.2"/>`; }); ring = "M50 60c0-10 18-11 19 0s-3 14-10 14-10-5-9-14"; }
    else { const P = [[15, 126]]; for (let i = 1; i < 9; i++) P.push([15 + i * 7.6, 126 - i * i * .98 - r() * 7]); const q = Math.max(2, Math.round(P.length * p)); s += line(shaky(P.slice(0, q), r, .7), 2); const e = P[8]; ring = `M${e[0] - 9} ${e[1]}c0-11 17-11 18 0s-4 11-10 11-9-4-8-12`; }
  }
  if (n >= 6) s += line(ring, 2, RED); return s;
}
function sea(v, what, n, words, r, green) {
  const C = green ? ["#dbe6b8", "#9dbb7c", "#5f8f5d", "#356349", "#1c4035", "#0f2824"] : ["#cfe4e4", "#86b8c4", "#4a8ba3", "#28637f", "#15435d", "#0b2940"], k = n / 7;
  const wave = (y, c, a, f, o) => { let d = `M-6 170V${y}`; for (let x = -6; x <= 98; x += 13) d += `q6.5 ${(-a * Math.sin((x + o) * f)).toFixed(1)} 13 ${(a * .5 * Math.sin((x + o) * f * 1.7)).toFixed(1)}`; return `<path d="${d}V170z" fill="#04101a" opacity=".28" stroke="none" transform="translate(0 -2.4)"/><path d="${d}V170z" fill="${c}" stroke="none"/>`; };
  let s = `<rect width="90" height="160" fill="${C[0]}" stroke="none"/><circle cx="${66 - k * 34}" cy="${34 + Math.round(n) % 3 * 5}" r="${11 + Math.round(n) % 4 * 2}" fill="#fff" opacity=".55" stroke="none"/>`;
  const map = Math.round(n) === 4 || Math.round(n) === 6; if (map) { s = `<rect width="90" height="160" fill="${C[3]}" stroke="none"/>` + `<path d="M-4 -4h52c4 14-8 20-4 32s-14 14-18 26-20 10-30 8z" fill="#04101a" opacity=".3" stroke="none" transform="translate(1 3)"/><path d="M-4 -4h52c4 14-8 20-4 32s-14 14-18 26-20 10-30 8z" fill="${C[0]}" stroke="none"/><path d="M96 92c-12 0-16 10-26 14s-6 18-16 24 2 20-6 34h48z" fill="${C[1]}" stroke="none"/>` + `<path d="M24 52c6 24 30 18 32 36s-26 20-24 40" fill="none" stroke="#f2b45a" stroke-width="2.4" stroke-dasharray="${Math.round(n) === 4 ? "4 4 4 4 4 4 4 4 0 200" : "4 4"}"/><circle cx="24" cy="52" r="3" fill="#f2b45a" stroke="none"/>`; return s; }
  s += wave(56, C[1], 7, .09, n * 11) + wave(80, C[2], 8, .07, 20 + n * 17);
  const y = what === "bird" ? 58 - n * 2 : 98, x = 16 + n * 3.4;
  if (n) s += what === "eel" ? `<g transform="translate(${x - 8} ${y}) rotate(${-10 + n * 4})"><path d="M0 0c8-13 16 9 25-2s15-9 21-2" fill="none" stroke="#04101a" stroke-opacity=".3" stroke-width="8" transform="translate(1 3)"/><path d="M0 0c8-13 16 9 25-2s15-9 21-2" fill="none" stroke="#f2b45a" stroke-width="7"/><circle cx="46" cy="-4.4" r="1" fill="#14202a" stroke="none"/></g>`
    : `<g transform="translate(${x + 6} ${y + 8}) rotate(-8)"><path d="M-14 4C-2-3 10-2 20-6l11-3-9 7C14 6 0 10-14 4z" fill="#f2b45a" stroke="none"/><path d="M0 0c-4-14-14-20-22-21 3 9 8 18 16 22z" fill="#d98f3a" stroke="none"/><path d="M4 0c4-13 0-20-6-28-3 10-4 19-2 28z" fill="#f7cd86" stroke="none"/></g>`;
  s += wave(112, C[3], 8, .08, 5 + n * 26) + wave(134, C[4], 7, .1, 31 + n * 37);
  if (!n) return s + words.map((w, i) => `<text x="45" y="${74 + i * 13}" font-family="'Segoe UI Light','Segoe UI'" font-size="${Math.min(12, 116 / w.length)}" letter-spacing="1.4" text-anchor="middle" fill="#fff" stroke="none">${w}</text>`).join("");
  return s + `<text x="45" y="149" font-family="'Segoe UI'" font-size="5.6" letter-spacing=".9" text-anchor="middle" fill="#fff" stroke="none">${headline(v, n).toUpperCase()}</text>`;
}
const wavePath = (seed, pauses = [], n = 96) => { const r = rnd(seed); let d = ""; for (let i = 0; i < n; i++) { const t = i / n; if (pauses.some(p => t > p - .012 && t < p + .026)) continue; const h = 2 + 7 * Math.abs(Math.sin(i * .61 + seed)) * (.35 + r() * .65); d += `M${(t * 200).toFixed(1)} ${(10 - h).toFixed(1)}v${(h * 2).toFixed(1)}`; } return d; };
