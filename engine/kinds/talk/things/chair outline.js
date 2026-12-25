THING('chair outline',{about:'the classroom chair drawn as one line of cold light: a place that is kept',size:[.42,.84,.50],origin:'feet',states:{drawn:'0 nothing .. 1 the whole chair'},colours:[],glows:true,
 make(){if(!backE||!backE.length)makeChair();return [{mesh:makeLine()}]},
 objs(M,o,p){const d=o.state.drawn??1;return d<=0?[]:[{m:p[0].mesh,M,col:o.colour?colour(o.colour):[.42,.68,1],em:2.3*(o.state.bright??1),rev:Math.min(d,.99995),nosh:1}]}});
