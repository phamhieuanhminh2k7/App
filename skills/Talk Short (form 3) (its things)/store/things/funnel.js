THING("funnel",{about:'a wide shallow funnel with fine engraved rings that runs into a thin spout, 1.6 m across and 1.3 m high, in dark spun metal',size:[1.6,1.3,1.6],origin:'feet',states:{},colours:['steel'],make(){return [
P.turned([[0.065,0],[0.085,0.72],[0.069,0.72],[0.049,0]],{mat:'steel',col:'#2a2d31',at:[0,0,0],name:'funnel/spout'}),
P.tube(Array.from({length:12},(_,i)=>{const a=i*Math.PI/6;return[0.0635*Math.cos(a),0,0.0635*Math.sin(a)]}),0.009,{mat:'steel',col:[0.52,0.53,0.55],at:[0,0.009,0],name:'funnel/spout_bead',straight:true,closed:true}),
P.turned([[0.075,0],[0.105,0],[0.105,0.045],[0.075,0.045]],{mat:'steel',col:[0.18,0.19,0.21],at:[0,0.70,0],name:'funnel/neck_collar'}),
P.turned([[0.1,0],[0.095,0.02],[0.095,0]],{mat:'steel',col:[0.17,0.18,0.2],at:[0,0.745,0],name:'funnel/neck_fillet'}),
P.turned([[0.095,0],[0.77,0.522],[0.77,0.504],[0.095,0]],{mat:'steel',col:[0.165,0.176,0.192],at:[0,0.748,0],name:'funnel/bowl'}),
P.tube(Array.from({length:48},(_,i)=>{const a=i*Math.PI/24;return[0.77*Math.cos(a),0,0.77*Math.sin(a)]}),0.03,{mat:'steel',col:[0.5,0.51,0.53],at:[0,1.27,0],name:'funnel/lip',straight:true,closed:true}),
P.turned([[0.77,0],[0.80,0],[0.80,0.01],[0.77,0.01]],{mat:'steel',col:[0.46,0.47,0.49],at:[0,1.237,0],name:'funnel/lip_step'})
]}});
