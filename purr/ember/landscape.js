// Detail is seeded by world position. Scrolling never resamples the vegetation.
const prints581=[];
let paw581=null,zone581='';
function traces581(){
 if(zone581!==s.region||reduced||quality==='low'||!zoomed){
   prints581.length=0;paw581=null;zone581=s.region;return;
 }
 const {x,y}=visual;
 if(paw581){
  const u=x-paw581.x,v=y-paw581.y,d=Math.hypot(u,v);
  if(d>.34&&d<1.6){
    prints581.push({x:paw581.x,y:paw581.y,at:clock,a:Math.atan2((u+v)*13,(u-v)*25),side:paw581.side});
    if(prints581.length>16)prints581.shift();
    paw581={x,y,side:-paw581.side};
  }else if(d>=1.6)paw581=null;
 }
 if(!paw581)paw581={x,y,side:1};
 for(const p of prints581){
  const f=(clock-p.at)/3500;if(f>=1)continue;
  const [a,b]=iso(p.x,p.y);
  g.save();g.translate(a,b);g.rotate(p.a);g.translate(0,p.side*3.2);
  g.globalAlpha=.54*(1-f);
  const color=['under','ash','forbidden'].includes(s.region)?'#ffe1ac':'#392528';
  ellipse(0,0,1.9,1.5,color);
  for(let i=-1;i<=1;i++)ellipse(2.6-Math.abs(i)*.56,i*1.7,.67,.67,color);
  g.restore();
 }
}
function forest581(o,x,y){
 if(classicArt)return false;
 const k=o.slot;
 if(k===8||k===9)return stamp581(g,nature581,k,x,y,o.size);
 if(![0,1,3].includes(k))return false;
 const seed=Math.abs(13*o.x+29*o.y);
 const frame=k===3?3:(s.region==='valley'||seed%7===1)?2:k===1?0:1;
 if(!stamp581(g,nature581,frame,x,y,o.size,.96))return false;
 if(!reduced&&quality!=='low'&&zoomed&&frame!==1&&seed%3===0){
   const f=(clock/4400+seed*.27)%1;
   g.save();g.translate(x-16+Math.sin(f*13)*8+f*30,y-o.size*(.6-.61*f));
   g.rotate(f*10);g.globalAlpha*=Math.sin(f*Math.PI);
   ellipse(0,0,3.8,1.6,['#bbdf5a','#eca53d','#fa8736','#fbffff'][frame]);g.restore();
 }
 return true;
}
function terrain581(ctx){
 if(classicArt||!sheet(nature581))return;
 let seed=3187+zones.indexOf(s.region);
 const rand=()=>((seed=seed*16807%2147483647)/2147483647);
 const lush=['cradle','forest','valley','ancient','exile'].includes(s.region);
 const ice=['ice','ascended'].includes(s.region);
 ctx.save();
 // Pebbles and grass are baked once, so extra ground detail does not cost draw calls per frame.
 for(let i=0;i<1150;i++){
   const x=rand()*41-20.5,y=rand()*41-20.5,[a,b]=iso(x,y);
   if(y>-1.2&&y<1.2){
     ellipseOn(ctx,a,b,1.3+rand()*2,.45+rand(),ice?'#c3d6e644':i%2?'#966b4d2e':'#ffe6b144');
   }else if(i%3===0&&Math.abs(x)>1){
     const n=lush?[7,7,5,4,7,6][i/3%6]:6;
     if(!lush&&i%12)continue;
     stamp581(ctx,nature581,n,a,b,n===6?14+rand()*13:11+rand()*16);
   }else if(lush){
     ctx.fillStyle=i%2?'#2f491d28':'#f3ee8454';ctx.fillRect(a,b,1+rand()*3,1.2);
   }
 }
 ctx.restore();
}
function life581(){
 if(zoomed&&!classicArt&&s.x>=19&&s.x<=37){
   for(const y of [-16,0,16]){
     if(Math.abs(y-s.y)>12)continue;
     const x=27+Math.round(2*Math.sin((y+zones.indexOf(s.region))/6));
     if(cell56(x,y)!=='=')continue;
     const [a,b]=iso(x+.5,y+.5);
     g.save();g.translate(a,b);g.scale(-1,.72);
     stamp581(g,nature581,11,0,0,112,.58);g.restore();
   }
 }
 traces581();
 if(reduced||quality==='low'||!zoomed||classicArt)return;
 const t=clock/1000;
 if(['cradle','valley','forest','exile','ancient'].includes(s.region)){
   const x0=Math.floor((camera.x-450)/50+(camera.y-285)/26);
   const y0=Math.floor((camera.y-285)/26-(camera.x-450)/50);
   for(let dx=-9;dx<=9;dx++)for(let dy=-9;dy<=9;dy++){
     const x=x0+dx,y=y0+dy,seed=Math.abs(x*29+y*17+x*y*3);
     if(seed%11||Math.abs(y)<2||Math.max(Math.abs(x),Math.abs(y))>20)continue;
     const [a,b]=iso(x+.35,y+.14);
     g.save();g.translate(a,b);g.transform(1,0,Math.sin(t*2.7+a*.02)*.17,1,0,0);
     stamp581(g,nature581,7,0,0,14+seed%9);g.restore();
   }
 }
 if(s.x>=20&&s.x<=37){
   const z=zones.indexOf(s.region);
   g.save();g.strokeStyle='#dcffffad';g.lineWidth=.88;
   for(let y=s.y-11;y<=s.y+11;y++){
     const x=27+Math.round(2*Math.sin((y+z)/6));
     if(cell56(x,y)!=='r')continue;
     const [a,b]=iso(x,y),p=((t*.49+y*.719)%1+1)%1;
     g.globalAlpha=Math.sin(p*Math.PI);g.beginPath();g.ellipse(a+5,b+3,p*13,p*5,0,.4,5.9);g.stroke();
   }
   g.restore();
 }
}
function shore581(o,x,y){
 if(classicArt)return false;
 const size=o.size;
 if(o.id===0)return stamp581(g,nature581,o.x===39?9:o.y===39?10:8,x,y,size*.9,.82);
 if(o.id===6)return stamp581(g,nature581,s.region==='ice'?3:Math.abs(o.x+o.y)%3,x,y,size,.96);
 if(o.id===1)return stamp581(g,nature581,6,x,y,size);
 if(o.id===8)return stamp581(g,goods581,3,x,y,size);
 if(o.id!==3||!stamp581(g,nature581,12,x,y,size))return false;
 if(!reduced&&quality!=='low'){
   g.save();g.lineWidth=1.6;g.strokeStyle='#e3ffffbe';
   for(let j=0;j<20;j++){
     const f=(clock/790+j*.143)%1;
     g.globalAlpha=Math.sin(Math.PI*f)*.65;
     const u=x+(j%8-4)*3.2-f*9,v=y-78+f*54;
     g.beginPath();g.moveTo(u,v);g.lineTo(u-.8,v+9*f+3);g.stroke();
   }
   g.restore();
 }
 return true;
}
