// The hours of the day and the weather: what Minecraft's own light needs to know. A scene names one. Colours from 0 to 1. (The place for real lamps later: a list "lamps" here, read by LIGHT in glsl.js.)
//   sky: how bright the open sky makes things; amb: what is there even without sky; top, fog: the sky above and at the horizon; sun: colour round the sun; glow; size of the sun; where: [from north over east, height] in degrees; air: [begins, whole, most, ground mist]
const c = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16) / 255);
export const LIGHTS = {
  dawn: { sky: c("#e9cdb4"), amb: [.05, .05, .07], top: c("#5d7fb4"), fog: c("#e8b894"), sun: c("#ffb066"), glow: .95, where: [110, 4], clouds: c("#ffd9c0"), air: [30, 240, .85, .10], stars: .1 },
  morning: { sky: c("#fff1dd"), amb: [.05, .05, .06], top: c("#5f93dc"), fog: c("#dfe3e2"), sun: c("#ffe0a8"), glow: .8, where: [115, 14], clouds: c("#fff6ea"), air: [60, 320, .85, .06] },
  noon: { sky: c("#ffffff"), amb: [.05, .05, .05], top: c("#4f8ef0"), fog: c("#c3dcff"), sun: c("#ffffff"), glow: .1, where: [170, 62], clouds: c("#ffffff"), air: [90, 360, .85, 0] },
  golden: { sky: c("#ffdcae"), amb: [.05, .045, .05], top: c("#6a86b8"), fog: c("#f2bd84"), sun: c("#ffa64d"), glow: 1, where: [262, 7], clouds: c("#ffd2a0"), air: [30, 260, .9, .10] },
  dusk: { sky: c("#b9a0ae"), amb: [.05, .05, .08], top: c("#3a4a80"), fog: c("#d58a6a"), sun: c("#ff7a3d"), glow: 1, where: [268, 1], clouds: c("#d99a94"), air: [30, 260, .9, .08], stars: .35 },
  night: { sky: c("#3a4668"), amb: [.05, .05, .08], top: c("#0a1024"), fog: c("#18223c"), sun: c("#5f78b0"), glow: .15, where: [150, 45], clouds: c("#2a3454"), air: [30, 220, .9, .05], stars: .9 },
  grey: { sky: c("#c9ced3"), amb: [.05, .05, .06], top: c("#8f9aa6"), fog: c("#b9c0c5"), sun: c("#c8ccd0"), glow: 0, where: [150, 40], clouds: c("#a9b0b6"), air: [25, 210, .92, .10], dull: 1 },
  storm: { sky: c("#8d959e"), amb: [.05, .05, .06], top: c("#4c5560"), fog: c("#7c858c"), sun: c("#8c949c"), glow: 0, where: [150, 40], clouds: c("#5d666f"), air: [15, 150, .95, .14], dull: 1 },
  smoke: { sky: c("#d8c3a6"), amb: [.05, .05, .05], top: c("#8a8478"), fog: c("#b7a58d"), sun: c("#ffc27a"), glow: .5, where: [230, 22], clouds: c("#a89c8c"), air: [12, 120, .96, .2], dull: .6 },
};
export function lightOf(name, more = {}) { const l = { ...(LIGHTS[name] || (() => { throw new Error(`There is no light "${name}". There are: ${Object.keys(LIGHTS).join(", ")}`); })()), ...more }, [az, h] = l.where, a = az * Math.PI / 180, e = h * Math.PI / 180; l.dir = [Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)]; l.dull ||= 0; return l; }
