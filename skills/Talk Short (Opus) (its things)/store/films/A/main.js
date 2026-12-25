// loads what is needed, finds the shot of a second, draws it
window.ready=(async()=>{await fontsReady;floorMesh.m=makeFloor();ME.chair=makeChair();ME.line=makeLine();ME.table=makeTable();ME.ring=makeRing();ME.hole=makeHole();ME.pin=makePin();
 ME.pair=makeThreads(2,220,.0135);ME.cord=makeThreads(12,900,.0235,10);
 buildWords();buildMap();buildPaths()})();
let lastP=-1,lastF=-1;
window.seek=async t=>{await window.ready;t=cl(t,0,TALK.seconds-.001);
 const s=SHOTS.find(q=>t<q.b-.004&&t>=q.a-.004)||SHOTS[SHOTS.length-1];
 if(s.foot!==false){const f=TALK.at(t);if(f!=lastF){const [p,c]=await Promise.all([TALK.picture(t),TALK.person(t)]);upl(p,{t:tFoot});hasPers=!!c;upl(c||tinyC,{t:tPers});lastF=f}}
 gather(t,s)};
const tinyC=mk(4,4);
