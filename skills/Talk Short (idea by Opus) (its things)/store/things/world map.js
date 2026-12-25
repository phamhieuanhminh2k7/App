{const Wd=6.4,R=Wd*.492;
THING('world map',{about:'the northern half of the globe lying flat, land as a raised relief of white card, sea of grey card, no borders',size:[6.4,.12,6.4],origin:'feet',states:{},colours:[],
 geo(lo,la){const q=proj(lo,la);return[q[0]*R,.115,q[1]*R]},
 make(){const land=makeCut(landCanvas(2400),Wd,.075,{lie:1,step:2}),g=new Geo();lathe(g,[[1e-4,.040],[R*1.012-.006,.040],[R*1.012,.034],[R*1.012,0]],8,220);return[{mesh:g.done(),col:[.43,.435,.45]},{mesh:land,M:M4.T(0,.040,0),cut:1,tex:land.tex,col:[.80,.80,.80]}]}})}
