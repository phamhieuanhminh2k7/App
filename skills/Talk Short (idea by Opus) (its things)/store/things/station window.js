THING('station window',{about:'a heavy round window of a space station: worn grey-brown metal ring with bolts; the footage of the speaker can be seen through its opening',size:[2.84,2.84,.6],origin:'middle',states:{},colours:[],opening:.985,
 make(){return [{mesh:makeRing(),col:[.3,.3,.3]},{mesh:makeHole(),name:'hole'}]},
 objs(M,o,p){return[{m:p[0].mesh,M,col:[.3,.3,.3]}]},hole(M){return{mesh:TH.P['station window'][1].mesh,M:M4.mul(M,M4.T(0,0,-.30))}}});
