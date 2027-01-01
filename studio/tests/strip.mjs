// node strip.mjs <out folder> name,name {json}
import { open } from "../drive.mjs"; import { createWriteStream } from "node:fs"; const D = process.env.STUDIO || "D:/App data/Trying out/studio data/Studio", [, , OUT, names, o = "{}"] = process.argv;
const b = await open({ pack: D + "/packs/minecraft", motion: D + "/motion", cast: "D:/App data/Workspace/Projects/War shorts/Code/characters/cast", out: OUT }, n => createWriteStream(OUT + "/" + n));
try { console.log(await b.run(`return await studio.strip(${JSON.stringify(names.split(","))}, ${o})`)); } catch (e) { console.log(String(e.stack || e).slice(0, 2500)); } if (b.says.length) console.log(b.says.join("\n").slice(0, 1500)); b.close(); setTimeout(() => process.exit(), 400);
