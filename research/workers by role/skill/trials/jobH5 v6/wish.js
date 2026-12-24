const {load,bbox}=require("./check.js");const [o,n]=process.argv.slice(2);
function P(file){const f=load(file)(30),R={};for(const it of f.items){if(it.thing){const b=bbox(it),a=R[it.thing];R[it.thing]=a?[Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[2],b[2]),Math.max(a[3],b[3])]:b;}}return R;}
const a=P(o),b=P(n),out=[];
if(!(b.tower[1]<=b.reservoir[1]+1))out.push(`tower top ${Math.round(b.tower[1])} is not as high as the reservoir top ${Math.round(b.reservoir[1])}`);
for(const k in a)if(k!=="tower"&&k!=="rain"&&JSON.stringify(a[k].map(Math.round))!==JSON.stringify((b[k]||[]).map(Math.round)))out.push(`${k} changed, nobody asked`);
console.log(out.length+" wish faults");console.log(out.join("\n"));
