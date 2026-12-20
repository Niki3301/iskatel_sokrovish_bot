// Paint expensive materials only during the terrain rebuild.
function paintedLand(ctx,ix){
 // Index into biomes.webp or -1 for the full-resolution meadow.
 const [slot,grade]=[
  [-1,'saturate(.92) brightness(.96)'],[3,'none'],[-1,'hue-rotate(-29deg) saturate(.82)'],
  [1,'none'],[2,'none'],[0,'none'],[1,'hue-rotate(148deg) saturate(.73) brightness(.87)'],
  [2,'hue-rotate(218deg) brightness(.95)'],[-1,'hue-rotate(-34deg) brightness(.79)'],
  [3,'hue-rotate(96deg) saturate(1.16)'],[1,'sepia(.62) saturate(1.21)'],[0,'hue-rotate(40deg) saturate(1.36)']
 ][ix]||[-1,'none'];
 const art=sheet(slot<0?'meadow':'biomes');if(!art)return false;
 ctx.save();
 ctx.filter=grade;
 if(slot<0)ctx.drawImage(art,21,22,858,526);
 else{
  const w=art.naturalWidth/2,h=art.naturalHeight/2;
  ctx.drawImage(art,slot%2*w+3,Math.floor(slot/2)*h+3,w-6,h-6,21,58,858,454);
 }
 ctx.restore();
 const mist=ctx.createRadialGradient(450,275,38,450,275,348);
 mist.addColorStop(0,ix===5?'#bde7ff19':'#15354312');
 mist.addColorStop(1,['#08283b96','#051a3236','#722f2566','#63353455','#310d0826','#66bbfc55',
  '#03668877','#431d6e44','#68360977','#4a104444','#8f450533','#2d257777'][ix]);
 ctx.fillStyle=mist;ctx.fillRect(20,60,860,450);
 return true;
}
function brook(ctx,rand){
 ctx.save();
 const bank=new Path2D('M216 418 C250 365 303 391 308 353 Q314 327 351 337 C383 346 386 323 403 329 C425 336 413 357 396 360 C367 365 332 339 324 363 C307 399 273 380 233 434Z');
 const water=ctx.createLinearGradient(324,334,326,380);
 for(const [p,c] of [[0,'#0b4046'],[.28,'#167478'],[.56,'#42d2bc'],[.76,'#1a9795'],[1,'#205867']])water.addColorStop(p,c);
 ctx.lineJoin='round';
 for(const [w,c] of [[12,'#19241455'],[8,'#b19b5a'],[5,'#4a5231'],[2,'#72d8af']]){
  ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke(bank)
 }
 ctx.fillStyle=water;ctx.fill(bank);ctx.save();ctx.clip(bank);
 for(let i=0;i<440;i++){
  const x=245+rand()*168,y=330+rand()*67;
  ellipseOn(ctx,x,y,rand()*5,.2+rand()*.46,i%4?'#b2fff774':'#10596774')
 }
 ctx.restore();
 for(const [x,y] of [[395,332],[379,361],[356,340],[333,337],[307,354],[306,386],[267,382],[400,358]]){
  for(let i=0;i<4;i++)sprite(ctx,'scenery',14,x-6+rand()*14,y+rand()*5,5+rand()*12);
  sprite(ctx,'scenery',rand()>.6?13:12,x,y,11+rand()*7);
 }
 for(let j=0;j<6;j++){
  const x=312+j*5.4,y=336-4*Math.sin(j*Math.PI/5);
  ctx.fillStyle='#362322';ctx.fillRect(x,y,6,33);
  ctx.fillStyle=j%2?'#985935':'#b97949';ctx.fillRect(x,y,4.8,30);
  ctx.fillStyle='#f9c17c';ctx.fillRect(x,y,1,29);
  ctx.fillStyle='#663c26';ctx.fillRect(x+3,y+rand()*8,.6,14);
 }
 for(const y of [335,364]){
  ctx.strokeStyle='#4f301c';ctx.lineWidth=2.2;ctx.beginPath();ctx.moveTo(311,y-8);ctx.quadraticCurveTo(329,y-1,345,y-8);ctx.stroke();
  ctx.strokeStyle='#ebb873';ctx.lineWidth=.8;ctx.stroke();
  for(const x of [311,345]){
   ctx.fillStyle='#623721';ctx.fillRect(x-2,y-10,5,15);ctx.fillStyle='#b76f38';ctx.fillRect(x-2,y-9,2,12);
   ellipseOn(ctx,x,y-10,3.4,1.7,'#ffd289');
  }
 }
 ctx.restore();
}
function cliff(ctx,rand,flora){
 ctx.save();
 for(let i=0;i<155;i++){
  const x=25+i*5.5,y=506-Math.abs(450-x)*.52;
  if(i%3===0){
   const w=10+rand()*19;
   ellipseOn(ctx,x,y+34,w,3,'#1840514a');
   ellipseOn(ctx,x,y+36+rand()*6,w*.72,.75,'#aaffed83');
  }
  if(i%2===0)sprite(ctx,'scenery',14,x+rand()*6,y+20+rand()*16,14+rand()*38);
  if(rand()<.27)sprite(ctx,'scenery',flora===12&&rand()<.23?13:flora,x,y+8+rand()*9,10+rand()*21);
 }
 ctx.restore();
}
function beacon(x,y){
 if(wildernessView110(visual)>.25){wildernessBeacon110(x,y);return}
 ellipse(x,y+2,23,7,'#182c3455');
 g.save();g.translate(x,y+1);g.scale(1,.34);g.rotate(reduced?0:clock*.00038);
 g.strokeStyle='#fff1ae';g.lineWidth=1.6;g.beginPath();g.arc(0,0,24,0,7);g.stroke();
 g.strokeStyle='#ffe69cbd';g.setLineDash([12,5,2,5]);g.beginPath();g.arc(0,0,27,0,7);g.stroke();g.restore();
}
function glade(night,rain){
 if(quality==='low')return;
 const t=reduced?0:clock/1000;
 g.save();
 if(['cradle','forest','ancient','valley','exile'].includes(s.region)&&!rain){
  g.save();g.transform(1,0,-.58,1,Math.sin(t*.36)*10,0);
  for(const [x,w] of [[501,37],[577,12],[734,58],[793,9],[915,30]]){
   const sun=g.createLinearGradient(x-w,0,x+w,0);
   sun.addColorStop(0,'#fff9b800');sun.addColorStop(.58,'#fff7bd');sun.addColorStop(1,'#fffcce00');
   g.globalAlpha=(.1-.067*night)*(.84+.16*Math.sin(x+t));g.fillStyle=sun;
   g.fillRect(x-w,-100,w*2,800);
  }
  g.restore();
 }
 if(s.region==='cradle'){
  const r=64+Math.sin(t*9)*2.4+Math.sin(t*17)*1.8;
  const glow=g.createRadialGradient(407,276,1,407,276,r);
  glow.addColorStop(0,'#ffdf86af');glow.addColorStop(.38,'#ff8d253d');glow.addColorStop(1,'#ff7e1800');
  g.save();g.globalAlpha=zoomed?1-.43*wildernessView110(visual):1;
  g.fillStyle=glow;g.fillRect(330,202,145,145);g.restore();
  if(!reduced)for(let i=0;i<9;i++){
   const p=(t*.64+i*.328)%1;
   g.globalAlpha=1-p;ellipse(407+Math.sin(i*7+t*2)*9,270-p*37,.8,1.1,'#fff5af');
  }
 }
 g.restore();
}
const emblems=new Image();
emblems.onload=()=>document.documentElement.classList.add('gilt');
emblems.src='ember/gilded.webp';
