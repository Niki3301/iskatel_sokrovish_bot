// The chapel replaces one existing solid tree tile. The etched slab and both
// roads use existing walkable tiles. No new save keys, rewards or collision.
const archClue110={x:9,y:12,arch110:true,name:'Часовня Безъязыкого колокола'};
const archFootpath110=[[8,11],[8,12],[9,12],[9,13],[10,13],[11,13],[11,14]];
function archAvailable110(){return rainEnabled76()&&!s.echo&&!s.moon&&!s.hunts?.run&&!s.rain.run}
function archGround110(ctx){
 const p=archFootpath110.map(q=>iso(...q));
 ctx.save();ctx.lineJoin='round';ctx.lineCap='round';
 for(const [w,color] of [[15,'#282936b9'],[8,'#847558b5'],[2,'#ba9b69a0']]){
   ctx.beginPath();for(const [i,[x,y]] of p.entries())i?ctx.lineTo(x,y):ctx.moveTo(x,y);
   ctx.lineWidth=w;ctx.strokeStyle=color;ctx.stroke();
 }
 for(const [index,[x,y]] of p.entries()){
   ctx.fillStyle=index%2?'#806a54':'#aea08a';
   ctx.fillRect(x-4,y-2,8,2);
 }
 ctx.restore();
}
let chapelPaint111=null,chapelRequested111=false;
function chapelBitmap111(){
 if(!chapelRequested111){
   chapelRequested111=true;
   const img=new Image();
   img.onload=()=>{if(img.naturalWidth>0&&img.naturalHeight>0){chapelPaint111=img;dirty=true}};
   img.src='ember/chapel111.webp';
 }
 return chapelPaint111;
}
function archWall110(o,x,y){
 if(o.x!==10||o.y!==12||!archAvailable110())return false;
 if(!zoomed)return false;
 const [hx,hy]=iso(visual.x,visual.y);
 g.save();g.translate(x+3,y);
 if(y>hy&&y-hy<74&&Math.abs(x+3-hx)<21)g.globalAlpha*=.63;
 ellipse(5,2,43,9,'#1717229c');
 const paintArt=chapelBitmap111();
 if(paintArt){
   const ratio=Math.min(96/paintArt.width,102/paintArt.height),pw=paintArt.width*ratio,ph=paintArt.height*ratio;
   g.imageSmoothingEnabled=true;
   g.drawImage(paintArt,7-pw*.51,3-ph,pw,ph);
   g.restore();return true;
 }
 const paint=(path,fill,stroke,width=1)=>{
   const p=new Path2D(path);g.fillStyle=fill;g.fill(p);
   if(stroke){g.strokeStyle=stroke;g.lineWidth=width;g.stroke(p)}
 };
 // Weathered gable, side wall and flying buttresses.
 paint('M -24 2 L -27 -42 L -14 -43 L 5 -87 L 24 -61 L 30 -42 L 42 -35 L 42 1 L 23 10 Z',
   '#2a2a3b','#1b1929',1.8);
 paint('M 23 -43 L 7 -85 L 35 -77 L 52 -51 L 42 -35 L 42 1 L 23 10 Z',
   '#414154','#222234');
 paint('M -22 1 L -24 -41 L -13 -41 L 5 -83 L 23 -44 L 23 6 Z',
   '#716673','#bdb1b2',1.3);
 paint('M -27 3 L -30 -19 L -24 -34 L -18 -34 L -18 3 Z M 19 6 L 19 -32 L 26 -41 L 33 -39 L 31 8 Z',
   '#7a707b','#3e3747');
 paint('M -20 -6 L -16 -22 Q -13 -32 -3 -41 Q 10 -32 13 -22 L 13 3 L 4 4 L 4 -19 Q 2 -25 -3 -30 Q -8 -24 -9 -18 L -9 -1 Z',
   '#aba1a3','#322c3b');
 paint('M -10 0 L -9 -18 Q -7 -25 -3 -30 Q 1 -26 4 -19 L 5 4 Z','#242132');
 paint('M -6 -54 L -5 -64 L 5 -75 L 15 -63 L 14 -53 Z','#272434','#b7a8aa');
 const t=reduced?0:clock*.0018;
 const glimmer=haloSheet('arch110-glimmer',[[0,'#a4cbe963'],[.47,'#84addb33'],[1,'#577bc500']]);
 g.drawImage(glimmer,-20,-83,51,43);
 // A cracked bronze bell with no clapper, framed by the lancet.
 paint('M -1 -56 Q 2 -57 2 -62 Q 3 -68 6 -68 Q 11 -68 11 -62 Q 11 -58 13 -56 L 8 -55 L 7 -57 L 6 -55 Z',
   '#c69b72','#745370');
 g.strokeStyle='#c9a981';g.lineWidth=.9;g.beginPath();g.moveTo(6,-56);g.lineTo(7,-59);g.lineTo(6,-62);g.stroke();
 g.strokeStyle='#a49ba260';g.beginPath();
 for(const [ax,ay,bx,by] of [[-21,-36,-12,-36],[13,-36,20,-36],[10,-43,17,-43],[-13,-46,-6,-46],[27,-51,35,-48],[32,-23,41,-19],[33,-15,41,-11]]){
   g.moveTo(ax,ay);g.lineTo(bx,by);
 }
 g.stroke();
 g.strokeStyle='#7a8b7199';g.lineWidth=1.6;g.beginPath();
 g.moveTo(-23,-35);g.quadraticCurveTo(-31,-22,-23,-10);g.moveTo(20,-12);g.quadraticCurveTo(25,-8,25,4);g.stroke();
 if(!reduced&&quality!=='low')for(let i=0;i<3;i++){
   const lift=(t*.25+i*.33)%1;
   ellipse(3+Math.sin(lift*8+i)*12,-22-35*lift,.9,.9,'#d0dbd37a');
 }
 g.restore();return true;
}
function drawArchClue110(o,x,y){
 if(Math.abs(x-camera.x)>c.width/(2*camera.k)+30||Math.abs(y-camera.y)>c.height/(2*camera.k)+40)return;
 if(zoomed){
   g.save();g.translate(x,y);
   ellipse(0,1,16,6,'#27242bd9');
   const slab=new Path2D('M -9 1 L -12 -15 L 3 -20 L 11 -14 L 9 -3 Z');
   g.fillStyle='#504956';g.fill(slab);g.strokeStyle='#9f8d91';g.stroke(slab);
   g.strokeStyle='#d5bc8d';g.lineWidth=1.5;g.beginPath();g.moveTo(-5,-10);g.lineTo(2,-13);g.lineTo(3,-9);g.moveTo(-4,-6);g.lineTo(4,-8);g.stroke();
   ellipse(0,-24,2.2,2.2,'#ebc777');
   g.restore();
 }
 points.push({name:o.name,o,a:x,b:y,iconOnly:!zoomed||distanceTo(o)>6});
}
function visitArch110(){
 if(!archAvailable110()||!s.hp||s.embers.lane!==null)return;
 const {x,y,name}=archClue110;
 if(!closeTo(x,y)){navigateTo(x,y);return}
 cancelStep();
 let dialog=$('arch110');
 if(!dialog){
   dialog=document.createElement('dialog');dialog.id='arch110';
   dialog.setAttribute('aria-labelledby','archTitle110');
   document.body.append(dialog);
   const head=info(dialog,'','header');
   const title=info(head,name,'h2');title.id='archTitle110';
   const form=info(head,'','form');form.method='dialog';
   info(form,'Закрыть','button');
   info(dialog,'Колокол висит без языка. Кто-то выцарапал у двери две стрелы и оставил полосу медной пыли на камнях.','p');
   const quote=info(dialog,'«Медные отметки ведут к Старой арке. Другой вход выше, у Северной лестницы. Шлюз отпирается изнутри».','blockquote');
   quote.id='archClue110';
   info(dialog,'','section').id='archWard120';
   const routes=info(dialog,'','div');routes.className='archRoutes110';
   for(const [key,text] of [['west','По медным отметкам к Старой арке'],['north','К Северной лестнице']]){
     const b=regionButton(routes,text,()=>{dialog.close();navigateTo(...rainMap76.entries[key])},'huntGold');
     b.dataset.archRoute=key;
   }
 }
 renderWard120();
 if(!dialog.open)dialog.showModal();
}
