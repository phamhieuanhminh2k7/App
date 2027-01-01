import { open } from "../drive.mjs"; import { createWriteStream } from "node:fs";
const D = "D:/App data/Trying out/studio data/Studio", OUT = process.argv[2]; const b = await open({ pack: D + "/packs/minecraft", cast: "D:/App data/Workspace/Projects/War shorts/Code/characters/cast", out: OUT }, n => createWriteStream(OUT + "/" + n));
try { console.log(await b.run("const r=await studio.test(); await studio.shot(); return r")); } catch (e) { console.log(String(e).slice(0, 3000)); } console.log(b.says.join("\n").slice(0, 1500)); b.close(); setTimeout(() => process.exit(), 500);
