{const sx=(L,b)=>b*(Math.sin(2.6)*.75+.35)+.03*Math.sin(L*3.1+b*7);
THING('cherry on a long stem',{about:'the same red cherry on a long thin stem, for letting it down from above',size:[.23,.84,.2],origin:'hang',states:{},colours:[],pictures:{0:'../cherry/long0.png',1:'../cherry/long1.png'},
 objs(M,o){const v=o.seed>.5?1:0,q=TH.I['cherry on a long stem/'+v];return[picObj(M,q,q.w/2+sx(6.5,v?-.42:.42)*120,1.2*120,.11/120,o)]}})}
