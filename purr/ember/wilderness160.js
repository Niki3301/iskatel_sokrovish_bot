// 1.6 art direction trial: all coordinates are cosmetic, never navigation data.
const terrain160Regions=new Set(['cradle','forest','valley']);
const stone160=new Image();
let stone160Ready=false;
stone160.onload=()=>{stone160Ready=true;terrainRegion='';disposeGround();dirty=true};
stone160.src='ember/slate160.webp';
let terrainMaterial160=null;
function material160(){
 if(terrainMaterial160)return terrainMaterial160;
 const canvas=document.createElement('canvas');canvas.width=768;canvas.height=640;
 const p=canvas.getContext('2d');p.drawImage(stone160,0,0,768,640);
 p.globalCompositeOperation='destination-in';
 p.translate(384,320);p.scale(1,.83);
 const fade=p.createRadialGradient(0,0,0,0,0,382);
 fade.addColorStop(0,'#000');fade.addColorStop(.58,'#000');fade.addColorStop(.84,'#0007');fade.addColorStop(1,'#0000');
 p.fillStyle=fade;p.fillRect(-384,-386,768,772);
 return terrainMaterial160=canvas;
}
const view160Active=()=>!classicArt&&terrain160Regions.has(s.region)&&!practice;
const seed160=(initial)=>{let n=initial;return ()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/4294967296)};
function openingGround160(ctx){
 if(!view160Active())return false;
 const [cx,cy]=iso(0,0);
 const regions={
  cradle:['#65714a','#414d37','#b3a17a','#827456'],
  forest:['#3f5143','#283c36','#91836e','#555343'],
  valley:['#64715b','#3e4c49','#b5a385','#746a61']
 };
 const [grass,dark,sand,dirt]=regions[s.region];
 const rnd=seed160(3078+zones.indexOf(s.region));
 ctx.save();
 // Fade into the existing map. The foreground/stream/props still occupy their original tiles.
 ctx.translate(cx,cy);ctx.scale(1,.66);
 const mask=ctx.createRadialGradient(0,0,110,0,0,416);
 mask.addColorStop(0,grass+'cf');mask.addColorStop(.52,dark+'c8');mask.addColorStop(1,dark+'00');
 ctx.fillStyle=mask;ctx.fillRect(-418,-419,836,838);
 if(stone160Ready){
   ctx.save();ctx.globalAlpha=s.region==='cradle'?.91:.77;
   ctx.imageSmoothingEnabled=true;
   ctx.drawImage(material160(),-390,-325,780,650);
   ctx.restore();
 }
 const road=new Path2D('M -206 -182 C -146 -137 -37 -82 -2 -32 C 19 -3 39 22 74 14 C 124 2 157 -67 224 -99');
 const side=new Path2D('M -4 -35 C -21 -2 -27 52 -72 103 C -102 136 -120 142 -158 164');
 const width=(x,y)=>x/416*x/416+y/416*y/416;
 ctx.lineCap='round';ctx.lineJoin='round';
 for(const [w,col] of [[58,dark+'55'],[42,dirt+'8b'],[27,sand+'98'],[15,sand+'56']]){
   ctx.lineWidth=w;ctx.strokeStyle=col;
   if(s.region==='cradle')ctx.globalAlpha=.48;
   ctx.stroke(road);
   ctx.lineWidth=w*.63;ctx.stroke(side);
 }
 ctx.globalAlpha=1;
 // Add natural edge breakup without affecting collisions or hit areas.
 for(let i=0;i<380;i++){
   const t=rnd(),x=-197+416*t,v=rnd(),offset=(rnd()-.5)*53;
   const y=(t<.62?-174+193*Math.sin(t/.62*1.57):19-113*((t-.62)/.38)**1.12)+offset;
   ctx.fillStyle=i%4?'#b8ab8060':'#30392c59';ctx.beginPath();
   ctx.ellipse(x,y,.9+v*2.9,.4+v*.93,v*3,0,Math.PI*2);ctx.fill();
 }
 // Stable material microdetail, drawn to the terrain cache, not the frame loop.
 for(let i=0;i<5800;i++){
   const x=(rnd()-.5)*650,y=(rnd()-.5)*564,r=width(x,y),u=rnd(),v=rnd();
   if(r>.76||u<r*.9)continue;
   ctx.fillStyle=(i%7===0?'#d8c3a0':i%4===0?'#141c1a':i%3===0?'#a1a486':'#464d3d')+(i%7===0?'65':'55');
   ctx.fillRect(x,y,.4+v*(i%9===0?2.8:1.75),.4+u*1.1);
 }
 // A diagonal pool of skylight leads the eye down the road without UI markers.
 for(const [x,y,a,b] of [[-65,-84,118,210],[107,11,101,103]]){
   ctx.save();ctx.translate(x,y);ctx.rotate(-.43);ctx.scale(a,b);
   const light=ctx.createRadialGradient(0,0,.03,0,0,1);
   light.addColorStop(0,'#e1cc973c');light.addColorStop(.48,'#b3bb9121');light.addColorStop(1,'#b3bb9100');
   ctx.fillStyle=light;ctx.fillRect(-1,-1,2,2);ctx.restore();
 }
 // Leave cached grass low so labels and attack warnings remain readable.
 for(let i=0;i<760;i++){
   const x=(rnd()-.5)*600,y=(rnd()-.5)*550,t=rnd();
   if(width(x,y)>.58||Math.abs(x)<40&&Math.abs(y)<82||Math.abs(y+x*.66-45)<28)continue;
   ctx.strokeStyle=['#a1ad695b','#323e2b91','#7084509f','#c3bd7e60'][i%4];
   ctx.lineWidth=.55+t*.33;ctx.beginPath();ctx.moveTo(x,y);
   ctx.quadraticCurveTo(x+t*2,y-2-t*2,x+t*5-1,y-2-t*5);ctx.stroke();
 }
 if(s.region==='cradle')grove160(ctx,rnd);
 ctx.restore();return true;
}
const rocks160=new Image();
let rocks160Ready=false;
rocks160.onload=()=>{rocks160Ready=true;dirty=true};
rocks160.src='ember/cliffs160.webp';
// Dress existing solid tiles. No invisible obstruction is added to the route.
const rockSpots160=new Map([['-7,-7',0],['6,-7',1],['7,7',2],['-7,-1',1],['-8,2',0],
                           ['-5,7',1],['-1,8',0],['8,3',2]]);
