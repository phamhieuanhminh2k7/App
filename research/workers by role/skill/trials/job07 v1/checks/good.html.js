const DATA={"position": {"pieces": [{"id": "a1", "side": "white", "kind": "rook", "square": "a1"}, {"id": "a2", "side": "white", "kind": "pawn", "square": "a2"}, {"id": "a7", "side": "black", "kind": "pawn", "square": "a7"}, {"id": "a8", "side": "black", "kind": "rook", "square": "a8"}, {"id": "b1", "side": "white", "kind": "knight", "square": "b1"}, {"id": "b2", "side": "white", "kind": "pawn", "square": "b2"}, {"id": "b7", "side": "black", "kind": "pawn", "square": "b7"}, {"id": "b8", "side": "black", "kind": "knight", "square": "b8"}, {"id": "c1", "side": "white", "kind": "bishop", "square": "c1"}, {"id": "c2", "side": "white", "kind": "pawn", "square": "c2"}, {"id": "c7", "side": "black", "kind": "pawn", "square": "c7"}, {"id": "c8", "side": "black", "kind": "bishop", "square": "c8"}, {"id": "d1", "side": "white", "kind": "queen", "square": "d1"}, {"id": "d2", "side": "white", "kind": "pawn", "square": "d2"}, {"id": "d7", "side": "black", "kind": "pawn", "square": "d7"}, {"id": "d8", "side": "black", "kind": "queen", "square": "d8"}, {"id": "e1", "side": "white", "kind": "king", "square": "e1"}, {"id": "e2", "side": "white", "kind": "pawn", "square": "e2"}, {"id": "e7", "side": "black", "kind": "pawn", "square": "e7"}, {"id": "e8", "side": "black", "kind": "king", "square": "e8"}, {"id": "f1", "side": "white", "kind": "bishop", "square": "f1"}, {"id": "f2", "side": "white", "kind": "pawn", "square": "f2"}, {"id": "f7", "side": "black", "kind": "pawn", "square": "f7"}, {"id": "f8", "side": "black", "kind": "bishop", "square": "f8"}, {"id": "g1", "side": "white", "kind": "knight", "square": "g1"}, {"id": "g2", "side": "white", "kind": "pawn", "square": "g2"}, {"id": "g7", "side": "black", "kind": "pawn", "square": "g7"}, {"id": "g8", "side": "black", "kind": "knight", "square": "g8"}, {"id": "h1", "side": "white", "kind": "rook", "square": "h1"}, {"id": "h2", "side": "white", "kind": "pawn", "square": "h2"}, {"id": "h7", "side": "black", "kind": "pawn", "square": "h7"}, {"id": "h8", "side": "black", "kind": "rook", "square": "h8"}]}, "moves": {"moves": [{"n": 1, "from": "f2", "to": "f3", "start": 2, "end": 3}, {"n": 2, "from": "e7", "to": "e5", "start": 5, "end": 6}, {"n": 3, "from": "g2", "to": "g4", "start": 8, "end": 9}, {"n": 4, "from": "d8", "to": "h4", "start": 11, "end": 12.5}]}, "callouts": {"title": {"text": "Fool's mate", "from": 0, "to": 20}, "captions": [{"move": 1, "text": "1. f3", "from": 2, "to": 5}, {"move": 2, "text": "1... e5", "from": 5, "to": 8}, {"move": 3, "text": "2. g4", "from": 8, "to": 11}, {"move": 4, "text": "2... Qh4 mate", "from": 11, "to": 20}], "light": {"from": "h4", "to": "e1", "at": 13, "until": 20}}};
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
