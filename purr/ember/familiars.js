// Independent joints. Rasterize each painted layer only once per palette.
const petLayers=new Map();
function petParts([id,,color,type]){
 if(petLayers.has(id))return petLayers.get(id);
 const moth=type==='moth',bat=type==='bat',bee=type==='bee',owl=type==='owl';
 const ink='#291a39',milk='#fff2d6';
 function layer(paint){
   const el=document.createElement('canvas');el.width=el.height=192;
   el.oncontextrestored=()=>{petLayers.delete(id);dirty=true};
   const c=el.getContext('2d');c.scale(4,4);c.translate(24,24);c.lineJoin=c.lineCap='round';
   const shape=(d,f,w=0,line=ink)=>{
     const p=typeof d==='string'?new Path2D(d):d;
     if(f){c.fillStyle=f;c.fill(p)}
     if(w){c.lineWidth=w;c.strokeStyle=line;c.stroke(p)}
   };
   const dot=(x,y,a,b,f,w=0,r=0)=>{
     const p=new Path2D();p.ellipse(x,y,a,b,r,0,Math.PI*2);shape(p,f,w);
   };
   function wash(...colors){
     const g=c.createLinearGradient(-3,-13,5,9);
     colors.forEach((v,i)=>g.addColorStop(i/(colors.length-1),v));return g;
   }
   paint(shape,dot,wash);return el;
 }
 const wing=layer((p,o,g)=>{
   const silk=g(milk,color,bat?'#68234a':'#443278');
   if(bat){
     p('M3 1 Q8 -13 22 -13 Q17 -8 22 -3 Q15 -5 16 3 Q10 0 8 8Z',silk,1.3);
     p('M8 3 Q10 -8 21 -12 M15 2 Q12 -6 21 -12 M20 -4 Q16 -8 21 -12',null,.85,ink);
     o(20,-12,1.5,1.5,'#ffde84',.6);
   }else if(moth||bee){
     p('M5 5 Q6 -13 20 -15 C25 -14 22 -5 16 0 C25 10 12 15 6 6Z',bee?g('white','#b6faff','#6294be'):silk,1.2);
     p('M7 4 Q16 -2 20 -13 M8 4 Q14 1 17 1 M9 5 L15 9',null,.7,milk);
     if(moth){o(17,-7,3,4,ink,0,.5);o(17,-7,2,2.7,color,0,.5);o(17,-8,1,1,'white');o(15,6,2,2,milk)}
   }else{
     p('M4 1 C12 0 15 -8 22 -9 Q23 -4 19 -1 Q21 3 16 4 Q17 9 7 9Z',silk,1.3);
     for(let i=0;i<3;i++)o(17-i*2,-3+i*4,4,1,milk,0,-.8);
   }
 });
 const body=layer((p,o,g)=>{
   o(0,6,7,9,g('white',color,ink),1.2);
   o(0,8,5,6,bee?color:milk);
   if(bee)p('M-5 9 Q0 12 5 9',null,2,ink);
   for(const d of [-1,1])o(3*d,14,2.1,1.6,'#ffae53',.85,-d*.4);
   p('M-6 4 Q0 9 6 4',null,2,'#b23350');
   o(0,7,2,2,'#ffb32f',.75);o(-.6,6.4,.85,.85,'white');
 });
 function head(closed){return layer((p,o,g)=>{
   const fur=g(milk,color,bat?'#583151':'#95605b');
   for(let d of [-1,1]){
     if(bee||moth){
       p('M0 -6 Q'+d*3+' -17 '+d*8+' -16',null,1.4);
       o(8*d,-16,1.9,1.9,color,.8);
     }else{
       o(7*d,-10,bat?4.6:3,bat?8:6,fur,1.2,.48*d);
       o(7*d,-10,bat?3:1.6,bat?6:4,bat?'#ff9da1':milk,0,.48*d);
     }
   }
   p('M-10 -4 Q-10 -11 -3 -12 L-5 -14 Q0 -14 2 -12 L4 -14 L4 -12 Q10 -10 10 -4 L12 -2 L10 -2 L11 0 Q7 6 0 5 Q-7 6 -11 0 L-10 -2 L-12 -2Z',fur,1.2);
   for(const d of [-1,1]){
     o(4*d,-2,5.4,6,bat?'#603653':milk,0,.3*d);
     o(d*7,0,1.9,1.05,'#ff8893');
     const x=4.2*d;
     if(closed)p('M'+(x-2.2)+' -2 q2 -4 4.4 0',null,1.4,bat?milk:ink);
     else{
       o(x,-3,3,3.8,ink);o(x,-2,2.35,2.3,color);o(x,-3,2,2.55,'#1b1428');
       o(x-1,-4.5,1.1,1.1,'white');o(x+.8,-2,.55,.55,'white');
     }
   }
   if(owl)p('M-1.6 -1 Q0 -2 1.6 -1 L0 2Z','#ffb43d',.6);
   else p('M-2 0 Q-1 2 0 0 Q1 2 2 0',null,.85,bat?milk:ink);
 })}
 const result={wing,body,face:head(false),smile:head(true)};
 petLayers.set(id,result);return result;
}
function drawFamiliar(ctx,item,t,rest=0){
 const a=petParts(item),happy=!reduced&&performance.now()<petJoy;
 const flap=Math.sin(t*(item[3]==='bee'?3:1.6))*(1-rest*.92),tilt=Math.sin(t*.43)*(1-rest*.63);
 const draw=part=>ctx.drawImage(part,-24,-24,48,48);
 ctx.save();ctx.translate(0,happy?-3*Math.abs(flap):tilt*1.6);
 for(let d of [-1,1]){
   ctx.save();ctx.scale(d,1);ctx.rotate(flap*.36);draw(a.wing);ctx.restore();
 }
 draw(a.body);ctx.rotate(tilt*(happy?.32:.13));draw(rest>.86||happy||t%31>29.9?a.smile:a.face);
 if(item===fluff&&s.camp?.form>=2){
   dotCrown(ctx,s.camp.form);
 }
 if(happy){
   ctx.translate(11,-16+flap);
   ctx.fillStyle='#ff7286';ctx.fill(new Path2D('M0 4 C-10 -2 -3 -6 0 -3 C3 -6 10 -2 0 4'));
 }
 ctx.restore();
}
let petFollow;
setInterval(()=>{
 if(reduced||document.hidden||!$('boutique')?.open&&!$('huntBook')?.open)return;
 const t=performance.now()*.01;
 for(const el of document.querySelectorAll('dialog[open] canvas')){
   if(!el.lightItem)continue;
   const rect=el.getBoundingClientRect();
   if(rect.bottom<0||rect.top>innerHeight)continue;
   const c=el.getContext('2d');c.clearRect(-25,-25,50,50);lightIcon(c,el.lightItem,t);
 }
},66);
function dotCrown(c,stage){
 c.fillStyle=stage===3?'#ffc54f':'#88f6d2';c.strokeStyle='#6e3a35';c.lineWidth=.85;
 const p=new Path2D(stage===3?'M-6 -12L-7 -19L-3 -16L0 -22L3 -16L7 -19L6 -12Z':'M0 -12Q-10 -12 -8 -19Q-2 -18 0 -12Q3 -20 9 -18Q8 -12 0 -12');
 c.fill(p);c.stroke(p);
}

let petIdle60=0;
function restPet60(item){
 if(item!==fluff||reduced||!s.hp||clock<petJoy||walk||driving||target||s.hunts?.run||s.watch?.raid||!closeTo(0,0)){
   petIdle60=clock;return 0;
 }
 return Math.max(0,Math.min(1,(clock-petIdle60-4000)/900));
}
