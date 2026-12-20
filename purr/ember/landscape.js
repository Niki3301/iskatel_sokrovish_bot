// 0.61: local geology and flora share the original atlases, not the same palette.
// stain, rock, path, stream light/deep, gravel, accent, roadside details
const land61=Object.freeze({
 cradle:   ['#526b3e','#59716c','#dbc08b','#46a687','#296565','#fff2c6','#c9ed77',[12,13,14]],
 forest:   ['#2e563c','#395b4d','#bfa16e','#448e72','#21584b','#dfba7c','#dcce52',[13,12,13]],
 valley:   ['#956346','#75584f','#d4a875','#51a3a6','#2f6c83','#f8c58f','#eb965f',[14,12,14]],
 city:     ['#776e62','#766877','#c8aaa0','#5794aa','#35647f','#ffe4c1','#f4be8c',[6,15,6]],
 ash:      ['#604033','#5f3c3a','#9b6b58','#cc6c41','#753d40','#ffaf7c','#ff955f',[6,15,6]],
 ice:      ['#91bbdb','#6f95bf','#bfd9e7','#87e2ff','#4384be','#e3ffff','#a3e6ff',[6,14,6]],
 ruins:    ['#456465','#50646e','#7c9e8d','#60b6ac','#306d83','#bdf2df','#7fe3c7',[10,6,14]],
 under:    ['#3e2d58','#564370','#957098','#9a78d4','#4e3d83','#dfb8ff','#bb9df1',[11,6,15]],
 exile:    ['#64643c','#69604c','#a99862','#709c71','#475d59','#e4d195','#d2cd79',[14,6,14]],
 forbidden:['#4c3158','#674166','#86629b','#ae6f9c','#5e3a72','#e8a9e3','#e891b6',[15,14,15]],
 ancient:  ['#7a703d','#8c7957','#bbab79','#6c9e67','#3f6e58','#f7dda0','#ecd995',[10,14,12]],
 ascended: ['#676a97','#8d8cbb','#c1bee0','#a4baff','#596da7','#e7e5ff','#c4bbff',[14,6,15]]
});
const palette61=zone=>land61[zone]??land61.cradle;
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
   }else if(i%3===0&&Math.abs(x)>1&&(!wildernessTile110(x,y)||i%4===0)){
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
     if(seed%11||Math.abs(y)<2||Math.max(Math.abs(x),Math.abs(y))>20||wildernessTile110(x,y)&&seed%3)continue;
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

// An original, readable silhouette for each region. Geometry is baked into the
// existing ground layer; no extra per-frame draw loop or downloads are needed.
const sites61=Object.freeze({
 cradle:['Мятные ворота','M-30 0L-29-24Q-20-48 0-51Q21-48 29-24L30 0H19L18-24Q12-36 0-40Q-12-36-18-24L-19 0Z','M-18-33Q-28-39-30-49Q-19-48-15-39M17-33Q27-44 32-44Q30-35 22-30'],
 forest:['Древо медовой смолы','M-29 0L-14-10L-11-28L-29-42L-35-56L-21-66L-7-61L2-73L16-64L30-63L37-47L29-35L10-28L11-9L26 0Z','M-9-33Q0-21 0-7M3-38Q9-31 16-38M-17-52H-8'],
 valley:['Ребро великана','M-35 0L-39-14Q-39-49-15-58Q19-68 39-41L31-36Q15-53-5-47Q-28-39-25-14L-20 0Z','M-20-31L-29-36M-6-44L-11-53M11-43L15-53'],
 city:['Медные часы','M-20 0V-40L-27-46L-20-53H-12L0-69L12-53H20L27-46L20-40V0Z','M13-36A13 13 0 1 1-13-36A13 13 0 1 1 13-36M0-45V-36L7-34M-6 0V-15H6V0'],
 ash:['Треснувшая жаровня','M-23 0L-16-16H-8V-22L-24-33L-33-46H33L24-33L8-22V-16H16L23 0Z','M-24-43L-11-34L-4-40L6-29L13-34M0-48Q-12-51-7-58Q1-69 1-75Q13-63 7-54'],
 ice:['Ледяная корона','M-34 0L-40-30L-25-55L-16-35L-4-72L7-43L22-61L35-24L29 0Z','M-4-67L-3-7M22-57L14-11M-25-51L-20-10'],
 ruins:['Расколотые столпы','M-35 0H34L29-10H21V-43H29V-55L11-48L-2-58L-12-52L-30-60V-45H-22V-10H-30ZM-10-10V-46L9-39V-10Z','M-23-54L-13-47M20-38H12M28-8H14'],
 under:['Чёрный камертон','M-20 0L-12-12H-6V-31L-24-52V-70H-14V-55L0-43L14-55V-70H24V-52L6-31V-12H12L20 0Z','M0-7V-34M-12-47L-5-42M13-47L6-42'],
 exile:['Одинокий парус','M-34 0L-29-13H-10L-10-67H-4V-64L29-20L-4-26V-13H21L28 0Z','M-4-58L13-24M-24-7Q-5-1 19-7'],
 forbidden:['Колодец без отражения','M-38 0V-10L-32-20L-27-47L-20-58H-12L-17-47L-23-21H23L17-47L12-58H20L27-47L32-20L38-10V0Z','M-25-13Q0-23 25-13Q0-4-25-13ZM0-57L10-48L0-39L-10-48Z'],
 ancient:['Спящий зверь','M-42 0L-40-17L-34-26L-38-38L-34-51L-24-41L-12-44L-4-56L0-39Q24-37 34-21L42-14L40 0Z','M-30-28Q-23-34-17-27M-17-14Q-11-19-7-17M4-21Q24-16 29-6'],
 ascended:['Небесный компас','M-20 0L-10-15H-5V-26L-22-44L0-67L22-44L5-26V-15H10L20 0ZM0-58L-14-44L0-31L14-44Z','M0-58V-31M-14-44H14M-30-44H-23M23-44H30']
});
const sitePositions61=new Map(),siteShapes61=new Map();
function site61(zone){
 if(!sitePositions61.has(zone)){
   const candidates=[[4,-6],[5,-4],[2,-6],[-4,-3],[3,4],[-3,5]];
   const visit=candidates.find(([x,y])=>!solid(zone,x,y)&&!realm.people.some(n=>n.zone===zone&&Math.abs(n.x-x)+Math.abs(n.y-y)<2));
   if(!visit)return null;
   const look=sites61[zone]??sites61.cradle;
   sitePositions61.set(zone,{name:look[0],x:visit[0],y:visit[1]});
 }
 return sitePositions61.get(zone);
}
function landmark61(ctx,zone){
 const visit=site61(zone);if(!visit)return;
 if(!siteShapes61.has(zone))siteShapes61.set(zone,(sites61[zone]??sites61.cradle).slice(1).map(d=>new Path2D(d)));
 const [shape,marks]=siteShapes61.get(zone),[x,y]=iso(visit.x+.2,visit.y-.15);
 const [,stone,path,,deep,light,accent]=palette61(zone);
 ctx.save();ctx.translate(x,y);
 ellipseOn(ctx,0,1,44,12,deep+'6e');ellipseOn(ctx,0,-1,35,7,stone);
 const fill=ctx.createLinearGradient(-24,-65,22,-4);fill.addColorStop(0,light);fill.addColorStop(.38,path);fill.addColorStop(1,stone);
 ctx.fillStyle=fill;ctx.strokeStyle=deep;ctx.lineWidth=2;ctx.stroke(shape);ctx.fill(shape,'evenodd');
 ctx.strokeStyle=accent;ctx.lineWidth=2.2;ctx.lineCap='round';ctx.lineJoin='round';ctx.stroke(marks);
 ctx.restore();
}