function cliffStamp160(o,x,y){
 if(!view160Active()||!zoomed||!rocks160Ready)return false;
 const slot=rockSpots160.get(o.x+','+o.y);
 if(slot===undefined)return false;
 const scale=(o.slot>=8?118:107)*(s.region==='valley'?1.10:1);
 g.save();g.imageSmoothingEnabled=true;
 g.drawImage(rocks160,slot*256,0,256,256,x-scale*.5,y-scale*.93,scale,scale);
 g.restore();return true;
}
const wolfArt160=new Image();
let wolfReady160=false;
wolfArt160.onload=()=>{wolfReady160=wolfArt160.naturalWidth===576&&wolfArt160.naturalHeight===384;dirty=true};
wolfArt160.src='ember/wolf160.webp';
function wolfStamp160(m,size,phase,wave,rush,strength){
 if(!wolfReady160||classicArt||!m.story&&(m.opener||m.shade||m.breed!==0))return false;
 const gait=Number.isFinite(phase)&&phase>=0&&phase<1&&strength>.22;
 const walkFrames=[3,3,4,4,5,5,3,3];
 const frame=(m.mode==='warn'||wave>.08&&!rush)?2:
   wave>.12&&rush?5:gait?walkFrames[Math.min(7,Math.floor(phase*8))]:
   (!reduced&&(clock+(m.x||0)*139)%4500>3810?1:0);
 const edge=size*.99;
 g.save();g.scale(-1,1);g.imageSmoothingEnabled=true;
 g.drawImage(wolfArt160,frame%3*192,Math.floor(frame/3)*192,192,192,-edge*.5,-edge*.90,edge,edge);
 g.restore();return true;
}

// Local composition at the hearth. The player remains exactly at the input anchor.
function hearthFocus160(){
 if(!zoomed||s.region!=='cradle'||!view160Active()||!wildernessView110(visual)||
    $('characterLook').value!=='painted'||!characterPack.hasMotion('liska',1,'idle'))return 0;
 return easeMotion160((3.4-Math.hypot(visual.x-2,visual.y-1))/2.7);
}
function fireside160(){
 const panel=$('dialogue');
 return !panel.hidden&&panel.dataset.actor==='0'&&hearthFocus160()>0;
}
function groundLight160(ctx,x,y,w,h,angle,core,edge){
 ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.scale(w,h);
 const light=ctx.createRadialGradient(0,0,0,0,0,1);
 light.addColorStop(0,core);light.addColorStop(.58,edge);light.addColorStop(1,'#17201900');
 ctx.fillStyle=light;ctx.fillRect(-1,-1,2,2);ctx.restore();
}
function grove160(ctx,rnd){
 // Baked cool canopy shadows, with gaps for light on the path.
 for(const [x,y,a,b] of [[-139,55,126,83],[131,-132,117,129],[136,143,118,86],[-102,-162,94,105]]){
   groundLight160(ctx,x,y,a,b,-.68,'#09171ad9','#1020258a');
   for(let i=0;i<38;i++){
     const u=rnd()*6.28,r=Math.sqrt(rnd());
     groundLight160(ctx,x+Math.cos(u)*a*r,y+Math.sin(u)*b*r,9+rnd()*23,5+rnd()*11,-.67,'#07171448','#13222722');
   }
 }
 groundLight160(ctx,20,28,149,66,.66,'#ffde8a52','#e7c97723');
 // Small patches of grass clustered along the verge.
 for(let i=0;i<45;i++){
   const x=rnd()*230-115,y=x*.61+(i%2?54:-60)+rnd()*22;
   groundLight160(ctx,x,y,13,7,-.5,'#26291599','#1d291e45');
   for(let j=0;j<19;j++){
     const a=x+rnd()*16-8,b=y+rnd()*9-4;
     ctx.fillStyle=['#354530','#66713c','#a1a64c','#c9bc73'][j%4];
     ctx.beginPath();ctx.moveTo(a,b);ctx.lineTo(a-1,b);ctx.lineTo(a+rnd()*5-1,b-2-rnd()*5);ctx.fill();
   }
 }
}
