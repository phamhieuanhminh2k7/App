(function(){
function num(s){ var m = String(s).replace(/,/g,"").match(/-?\d+(\.\d+)?/); return m ? parseFloat(m[0]) : 0; }
function cap(s){ s = String(s||""); return s.charAt(0).toUpperCase() + s.slice(1); }
function mix(a,b,k){
  var o = "#";
  for (var i=1;i<7;i+=2) o += ("0"+Math.round(parseInt(a.substr(i,2),16)*(1-k)+parseInt(b.substr(i,2),16)*k).toString(16)).slice(-2);
  return o;
}
function lum(c){ return 0.3*parseInt(c.substr(1,2),16)+0.6*parseInt(c.substr(3,2),16)+0.1*parseInt(c.substr(5,2),16); }

KINDS.kv_box = {
  draw: function(ctx,p){
    if (p.w<=0 || p.h<=0) return;
    if (p.fill){ ctx.fillStyle = p.fill; ctx.fillRect(p.x,p.y,p.w,p.h); }
    if (p.stroke){ ctx.strokeStyle = p.stroke; ctx.lineWidth = p.lw||4; ctx.setLineDash(p.dash||[]); ctx.strokeRect(p.x,p.y,p.w,p.h); ctx.setLineDash([]); }
  },
  box: function(p){ return [p.x,p.y,p.x+p.w,p.y+p.h]; },
  project: function(p){ return [p.x+p.w/2,p.y]; }
};
KINDS.kv_person = {
  draw: function(ctx,p){
    var h = p.h, x = p.x, y = p.y;
    ctx.fillStyle = p.fill;
    ctx.beginPath(); ctx.arc(x, y-h*0.86, h*0.13, 0, Math.PI*2); ctx.fill();
    ctx.fillRect(x-h*0.17, y-h*0.70, h*0.34, h*0.36);
    ctx.fillRect(x-h*0.13, y-h*0.36, h*0.11, h*0.36);
    ctx.fillRect(x+h*0.02, y-h*0.36, h*0.11, h*0.36);
  },
  box: function(p){ return [p.x-p.h*0.18,p.y-p.h,p.x+p.h*0.18,p.y]; },
  project: function(p){ return [p.x,p.y-p.h]; }
};

var ROLES = {
  neutral:{bg:"#f3e7d3",ink:"#161314",p:["#8f836f","#292f3f"]},
  believe:{bg:"#2e3b60",ink:"#f6f2e5",p:["#647498","#f3e7d3"]},
  record:{bg:"#09090b",ink:"#f6f2e5",p:["#53586c","#f3e7d3"]},
  later:{bg:"#dbe6ed",ink:"#161314",p:["#82919d","#292f3f"]}
};
var CARRIER = "#f75a1a";
var MIN_SIZE = 48;

function setup(kit){
  var S = kit.KV = {};
  var W = S.W = kit.W, H = S.H = kit.H;
  S.base = 0.646*H;
  S.facts = {}; S.list = [];
  kit.facts.forEach(function(f){
    var c = typeof f === "string" ? f.split("|").map(function(x){ return x.trim(); }) : f.map(String);
    var g = String(c[3]).replace(/^group\s+/i,"").match(/^([^\s(]+)\s*(?:\((.*)\))?/) || [null,c[3],c[3]];
    var o = {id:c[0], set:String(c[1]).replace(/^set\s+/i,""), role:String(c[2]).replace(/^role\s+/i,""), g:g[1], label:cap(g[2]||g[1]),
      people:num(c[4]), v:num(c[5]), year:c[6], src:c[7]};
    o.dec = Math.min(2, (String(o.v).split(".")[1]||"").length);
    S.facts[o.id] = o; S.list.push(o);
  });
  S.groups = []; S.info = {};
  S.list.forEach(function(f){ if (!S.info[f.g]){ S.info[f.g] = {label:f.label, people:f.people}; S.groups.push(f.g); } });
  S.k = Math.max(1,S.groups.length);
  S.colW = W/S.k;
  var first = S.list[0] ? S.list[0].set : "";
  S.whole = S.list.filter(function(f){ return f.set===first; }).reduce(function(a,f){ return a+f.v; },0) || 100;
  S.nUnits = (S.whole>=20 && S.whole<=200) ? Math.round(S.whole) : 100;
  var tallest = S.list.reduce(function(a,f){ return Math.max(a,Math.round(f.v*S.nUnits/S.whole)); },S.nUnits);
  S.uh = 0.50*H/tallest;
  S.ceil = 0.14*H;
  S.carrier = String((kit.head && kit.head.carrier) || "").trim();
  S.stage = {}; S.piles = {}; S.outline = {}; S.vals = {}; S.labels = {}; S.huge = null;
  S.role = "neutral"; S.z = 0;

  S.units = function(v){ return Math.max(v>0?1:0, Math.round(v*S.nUnits/S.whole)); };
  S.col = function(g){ return Math.max(0,S.groups.indexOf(g)); };
  S.cx = function(g){ return (S.col(g)+0.5)*S.colW; };
  S.pal = function(){ return ROLES[S.role] || ROLES.neutral; };
  S.gcol = function(g){
    if (g===S.carrier) return CARRIER;
    var others = S.groups.filter(function(x){ return x!==S.carrier; });
    return S.pal().p[Math.max(0,others.indexOf(g))%2];
  };
  S.vcol = function(g){ return g===S.carrier ? CARRIER : S.pal().ink; };
  S.on = function(fill){ return lum(fill)>110 ? "#161314" : "#f6f2e5"; };
  S.fit = function(text,size,maxw){ var w = kit.measure(String(text),size); return w>maxw ? size*maxw/w : size; };
  S.text = function(id,p,t,how,dur){
    var q = {align:"center", weight:"bold", z:8};
    if (typeof kit.font === "string") q.font = kit.font;
    for (var k in p) q[k] = p[k];
    q.size = Math.max(MIN_SIZE,q.size);
    kit.add(id,"text",q,t,{how:how||"fade",dur:dur===undefined?0.25:dur});
  };
  S.own = function(id){ S.stage[id] = 1; return id; };
  S.drop = function(id,t,dur){ if (kit.has(id)) kit.remove(id,t,dur===undefined?0.2:dur); delete S.stage[id]; };
  S.clear = function(t){
    Object.keys(S.stage).forEach(function(id){ S.drop(id,t); });
    S.piles = {}; S.outline = {}; S.vals = {}; S.labels = {}; S.huge = null;
  };
  S.wipe = function(role,t){
    if (!ROLES[role] || role===S.role) return;
    S.role = role; S.z += 0.01;
    var id = "ground"+Math.round(S.z*100);
    kit.add(id,"kv_box",{x:0,y:0,w:W,h:0,fill:ROLES[role].bg,z:S.z},t,{how:"none"});
    kit.to(id,{h:S.base},t,0.45,"inout");
    if (kit.has(S.ground)) kit.remove(S.ground,t+0.5,0.05);
    S.ground = id;
    if (kit.has("heading")) kit.to("heading",{color:S.pal().ink},t+0.15,0.2);
    if (kit.has("small")) kit.to("small",{color:S.pal().ink},t+0.15,0.2);
    Object.keys(S.piles).forEach(function(g){ S.piles[g].forEach(function(u){ kit.to(u,{fill:S.gcol(g)},t+0.2,0.2); }); });
    Object.keys(S.outline).forEach(function(g){ var o=S.outline[g]; kit.to(o.text,{color:S.pal().ink},t+0.2,0.2); });
  };

  /* people */
  S.persons = []; var x = 0;
  var rows = 5, cols = 0, gap = 0.6;
  S.groups.forEach(function(g){ cols += Math.ceil(S.info[g].people/rows); });
  var cell = (W*0.9)/Math.max(1,cols+gap*(S.k-1));
  var rowH = 0.156*H/rows;
  S.groups.forEach(function(g){
    var n = Math.round(S.info[g].people);
    for (var i=0;i<n;i++){
      var p = {id:"person_"+g+"_"+i, g:g, i:i,
        home:{x:W*0.05+(x+Math.floor(i/rows)+0.5)*cell, y:0.803*H+(i%rows+1)*rowH, h:Math.min(rowH*0.92,cell*2.2)}, away:false};
      S.persons.push(p);
    }
    x += Math.ceil(n/rows)+gap;
  });
  S.of = function(g){ return S.persons.filter(function(p){ return p.g===g; }); };
  S.awake = {};
  S.rowFill = function(g){ return S.awake[g] ? (g===S.carrier?CARRIER:"#f3e7d3") : "#50586b"; };
  S.wake = function(g,t){
    S.awake[g] = true;
    S.of(g).forEach(function(p){ if (!p.away) kit.to(p.id,{fill:S.rowFill(g)},t,0.3); });
  };
  S.walk = function(p,x,y,h,fill,t,dur){
    p.away = true;
    kit.to(p.id,{x:x,y:y,h:h,fill:fill,a:1},t,dur||0.9,"inout");
  };
  S.home = function(p,t){
    if (!p.away) return;
    p.away = false;
    kit.to(p.id,{x:p.home.x,y:p.home.y,h:p.home.h,fill:S.rowFill(p.g),a:1},t,0.9,"inout");
  };
  S.allHome = function(t){ S.persons.forEach(function(p){ S.home(p,t); }); };

  /* heading, labels, source */
  S.heading = function(call,t){
    var row = call.row || {};
    if (row.heading){
      var size = Math.max(60,S.fit(row.heading,96,W*0.88));
      var p = {x:W/2,y:0.045*H,text:row.heading,size:size,color:S.pal().ink,maxw:W*0.88};
      if (!kit.has("heading")) S.text("heading",p,t);
      else kit.to("heading",p,t,0.02);
    }
    if (row.small){
      var q = {x:W/2,y:0.095*H,text:row.small,size:Math.max(MIN_SIZE,S.fit(row.small,52,W*0.88)),color:S.pal().ink};
      if (!kit.has("small")) S.text("small",q,t+0.1); else kit.to("small",q,t,0.02);
    } else if (kit.has("small")) kit.remove("small",t,0.2);
  };
  S.label = function(g,t,x,w){
    var id = "label_"+g, text = S.info[g].label;
    var p = {x:x===undefined?S.cx(g):x, y:0.67*H, text:text, size:Math.max(MIN_SIZE,S.fit(text,52,(w||S.colW)-24)), color:"#f6f2e5", maxw:(w||S.colW)-16};
    Object.keys(S.labels).forEach(function(o){ if (o!==g && kit.has("label_"+o)) kit.to("label_"+o,{color:"#7d8294"},t,0.2); });
    if (S.labels[g] && kit.has(id)) kit.to(id,{x:p.x,color:p.color},t,0.3);
    else { S.text(S.own(id),p,t+0.2); S.labels[g] = 1; }
  };
  S.source = function(f,t){
    if (!f || !f.src) return;
    var s = f.src + (f.year && f.year!=="-" ? ", "+f.year : "");
    var p = {x:W/2,y:0.787*H,text:s,size:MIN_SIZE,color:"#acb2c2",maxw:W*0.9,z:20};
    if (!kit.has("source")) S.text("source",p,t); else kit.to("source",p,t,0.02);
  };

  /* piles */
  S.unit = function(g,j,uh){
    var i = S.col(g), h = uh||S.uh;
    var a = (j*7+i*3)%5, b = (j*11+i)%4;
    return {x:i*S.colW+4+a*2, y:S.base-(j+1)*h, w:S.colW-8-a*2-b*2, h:Math.max(1.5,h-Math.min(2.5,h*0.25))};
  };
  S.top = function(g){ return S.base-((S.piles[g]||[]).length)*S.uh; };

  /* values */
  S.shrink = function(t){
    var h = S.huge;
    if (!h || h.t>t-0.2) return;
    if (kit.has(h.id)) kit.to(h.id,h.rest,t,0.6,"inout");
    S.huge = null;
  };
  S.rest = function(g){
    var n = (S.piles[g]||[]).length, ph = n*S.uh, top = S.base-ph, inside = ph>=200;
    var r = {x:S.cx(g), y:inside?top+90:top-80, size:145, color:inside?S.on(S.gcol(g)):S.vcol(g)};
    var o = S.outline[g];
    if (o){
      var ly = ph>o.h+70 ? o.top-35 : Math.min(o.top-40, r.y-130);
      if (inside && Math.abs(r.y-ly)<120) r.y = S.base-90;
      kit.to(o.text,{y:ly, color: ph>o.h+70 ? S.on(S.gcol(g)) : S.pal().ink},S.now,0.5);
    }
    return r;
  };
  S.clearTop = function(x,w){
    var y = S.base;
    S.groups.forEach(function(g){
      var i = S.col(g);
      if (x+w/2<i*S.colW || x-w/2>(i+1)*S.colW) return;
      var t = S.top(g);
      if (S.vals[g] && S.base-t<200) t -= 150;
      if (S.outline[g]) t = Math.min(t,S.outline[g].top-90);
      y = Math.min(y,t);
    });
    return y;
  };
  S.spot = function(g,text,size){
    size = S.fit(text,size,W*0.62);
    var w = kit.measure(text,size), x = Math.min(W*0.94-w/2, Math.max(W*0.06+w/2, S.cx(g)));
    var bottom = S.clearTop(x,w)-25, room = bottom-S.ceil;
    if (size*0.76>room) size = Math.max(150,room/0.76);
    return {x:x, y:Math.max(S.ceil+size*0.4, bottom-size*0.36), size:size};
  };
  S.land = function(f,n,t,tw){
    var g = f.g, id = "val_"+g+"_"+n;
    if (S.vals[g] && S.vals[g]!==id) S.drop(S.vals[g],t);
    delete S.vals[g];
    var at = S.spot(g,String(f.v),575);
    S.text(S.own(id),{x:at.x,y:at.y,size:at.size,color:S.vcol(g),num:0,dec:f.dec},t,"fade",0.15);
    kit.to(id,{num:f.v},t,Math.max(0.4,tw+0.3-t),"out");
    S.vals[g] = id; S.now = t+1.4;
    S.huge = {id:id, t:t, rest:S.rest(g)};
    S.source(f,t);
  };
}

function idsOf(call,kit){
  var S = kit.KV, s = call.settings||{};
  var raw = s.ids || (s.value ? [s.value] : String(call.target||"").split(/[\s,]+/));
  var ids = [].concat(raw).filter(function(i){ return S.facts[i]; });
  if (!ids.length) ids = S.list.filter(function(f){ return String(call.target||"").split(/[\s,]+/).indexOf(f.set)>=0; }).map(function(f){ return f.id; });
  return ids;
}
function wordT(kit,w,fallback){ return (typeof w==="number" && kit.words[w]) ? kit.t(w) : fallback; }
function askTime(kit,g){
  var S = kit.KV, r = null;
  kit.calls.forEach(function(c){
    if (c.name!=="Gap asker") return;
    var s = c.settings||{}, key = String(s.group||c.target||"");
    var gg = S.facts[key] ? S.facts[key].g : key;
    if (gg===g) r = {t:wordT(kit,s.ask_word,c.t0), set:S.facts[key]&&S.facts[key].set};
  });
  return r;
}

PIECES.always.push(function(kit){
  setup(kit);
  var S = kit.KV, W = S.W, H = S.H;
  var c0 = kit.calls[0], ids = c0 ? idsOf(c0,kit) : [];
  S.role = ids.length ? S.facts[ids[0]].role : "neutral";
  if (!ROLES[S.role]) S.role = "neutral";
  S.ground = "ground0";
  kit.add(S.ground,"kv_box",{x:0,y:0,w:W,h:S.base,fill:S.pal().bg,z:0},0,{how:"none"});
  kit.add("band","kv_box",{x:0,y:S.base,w:W,h:H-S.base,fill:"#191a23",z:5},0,{how:"none"});
  S.persons.forEach(function(p){
    kit.add(p.id,"kv_person",{x:p.home.x,y:p.home.y,h:p.home.h,fill:"#50586b",z:10},0,{how:"none"});
  });
  var size = 64, sp = size*0.24, lines = [], line = [], w = 0;
  kit.words.forEach(function(o){
    var ww = kit.measure(o.w,size);
    if (line.length && w+sp+ww>W*0.88){ lines.push(line); line = []; w = 0; }
    w += (line.length?sp:0)+ww;
    line.push({o:o,w:ww});
    if (/[.?!]$/.test(o.w)){ lines.push(line); line = []; w = 0; }
  });
  if (line.length) lines.push(line);
  lines.forEach(function(l,n){
    var start = Math.max(0,kit.t(l[0].o.i)-0.04);
    var next = lines[n+1] ? Math.max(0,kit.t(lines[n+1][0].o.i)-0.04) : null;
    var total = l.reduce(function(a,q){ return a+q.w; },0)+sp*(l.length-1);
    var k = Math.min(1,W*0.88/total), x = W/2-total*k/2;
    l.forEach(function(q){
      var id = "cap"+q.o.i;
      S.text(id,{x:x,y:0.752*H,text:q.o.w,size:size*k,color:"#a5abb9",align:"left",z:20},start,"none",0);
      kit.to(id,{color:"#f6f2e5"},kit.t(q.o.i),0.05);
      if (next!==null) kit.remove(id,Math.max(start+0.05,next-0.06),0.04);
      x += (q.w+sp)*k;
    });
  });
});

PIECES["Big opener"] = function(call,kit){
  var S = kit.KV, W = S.W, H = S.H, s = call.settings||{};
  var f = S.facts[s.value] || S.facts[idsOf(call,kit)[0]];
  if (!f) return kit.fault("Big opener has no value from the facts.");
  var t = call.t0<0.6 ? 0 : call.t0;
  S.clear(t); S.allHome(t); S.wipe(f.role,t); S.heading(call,t);
  var size = S.fit(String(f.v),740,W*0.84), id = "val_open";
  S.text(S.own(id),{x:W/2,y:S.ceil+size*0.38,size:size,color:S.vcol(f.g),num:Math.round(f.v*0.4),dec:f.dec},t,"none",0);
  kit.to(id,{num:f.v},t,0.6,"out");
  S.open = {id:id, f:f};
  S.source(f,t);
  S.wake(f.g,t+0.2);
  if (String(s.under||"people")!=="nothing"){
    var ps = S.of(f.g), cols = Math.min(ps.length,Math.max(1,Math.ceil(Math.sqrt(ps.length*3.5))));
    var rows = Math.ceil(ps.length/cols), cw = W*0.84/cols, rh = Math.min(0.18*H/rows,150);
    ps.forEach(function(p,i){
      S.walk(p,W*0.08+(i%cols+0.5)*cw,0.45*H+(Math.floor(i/cols)+1)*rh,Math.min(rh*0.95,cw*2.2),S.vcol(f.g),t+0.3+i*0.9/ps.length,0.9);
    });
  }
};

PIECES["Answer holder"] = function(call,kit){
  var S = kit.KV, W = S.W, H = S.H, s = call.settings||{};
  var f = S.open ? S.open.f : S.facts[s.value];
  var hid = S.facts[s.hidden] || S.facts[s.value];
  if (!f) return kit.fault("Answer holder has no value on stage to move aside.");
  var t = Math.min(call.t0,wordT(kit,s.move_word,call.t0));
  S.heading(call,t);
  var id = S.open ? S.open.id : "val_open";
  var size = S.fit(String(f.v),520,W*0.38), cy = 0.27*H;
  if (kit.has(id)) kit.to(id,{x:W*0.27,y:cy,size:size},t,0.45);
  else S.text(S.own(id),{x:W*0.27,y:cy,size:size,color:S.vcol(f.g),num:f.v,dec:f.dec},t);
  var bh = Math.max(size*0.85,0.2*H);
  kit.add(S.own("empty_box"),"kv_box",{x:W*0.53,y:cy-bh/2,w:W*0.41,h:bh,stroke:"#a4a9b7",lw:8,dash:[24,16],z:3},t,{how:"fade",dur:0.2});
  var a = cap(f.set), b = hid ? cap(hid.set) : "";
  S.text(S.own("lab_known"),{x:W*0.27,y:cy+bh/2+45,text:a,size:S.fit(a,52,W*0.4),color:S.pal().ink},t+0.3);
  if (b) S.text(S.own("lab_hidden"),{x:W*0.735,y:cy+bh/2+45,text:b,size:S.fit(b,52,W*0.4),color:S.pal().ink},t+0.3);
  var tq = /after/i.test(String(s.mark)) ? Math.min(kit.length-0.5,Math.max(t+0.3,call.t1-0.2)) : t+0.15;
  S.text(S.own("ask_hold"),{x:W*0.735,y:cy,text:"?",size:bh*0.85,color:S.pal().ink},tq,"pop",0.2);
};

PIECES["Crowd opener"] = function(call,kit){
  var S = kit.KV, W = S.W, H = S.H, s = call.settings||{};
  var t = wordT(kit,s.start_word,call.t0), ids = idsOf(call,kit);
  S.clear(t); S.open = null;
  if (ids.length) S.wipe(S.facts[ids[0]].role,t);
  S.heading(call,t);
  var ps = S.persons, N = ps.length;
  var rows = Math.max(1,Math.round(Math.sqrt(N/1.6)));
  var per = Math.ceil(N/rows), still = /stand/i.test(String(s.way));
  S.groups.forEach(function(g){ S.awake[g] = true; });
  ps.forEach(function(p,i){
    var r = Math.floor(i/per), k = rows>1 ? r/(rows-1) : 1, n = Math.min(per,N-r*per);
    var cw = W*(0.66+0.24*k)/per, h = Math.min(H*(0.045+0.055*k),cw*2.8);
    var x = W/2+(i%per-(n-1)/2)*cw, y = 0.17*H+(0.46*H-10)*Math.pow((r+1)/rows,1.1);
    var fill = p.g===S.carrier ? mix(CARRIER,S.pal().bg,0.3*(1-k)) : mix(S.pal().ink,S.pal().bg,0.55*(1-k));
    S.walk(p,x,y,h,fill,t+(i%per)*0.03+r*0.08,still?0.6:1.1);
  });
};

PIECES["Pile maker"] = function(call,kit){
  var S = kit.KV, W = S.W, H = S.H, s = call.settings||{};
  var ids = idsOf(call,kit), f = ids.length ? S.facts[ids[0]] : S.list[0];
  if (!f) return kit.fault("Pile maker has no facts to make a pile from.");
  var t = wordT(kit,s.start_word,call.t0);
  S.clear(t); S.open = null; S.wipe(f.role,t); S.heading(call,t);
  if (/away/i.test(String(s.people))) S.persons.forEach(function(p){ p.away = true; kit.to(p.id,{a:0},t,0.4); });
  else S.allHome(t);
  var g = S.groups[S.k-1], n = S.nUnits;
  var full = Math.max(t+1.5,wordT(kit,s.full_word,t+1.5)+0.4);
  S.piles[g] = [];
  var fill = S.pal().p[0];
  for (var j=0;j<n;j++){
    var id = S.own("unit_"+call.n+"_"+j), p = S.unit(g,j);
    var at = t+0.1+j*(full-t-0.7)/n;
    kit.add(id,"kv_box",{x:p.x,y:Math.max(Math.min(p.y,S.ceil),p.y-300),w:p.w,h:p.h,fill:fill,z:2},at,{how:"fade",dur:0.15});
    kit.to(id,{y:p.y},at,0.6,"in");
    S.piles[g].push(id);
  }
  S.fullPile = g;
  var text = String(Math.round(S.whole)), left = S.k>1 ? W-S.colW : W;
  S.text(S.own("counter"),{x:left/2,y:0.32*H,size:S.fit(text,575,left*0.82),color:S.pal().ink,num:0},t+0.1);
  kit.to("counter",{num:S.whole},t+0.1,full-t-0.1,"linear");
  S.source(f,t);
};

PIECES["Share dealer"] = function(call,kit){
  var S = kit.KV, s = call.settings||{}, ids = idsOf(call,kit);
  if (!ids.length) return kit.fault("Share dealer has no values from the facts.");
  var t0 = call.t0;
  S.wipe(S.facts[ids[0]].role,t0); S.heading(call,t0);
  S.drop("counter",t0);
  if (!Object.keys(S.piles).length) return kit.fault("Share dealer has no pile to deal from.");
  S.shrink(t0);
  Object.keys(S.vals).forEach(function(g){ S.drop(S.vals[g],t0); });
  S.vals = {}; S.huge = null;
  var target = {};
  S.groups.forEach(function(g){ target[g] = (S.piles[g]||[]).length; });
  ids.forEach(function(i){ target[S.facts[i].g] = S.units(S.facts[i].v); });
  var busy = t0+0.2, D = 1.0;
  ids.forEach(function(i,k){
    var f = S.facts[i], g = f.g;
    var tw = wordT(kit,s.value_word&&s.value_word[i], t0+(k+1)*(call.t1-t0)/(ids.length+0.3));
    var tk = wordT(kit,s.wake&&s.wake[i], tw-1);
    S.wake(g,tk);
    S.piles[g] = S.piles[g]||[];
    var start = Math.max(busy,tw-1.6), moves = [];
    function move(a,b){
      var id = S.piles[a].pop();
      S.piles[b] = S.piles[b]||[];
      moves.push({id:id,b:b,j:S.piles[b].length});
      S.piles[b].push(id);
    }
    S.groups.forEach(function(o){
      if (o===g) return;
      while ((S.piles[g].length<target[g]) && S.piles[o] && S.piles[o].length>target[o]) move(o,g);
      while (S.piles[g].length>target[g] && (S.piles[o]||[]).length<target[o]) move(g,o);
    });
    S.shrink(start);
    var spread = Math.max(0.2,Math.min(0.6,tw-start-D));
    moves.forEach(function(m,n){
      var p = S.unit(m.b,m.j), at = start+n*spread/moves.length;
      var y0 = kit.get(m.id,at).y;
      var peak = Math.min(y0,p.y,Math.max(S.ceil,Math.min(y0,p.y)-90));
      var up = y0-peak, down = p.y-peak;
      var du = Math.max(0.2,Math.min(0.8,D*up/Math.max(1,up+down)));
      kit.to(m.id,{x:p.x,w:p.w},at,D,"inout");
      kit.to(m.id,{y:peak},at,du,"linear");
      kit.to(m.id,{y:p.y,fill:S.gcol(m.b)},at+du,D-du,"linear");
    });
    S.piles[g].forEach(function(u){ kit.to(u,{fill:S.gcol(g)},start+spread+D,0.2); });
    S.label(g,tk);
    var count = Math.max(start+spread+0.7,tw-0.5);
    S.land(f,call.n,count,tw);
    busy = Math.max(count+0.6,start+spread+D+0.05);
  });
};

PIECES["Level marker"] = function(call,kit){
  var S = kit.KV, W = S.W, H = S.H, s = call.settings||{};
  var t = call.t0, sink = Math.max(t+0.3,wordT(kit,s.sink_word,t+0.5));
  var old = [].concat(s.old_ids||[]).map(function(i){ return S.facts[i]; }).filter(Boolean);
  if (!old.length){
    var set = idsOf(call,kit)[0];
    if (set) old = S.list.filter(function(f){ return f.set===S.facts[set].set; });
  }
  if (!old.length) return kit.fault("Level marker has no old values to keep as outlines.");
  var next = null;
  kit.calls.forEach(function(c){ if (!next && c.n>call.n && c.name==="Pile raiser") next = idsOf(c,kit)[0]; });
  S.shrink(t); S.huge = null;
  Object.keys(S.piles).forEach(function(g){
    var drop = S.piles[g].length*S.uh+20, dur = Math.max(0.8,drop/700);
    S.piles[g].forEach(function(u){
      var y = kit.get(u,sink).y;
      kit.to(u,{y:y+drop},sink,dur,"inout");
      kit.remove(u,sink+dur+0.05,0.1);
      delete S.stage[u];
    });
  });
  S.piles = {};
  Object.keys(S.vals).forEach(function(g){ S.drop(S.vals[g],sink); });
  S.vals = {}; S.drop("counter",t);
  if (next) S.wipe(S.facts[next].role,t);
  S.heading(call,t);
  old.forEach(function(f){
    var g = f.g, h = S.units(f.v)*S.uh, top = S.base-h, i = S.col(g);
    var box = S.own("outline_"+g), text = S.own("outline_text_"+g);
    kit.add(box,"kv_box",{x:i*S.colW+8,y:top,w:S.colW-16,h:h,stroke:"#a4a9b7",lw:5,dash:[18,14],z:3},sink,{how:"fade",dur:0.4});
    S.text(text,{x:S.cx(g),y:top-40,num:f.v,dec:f.dec,size:54,color:S.pal().ink,z:9},sink+0.25);
    S.outline[g] = {box:box,text:text,h:h,top:top};
    S.label(g,sink);
  });
  S.source(old[0],sink);
  if (/big/i.test(String(s.turn)) && call.row && call.row.heading && kit.has("heading")){
    var head = call.row.heading, big = Math.max(100,S.fit(head,230,W*0.86));
    var tops = Math.min.apply(null,Object.keys(S.outline).map(function(g){ return S.outline[g].top; }).concat([S.base]));
    if (tops<0.34*H) big = 100;
    var rest = Math.max(60,S.fit(head,96,W*0.88));
    var by = call.row.small ? 0.175*H : 0.15*H;
    kit.to("heading",{y:by,size:big},t+0.1,0.5,"out");
    kit.to("heading",{y:0.045*H,size:rest},Math.max(sink+0.6,t+1.4),0.5,"inout");
  }
};

PIECES["Pile raiser"] = function(call,kit){
  var S = kit.KV, s = call.settings||{}, ids = idsOf(call,kit);
  if (!ids.length) return kit.fault("Pile raiser has no values from the facts.");
  var t0 = call.t0;
  S.wipe(S.facts[ids[0]].role,t0); S.heading(call,t0);
  ids.forEach(function(i,k){
    var f = S.facts[i], g = f.g;
    var tw = wordT(kit,s.value_word&&s.value_word[i], t0+(k+1)*(call.t1-t0)/(ids.length+0.3));
    var ask = askTime(kit,g);
    var asked = ask && ask.t<tw && (!ask.set || ask.set===f.set);
    var start = asked ? Math.max(ask.t+0.5,tw-0.25) : Math.max(t0+0.1,tw-0.65);
    S.shrink(asked ? ask.t-0.35 : start-0.15);
    S.wake(g,start);
    if (S.vals[g]){ S.drop(S.vals[g],start); delete S.vals[g]; }
    (S.piles[g]||[]).forEach(function(u){ S.drop(u,start); });
    var n = S.units(f.v), drop = n*S.uh+20, dur = Math.max(0.8,drop/700);
    S.piles[g] = [];
    for (var j=0;j<n;j++){
      var id = S.own("unit_"+call.n+"_"+g+"_"+j), p = S.unit(g,j);
      kit.add(id,"kv_box",{x:p.x,y:p.y+drop,w:p.w,h:p.h,fill:S.gcol(g),z:2},start,{how:"none"});
      kit.to(id,{y:p.y},start,dur,"inout");
      S.piles[g].push(id);
    }
    S.label(g,start);
    S.land(f,call.n,start,tw);
  });
};

PIECES["Gap asker"] = function(call,kit){
  var S = kit.KV, s = call.settings||{}, key = String(s.group||call.target||"");
  var g = S.facts[key] ? S.facts[key].g : (S.info[key] ? key : S.groups[S.k-1]);
  var t = wordT(kit,s.ask_word,call.t0), end = null;
  kit.calls.forEach(function(c){
    if (c.name!=="Pile raiser") return;
    idsOf(c,kit).forEach(function(i){
      var w = c.settings&&c.settings.value_word&&c.settings.value_word[i];
      var tw = wordT(kit,w,c.t1);
      if (S.facts[i].g===g && tw>t && end===null) end = Math.max(t+0.45,tw-0.3);
    });
  });
  if (end===null) kit.calls.forEach(function(c){ if (end===null && c.t0>t+0.5) end = c.t0; });
  S.shrink(t-0.35);
  var x = S.cx(g), o = S.outline[g];
  var top = o ? o.top-90 : S.top(g)-160;
  var size = Math.max(180,Math.min(420,(top-S.ceil)/0.78));
  S.text(S.own("ask_gap"),{x:x,y:Math.max(S.ceil+size*0.4,top-size*0.38),text:"?",size:size,color:S.vcol(g)},t,"pop",0.25);
  if (end!==null) kit.remove("ask_gap",end,0.12);
  delete S.stage.ask_gap;
  S.label(g,t);
};

PIECES["People regrouper"] = function(call,kit){
  var S = kit.KV, W = S.W, H = S.H, s = call.settings||{}, ids = idsOf(call,kit);
  var t = wordT(kit,s.start_word,call.t0);
  var gs = ids.length ? ids.map(function(i){ return S.facts[i].g; }) : S.groups.slice();
  gs = gs.filter(function(g,i){ return gs.indexOf(g)===i; }).sort(function(a,b){ return S.col(a)-S.col(b); });
  S.clear(t); S.open = null;
  if (ids.length) S.wipe(S.facts[ids[0]].role,t);
  S.heading(call,t);
  S.persons.forEach(function(p){ if (gs.indexOf(p.g)<0) S.home(p,t); });
  var bw = W/gs.length;
  gs.forEach(function(g,k){
    var ps = S.of(g), cols = Math.max(1,Math.ceil(Math.sqrt(ps.length*1.8))), rows = Math.ceil(ps.length/cols);
    var cw = bw*0.82/cols, rh = Math.min(0.42*H/Math.max(1,rows),cw*2.3), x = (k+0.5)*bw;
    S.awake[g] = true;
    ps.forEach(function(p,i){
      S.walk(p,x+(i%cols-(cols-1)/2)*cw,0.555*H-(rows-1-Math.floor(i/cols))*rh,rh*0.94,S.vcol(g),t+(i%cols)*0.02,0.8);
    });
    var text = String(S.info[g].people);
    S.text(S.own("size_"+g),{x:x,y:0.605*H,text:text,size:S.fit(text,130,bw*0.8),color:S.vcol(g)},t+0.4,"pop");
    S.label(g,t+0.1*k,x,bw);
  });
};

PIECES["Pile lifter"] = function(call,kit){
  var S = kit.KV, W = S.W, H = S.H, s = call.settings||{};
  var list = [s.first,s.second].filter(function(i){ return S.facts[i]; });
  if (list.length<2) list = String(call.target||"").split(/[\s,]+/).filter(function(i){ return S.facts[i]; });
  if (list.length<2) list = idsOf(call,kit);
  var fs = list.slice(0,2).map(function(i){ return S.facts[i]; });
  if (fs.length<2) return kit.fault("Pile lifter needs two values from the facts.");
  if (!S.facts[s.first]){
    fs.sort(function(a,b){ return a.v-b.v; });
    if (/larger/i.test(String(s.first))) fs.reverse();
  } else if (fs[1].id===s.first) fs.reverse();
  var t = call.t0;
  kit.calls.forEach(function(c){
    if (c.name!=="People regrouper" || c.n>=call.n || c.t1<call.t0-0.5) return;
    var rt = wordT(kit,c.settings&&c.settings.start_word,c.t0);
    t = Math.min(t,rt+0.85);
  });
  var gs = fs.map(function(f){ return f.g; });
  var kept = gs.filter(function(g){ return S.labels[g]; });
  kept.forEach(function(g){ delete S.stage["label_"+g]; });
  S.clear(t); S.open = null;
  kept.forEach(function(g){ S.labels[g] = 1; S.stage["label_"+g] = 1; });
  S.wipe(fs[0].role,t); S.heading(call,t);
  S.persons.forEach(function(p){ if (gs.indexOf(p.g)<0) S.home(p,t); });
  var most = Math.max(fs[0].v,fs[1].v,1);
  var per = Math.min(0.50*H/S.whole,0.31*H/most);
  fs.forEach(function(f,k){
    var bw = W/2, x = (k+0.5)*bw, ps = S.of(f.g);
    var cols = Math.max(1,Math.ceil(Math.sqrt(ps.length*2))), rows = Math.ceil(ps.length/cols);
    var cw = bw*0.86/cols, rh = Math.min(0.2*H/Math.max(1,rows),cw*2.3);
    var ph = f.v*per, n = Math.max(1,S.units(f.v)), uh = ph/n;
    S.awake[f.g] = true;
    ps.forEach(function(p,i){
      var px = x+(i%cols-(cols-1)/2)*cw, py = S.base-(rows-1-Math.floor(i/cols))*rh;
      S.walk(p,px,py-ph,rh*0.94,S.vcol(f.g),t,0.8);
    });
    for (var j=0;j<n;j++){
      var id = S.own("lift_"+call.n+"_"+k+"_"+j), y = S.base-(j+1)*uh;
      kit.add(id,"kv_box",{x:k*bw+5+(j*7%5),y:y+ph+4,w:bw-12-(j*11%7),h:Math.max(1.5,uh-Math.min(2.5,uh*0.25)),fill:S.gcol(f.g),z:2},t,{how:"none"});
      kit.to(id,{y:y},t,0.8,"inout");
    }
    var inside = ph>=330, text = String(f.v), size = S.fit(text,320,bw*0.75);
    var vy = inside ? S.base-ph/2 : Math.max(S.ceil+size*0.4,S.base-ph-rows*rh-size*0.36-30);
    var vid = S.own("val_"+f.g+"_"+call.n), tv = t+(inside?0.6:0.25);
    S.text(vid,{x:x,y:vy,size:size,color:inside?S.on(S.gcol(f.g)):S.vcol(f.g),num:0,dec:f.dec},tv);
    kit.to(vid,{num:f.v},tv,0.5,"out");
    S.label(f.g,t+0.1*k,x,bw);
  });
  S.source(fs[0],t+0.3);
};
})();