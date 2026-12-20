/* Cached scenery only: every wall keeps its original footprint, height and hit test. */
const cityBlocks120=new Map();
const cityMaterials120=[
 ['#22313b','#35414e','#455763','#667681','#719199','#b8daf0','#ffc283'],
 ['#2c2831','#4a3943','#5b474b','#80665e','#99846e','#baa8bd','#ffbd76'],
 ['#253135','#3d5253','#4a6263','#647773','#808f75','#a0c6be','#bcf4de']
];
function cityBlockKey120(o){
 const dist=o.x>=41?2:o.y>=16&&o.x>=15?1:0;
 return [o.rainBlock,dist,((o.x*191+o.y*113)%3+3)%3].join(':');
}
function makeCityBlock120(key){
 const [type,str,variantStr]=key.split(':'),variant=Number(variantStr);
 const mat=cityMaterials120[+str],h=type==='#'?30:type==='g'?25:40;
 const [dark,light,top,trim,lichen,wet,glow]=mat;
 const canvas=document.createElement('canvas'),s=1.5;
 canvas.width=96;canvas.height=102;
 const ctx=canvas.getContext('2d');ctx.scale(s,s);ctx.translate(32,52);
 const poly=(ps)=>{
   const p=new Path2D();ps.forEach(([x,y],i)=>i?p.lineTo(x,y):p.moveTo(x,y));p.closePath();return p;
 };
 const left=poly([[-23,0],[0,12],[0,12-h],[-23,-h]]);
 const right=poly([[0,12],[23,0],[23,-h],[0,12-h]]);
 const roof=poly([[-23,-h],[0,-h-12],[23,-h],[0,-h+12]]);
 const line=(x,y,endx,endy,color,w=.65)=>{
   ctx.strokeStyle=color;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(endx,endy);ctx.stroke();
 };
 for(const [side,face,color] of [[-1,left,dark],[1,right,light]]){
   ctx.save();ctx.clip(face);const grad=ctx.createLinearGradient(0,-h,0,13);
   grad.addColorStop(0,trim);grad.addColorStop(.14,color);grad.addColorStop(1,dark);
   ctx.fillStyle=grad;ctx.fill(face);
   for(let row=1;row<=5;row++){
     const y=-h+row*7+1;
     line(0,y+12,side*23,y,'#111722a2');
     line(0,y+13,side*23,y+1,wet+'29');
     const mid=side*(8+(row+variant)%3*4);
     line(mid,y+12-Math.abs(mid)*.52,mid,y+17-Math.abs(mid)*.52,'#18212c8e');
   }
   for(let i=0;i<5;i++){
     const x=side*(1+(i*11+variant*7)%23),y=-h+7+(i*9+variant*5)%(h-2);
     ctx.fillStyle=(i%2?lichen:'#152431')+'53';ctx.fillRect(x,y,1+i%3,.9);
   }
   if(type==='b'&&side===1){
     const x=7+variant*2,y=-21;
     const window=poly([[x-1,y+8],[x-1,y],[x+2.6,y-5.8],[x+6.6,y],[x+6.6,y+8]]);
     ctx.fillStyle='#192330';ctx.fill(window);ctx.strokeStyle=trim;ctx.lineWidth=1.75;ctx.stroke(window);
     const shines=poly([[x+.7,y+6.8],[x+.7,y+.9],[x+2.6,y-2.6],[x+4.9,y+.9],[x+4.9,y+6.8]]);
     ctx.fillStyle=glow;ctx.globalAlpha=variant===2?.46:.82;ctx.fill(shines);ctx.globalAlpha=1;
     line(x+2.7,y-.3,x+2.7,y+6.8,'#392b33',.85);
   }
   if(type==='g'){
     for(let q=1;q<=4;q++){
       const x=side*q*4.8;line(x,-h+13-Math.abs(x)*.52,x,10-Math.abs(x)*.52,trim,1.3);
     }
   }
   ctx.restore();
 }
 ctx.save();ctx.clip(roof);
 const slate=ctx.createLinearGradient(-24,-h-12,22,-h+12);
 slate.addColorStop(0,dark);slate.addColorStop(.57,top);slate.addColorStop(1,trim);
 ctx.fillStyle=slate;ctx.fill(roof);
 for(let i=0;i<6;i++){
   const k=i*7-20;
   line(k,-h-14,k+16,-h+14,'#192430b0',.7);
   line(k+.7,-h-14,k+16.7,-h+14,wet+'63',.38);
 }
 for(let i=0;i<6;i++){const x=((i*19+variant*13)%43)-21;line(x,-h-3+i%3,x+4,-h-5+i%3,lichen+'58',.7)}
 ctx.restore();
 ctx.strokeStyle=trim;ctx.lineWidth=.85;ctx.stroke(roof);
 line(-23,-h,0,12-h,wet+'7c',.85);
 return canvas;
}
function drawCityDressing120(o,x,y){
 if(!zoomed||!o.rainBlock)return false;
 const k=cityBlockKey120(o);
 if(!cityBlocks120.has(k))cityBlocks120.set(k,makeCityBlock120(k));
 const img=cityBlocks120.get(k);
 g.save();g.imageSmoothingEnabled=true;g.drawImage(img,x-32,y-52,64,68);g.restore();return true;
}

function cityLabelMode120(){
 return zoomed&&rainEnabled76()&&(!!s.rain.quarter||Math.min(
  distanceTo({x:12,y:14}),distanceTo({x:21,y:10}),distanceTo({x:12,y:20})
 )<=7);
}
function cityLabelRank120(o,qx,qy){
 if(o.x===qx&&o.y===qy&&!o.remote)return 6;
 if((o.arch110||o.archWeaponRack)&&distanceTo(o)<=4)return 5;
 if(o.rainKey&&target?.x===o.x&&target?.y===o.y)return 5;
 if(o.rainEnemy&&distanceTo(o)<=3)return 4;
 if(o.rainKey&&distanceTo(o)<=3)return 3;
 if(o.rainKey&&distanceTo(o)>6)return -1;
 return wildernessLabelRank110(o,qx,qy);
}
