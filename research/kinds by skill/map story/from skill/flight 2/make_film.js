const gc=require("../../tests/facts/facts.json").flight.great_circle.points;
const rev=[...gc].reverse();
const film={
 style:"night",
 words:"words.json",
 places:{Changi:[103.989,1.359],JFK:[-73.779,40.64],Top:[18.08,87.47],Pac:[190,10]},
 lines:{"short way":gc,"back way":rev.slice(0,15),"straight":[[103.989,1.359],[180,20.5],[286.221,40.64]]},
 camera:[
  {at:0,look:[188,20],wide:26000,flat:true,cut:true},
  {at:5.3,look:[20,62],wide:10500,tilt:0,cut:true},
  {at:8.7,look:"Changi",wide:4500,tilt:30,take:2.0,up:0.12},
  {at:"Follow",follow:"short way",wide:5000,tilt:30,take:1.4},
  {at:"Pole",look:"Top",wide:6000,tilt:45,take:1.6},
  {at:"Canada",look:[-30,68],wide:9000,tilt:40,take:1.8},
  {at:"But",look:[-160,20],wide:10500,tilt:0,take:1.4},
  {at:"Coming",look:[-40,60],wide:9000,tilt:35,take:2.0},
  {at:"pole#2",look:"Top",wide:9000,tilt:25,cut:true},
  {at:"Which",look:"Top",wide:9000,tilt:30,take:1.4},
  {at:"flat#2",look:[188,20],wide:26000,flat:true,cut:true}
 ],
 things:[
  {do:"dot",place:"Changi",text:"Singapore",color:"yellow",pulse:true,at:0,until:8.6,side:"up"},
  {do:"dot",place:"Changi",text:"Singapore",color:"yellow",pulse:true,at:"longest",until:"Follow",side:"left"},
  {do:"dot",place:"JFK",text:"New York",color:"yellow",pulse:true,at:"New",until:5.2,side:"left"},
  {do:"line",name:"straight",points:"straight",color:"red",width:8,dash:true,head:"plane",at:3.0,until:5.2},
  {do:"dot",place:"Top",pulse:true,color:"yellow",at:"shortest",until:"Which"},
  {do:"label",text:"top of the world",place:"Top",kind:"small",at:"top",until:10.0},
  {do:"label",text:"longest flight",place:"Changi",kind:"tag",at:10.5,until:12.3},
  {do:"label",text:"Airbus A350",place:"Changi",kind:"tag",at:"Airbus",until:14.6},
  {do:"line",name:"short way",points:"short way",color:"red",width:10,head:"plane",at:"Follow",until:"always",by:{"26":"Pole","33":"Canada","40":"kilometres"}},
  {do:"label",text:"87 N",place:"Top",kind:"tag",color:"yellow",at:20.1,until:22.0},
  {do:"number",to:15349,after:" km",at:"15,349",lands:"kilometres",until:"But",y:285},
  {do:"title",text:"Not always",at:"But",until:"always",y:285},
  {do:"dot",place:"Pac",pulse:true,color:"yellow",at:"Going",until:"Coming"},
  {do:"label",text:"Pacific",place:"Pac",kind:"sea",at:31.4,until:"Coming"},
  {do:"number",to:17250,after:" km",at:"17,250",lands:"kilometres#2",until:"Coming",y:285},
  {do:"dot",place:"JFK",text:"New York",color:"yellow",pulse:true,at:"New#2",until:"pole#2",side:"right"},
  {do:"line",name:"back way",points:"back way",color:"yellow",width:10,head:"plane",at:"Coming",by:{"14":"pole#2"},until:43.9},
  {do:"title",text:"18 to 19 hours",at:"Both",until:"Which",y:285},
  {do:"title",text:"Which is shorter?",at:"Which",until:42.0,y:285},
  {do:"line",name:"straight2",points:"straight",color:"red",width:8,dash:true,head:"plane",at:"flat#2",take:1.2},
  {do:"dot",place:"Changi",text:"Singapore",color:"yellow",pulse:true,at:"flat#2",side:"right"},
  {do:"dot",place:"JFK",text:"New York",color:"yellow",pulse:true,at:"flat#2",side:"left"}
 ]
};
require("fs").writeFileSync("film.json",JSON.stringify(film,null,1));
