let lensAt=0,lensZone='',clashAt=-5000;
function followLens(next){
 const dt=clock-lensAt;
 if(zoomed&&!reduced&&dt>0&&dt<180&&lensZone===s.region&&camera.k===next.k&&Math.abs(camera.x-next.x)<70&&Math.abs(camera.y-next.y)<60){
   const f=Math.exp(-dt/62);
   next.x+=(camera.x-next.x)*f;next.y+=(camera.y-next.y)*f;
 }
 lensAt=clock;lensZone=s.region;return next;
}
function watchFeedback(old,v){
 const w=v.watch;
 if(!w)return;
 if(w.report!==old.watch?.report){streakNotice(w.report);sample(w.raid?'portal':'memory_fragment')}
 if(w.raid?.beat&&old.watch?.raid?.beat!==w.raid.beat)clashAt=performance.now();
}
function watchMenu(root,v){
 const w=v.watch,r=w.raid,box=info(root,'','section');
 const [rx,ry]=r.point||[0,0],outpost=rx||ry;
 info(box,(outpost?'Налёт на заставу':'Налёт на костёр')+' · '+r.wall+' прочности','strong');
 const bar=info(box,'','progress');bar.max=r.helped?18:12;bar.value=r.wall;
 info(box,'Белый волк сдерживает зверей. Перехвати их на подходе или укрепи частокол. За спасение +18 опыта, +4 припаса и +1 репутация. При отступлении −1 к славе региона.','p');
 for(const m of v.pack.filter(p=>r.ids.includes(p.id)&&p.hp)){
   regionButton(box,'Перехватить · '+m.name+' · '+m.hp,()=>{$('huntBook').close();navigateTo(m.x,m.y);if(target)target.track=m.id});
 }
 if(!closeTo(rx,ry))regionButton(box,outpost?'К заставе':'К костру',()=>trailTo(rx,ry),'huntGold');
 else if(!r.helped)regionButton(box,'Укрепить · 2 припаса',async()=>{
   if(await act({kind:'reinforce',serial:w.serial}))drawHuntBook();
 },'huntGold').disabled=v.village.supplies<2;
 else info(box,'Частокол укреплён','small');
}
function drawFlare(x,y){
 g.save();g.translate(x,y+(reduced?0:Math.sin(clock*.008)*2));g.fillStyle='#ffae52';g.strokeStyle='#7d2420';
 g.beginPath();g.moveTo(-6,-8);g.lineTo(0,0);g.lineTo(6,-8);g.lineTo(0,-5);g.closePath();g.fill();g.stroke();g.restore();
}
function watchWolf(){
 const r=s.watch?.raid;
 if(!r||s.hunts.run)return;
 const m=s.pack.find(p=>p.id===r.foe);
 const [a,b]=iso(...(r.point||[0,0]));
 const [x,y]=m?iso(m.x,m.y):[a-55,b+10];
 const u=(clock-clashAt)/580,k=reduced||u<0||u>=1?0:Math.sin(Math.PI*u);
 g.save();g.translate(a-30+(x-a+30)*k*.68,b+16+(y-b-16)*k*.68-9*k);g.scale(x>a-30?-1:1,1);
 ellipse(0,0,20,6,'#131d31aa');runBeast(10,55,1,k,true);g.restore();
 if(k){g.save();g.translate(x,y);clawFan(k);g.restore()}
 g.fillStyle='#270f18';g.fillRect(a-68,b-33,50,5);g.fillStyle=r.helped?'#7bffca':'#ffb056';g.fillRect(a-67,b-32,48*r.wall/(r.helped?18:12),3);
}
function bossHalo(size,alert){
 if(quality==='low')return;
 g.save();g.scale(1,.38);g.rotate(reduced?0:clock*.00085);
 g.strokeStyle=alert?'#ff8b38':'#ddd2ff99';g.lineWidth=2;
 for(let j=0;j<6;j++){g.rotate(Math.PI/3);g.beginPath();g.arc(0,0,size*.47,0,.81);g.stroke()}
 g.restore();
}
function valleyMist(night,rain){
 if(quality==='low')return;
 const t=reduced?0:clock/1000;
 const hot=['ash','under','forbidden'].includes(s.region);
 g.save();
 if(s.watch?.raid&&!s.hunts.run){
   const [u,v]=iso(...(s.watch.raid.point||[0,0]));
   const light=g.createRadialGradient(u-40,v,8,u-40,v,106);
   light.addColorStop(0,'#ffb44caa');light.addColorStop(1,'#fc392000');
   g.globalAlpha=.78+.18*Math.cos(t*6);g.fillStyle=light;g.fillRect(u-150,v-110,220,220);
 }
 g.translate(camera.x,camera.y);g.scale(1,.32);
 g.globalAlpha=.045+.07*night+(rain?.06:0);
 for(let i=0;i<5;i++){
   const x=(t*12+i*223)%1100-550,y=i%2?175+i*47:-150-i*66;
   g.drawImage(haloSheet(hot?'smoke':'mist',[[0,hot?'#ff9956':'#cffaff'],[1,'#a9d8fa00']]),x-206,y-206,412,412);
 }
 g.restore();
}
function waterfall(){
 if(s.region!=='cradle')return;
 g.save();g.translate(450,285);g.scale(landScale(),landScale());g.translate(-450,-285);
 const t=reduced?0:clock;
 const fall=g.createLinearGradient(0,421,0,464);
 fall.addColorStop(0,'#1db7be');fall.addColorStop(.58,'#defaffef');fall.addColorStop(1,'#86fcffc0');
 g.beginPath();g.moveTo(217,418);g.quadraticCurveTo(228,420,236,431);g.lineTo(232,466);g.lineTo(209,455);g.closePath();
 g.fillStyle=fall;g.fill();
 for(let i=0;i<14;i++){
   const p=(t*.0016+i*.618)%1,x=218+i*1.23-5*p,y=419+i*.72+p*31;
   g.strokeStyle=i%3?'#eaffffae':'#0197ac80';g.lineWidth=.85;g.beginPath();g.moveTo(x,y);g.lineTo(x-1,y+7);g.stroke();
   ellipse(210+i*1.6,454+i*.79-Math.sin(p*Math.PI)*4,2+p*2,1.9,'#defbffbd');
 }
 for(let i=0;i<3;i++){
   const f=(t*.0007+i/3)%1;
   g.globalAlpha=1-f;g.strokeStyle='#cfffff';g.beginPath();g.ellipse(220,462,12+f*17,4+f*6,.28,0,7);g.stroke();
 }
 g.restore();
}
let burstFX;
function riftLight(){
 const crystal=s.hunts?.run?.crystal;
 const colors={fire:'#ff8549',ice:'#86f8ff',storm:'#cc9eff'};
 if(crystal){
   const [x,y]=iso(crystal.x,crystal.y),pulse=reduced?0:Math.sin(clock*.006);
   g.save();g.translate(x,y);
   ellipse(0,0,13,5,'#182042aa');g.translate(0,-18+2*pulse);
   const color=colors[crystal.element];
   if(quality!=='low'){g.shadowColor=color;g.shadowBlur=10}
   g.fillStyle=color;g.strokeStyle='#fffee7';g.lineWidth=1;
   g.beginPath();g.moveTo(0,-14);g.lineTo(9,-2);g.lineTo(0,13);g.lineTo(-9,-2);g.closePath();g.fill();g.stroke();
   g.fillStyle='#ffffffad';g.beginPath();g.moveTo(-8,-2);g.lineTo(0,-13);g.lineTo(-2,3);g.fill();
   for(let i=0;i<crystal.hits;i++){g.strokeStyle='#442756';g.beginPath();g.moveTo(-7,-3+i*5);g.lineTo(0,i*5);g.lineTo(5,-6+i*5);g.stroke()}
   g.restore();
 }
 if(!burstFX||burstFX.zone!==s.region)return;
 const t=(clock-burstFX.at)/750;
 if(t<0||t>=1)return;
 const [x,y]=iso(burstFX.x,burstFX.y);
 g.save();g.strokeStyle=colors[burstFX.element];g.fillStyle=g.strokeStyle;g.globalAlpha=1-t;g.lineWidth=2;
 if(!reduced){
   for(let i=0;i<16;i++){
     const a=i*Math.PI/8,r=14+75*t;
     ellipse(x+r*Math.cos(a),y+.5*r*Math.sin(a)-25*Math.sin(t*3),2,3,g.strokeStyle);
   }
   g.beginPath();g.ellipse(x,y,95*t,48*t,0,0,7);g.stroke();
 }
 for(const [u,v,n] of burstFX.targets){
   const [a,b]=iso(u,v);
   g.beginPath();g.moveTo(x,y-15);g.lineTo((a+x)/2+7,(b+y)/2-25);g.lineTo(a,b-12);g.stroke();
   g.font='bold 15px system-ui';g.fillText('−'+n,a-9,b-40-18*t);
 }
 g.restore();
}
