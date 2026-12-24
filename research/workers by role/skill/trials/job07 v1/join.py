# joins the three role files into page.html (the picture is drawn by this code, roles give only names and seconds)
import json, sys, os
def load(p):
    t = open(p, encoding="utf-8").read()
    a, b = t.find("{"), t.rfind("}")
    return json.loads(t[a:b+1])

JS = r"""
const F='abcdefgh', S=120, X0=60, Y0=480;
const xy = q => [X0+F.indexOf(q[0])*S+S/2, Y0+(8-Number(q[1]))*S+S/2];
const GLYPH={king:'\u265A',queen:'\u265B',rook:'\u265C',bishop:'\u265D',knight:'\u265E',pawn:'\u265F'};
function state(t){
  const ps = DATA.position.pieces.map(p=>({...p, at:xy(p.square), sq:p.square, moving:false}));
  for(const m of DATA.moves.moves){
    if(t < m.start) continue;
    const p = ps.find(q=>q.sq===m.from); if(!p) continue;
    const k = Math.min(1,(t-m.start)/(m.end-m.start)), a=xy(m.from), b=xy(m.to);
    p.at=[a[0]+(b[0]-a[0])*k, a[1]+(b[1]-a[1])*k];
    if(k>=1) p.sq=m.to; else p.moving=true;
  }
  return ps;
}
function between(a,b){
  const x=F.indexOf(a[0]), y=Number(a[1]), dx=F.indexOf(b[0])-x, dy=Number(b[1])-y, n=Math.max(Math.abs(dx),Math.abs(dy)), out=[];
  for(let i=0;i<=n;i++) out.push(F[x+Math.sign(dx)*i]+(y+Math.sign(dy)*i));
  return out;
}
function draw(c,t){
  const C=DATA.callouts;
  c.fillStyle='#1b1e26'; c.fillRect(0,0,1080,1920);
  const lit = (t>=C.light.at && t<=C.light.until) ? between(C.light.from,C.light.to) : [];
  for(let f=0;f<8;f++) for(let r=1;r<=8;r++){
    const q=F[f]+r, [x,y]=xy(q);
    c.fillStyle = lit.includes(q) ? '#e5484d' : ((f+r)%2 ? '#769656' : '#eeeed2');
    c.fillRect(x-S/2,y-S/2,S,S);
  }
  c.textAlign='center'; c.textBaseline='middle';
  c.fillStyle='#cfd3dc'; c.font='36px sans-serif';
  for(let i=0;i<8;i++){ c.fillText(F[i], X0+i*S+S/2, Y0+8*S+30); c.fillText(String(8-i), X0-30, Y0+i*S+S/2); }
  c.font='100px serif'; c.lineWidth=5;
  for(const p of state(t)){
    c.strokeStyle = p.side==='white' ? '#222222' : '#eeeeee';
    c.fillStyle = p.side==='white' ? '#ffffff' : '#111111';
    c.strokeText(GLYPH[p.kind]+'\uFE0E', p.at[0], p.at[1]); c.fillText(GLYPH[p.kind]+'\uFE0E', p.at[0], p.at[1]);
  }
  c.fillStyle='#ffffff'; c.font='bold 90px sans-serif';
  if(t>=C.title.from && t<C.title.to) c.fillText(C.title.text, 540, 280);
  for(const k of C.captions) if(t>=k.from && t<k.to) c.fillText(k.text, 540, 1620);
}
"""
def join(d, out):
    data = {n: load(os.path.join(d, n + ".json")) for n in ("position", "moves", "callouts")}
    js = "const DATA=" + json.dumps(data) + ";" + JS
    html = ('<!doctype html><meta charset="utf-8"><canvas id="c" width="1080" height="1920" style="height:95vh"></canvas><script>' + js +
            "const c=document.getElementById('c').getContext('2d');let t0;function f(n){t0??=n;draw(c,((n-t0)/1000)%20);requestAnimationFrame(f)}requestAnimationFrame(f)</script>")
    open(out, "w", encoding="utf-8").write(html)
    open(out + ".js", "w", encoding="utf-8").write(js)
    return data
if __name__ == "__main__":
    join(sys.argv[1], sys.argv[2])
