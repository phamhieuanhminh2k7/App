THING("book",{about:'a hardback novel with rounded spine and cream page block that can open, 0.16 x 0.24 x 0.04 m, cloth and paper',size:[0.16,0.24,0.04],origin:'feet',states:{ripe:0},colours:['#4a5260'],make(){const B=[0.27,0.32,0.38],PG=[0.93,0.89,0.8],H=[0.86,0.85,0.8];return[
{name:'front_board',mesh:P.box(0.152,0.24,0.0035,{mat:'cloth',round:0.0012,col:B}).mesh,M:M4.T(0.004,0.12,0.01825)},
{name:'back_board',mesh:P.box(0.152,0.24,0.0035,{mat:'cloth',round:0.0012,col:B}).mesh,M:M4.T(0.004,0.12,-0.01825)},
{name:'spine',mesh:P.turned([[0.0001,-0.12],[0.007,-0.1],[0.008,-0.06],[0.008,0],[0.008,0.06],[0.007,0.1],[0.0001,0.12]],{mat:'cloth',col:B,sides:96}).mesh,M:M4.T(-0.076,0.12,0)},
{name:'page_block',mesh:P.box(0.146,0.234,0.033,{mat:'paper',round:0.003,col:PG}).mesh,M:M4.T(0.004,0.12,0)},
{name:'headband_head',mesh:P.tube([[-0.066,0.237,-0.0165],[-0.066,0.237,0.0165]],0.0011,{straight:1,mat:'cloth',col:H}).mesh,M:M4.I()},
{name:'headband_tail',mesh:P.tube([[-0.066,0.003,-0.0165],[-0.066,0.003,0.0165]],0.0011,{straight:1,mat:'cloth',col:H}).mesh,M:M4.I()}]}});
