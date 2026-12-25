THING('chair',{about:'an old classroom chair: bent wooden seat and back, thin steel legs, worn edges',size:[.42,.84,.50],origin:'feet',states:{},colours:['grey','blue','red','white','wood'],
 make(){return [{mesh:makeChair(),col:COL.grey}]},
 objs(M,o,p){return[{m:p[0].mesh,M,col:colour(o.colour),col2:[o.seed||.13,0,0]}]}});
