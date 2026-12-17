// Wild tracking is opt-in. The server caps assist damage at the mercy threshold.
let lethal58=false,tracker54=null,chainAt54=0,chainKey54='';
const rangeTraits={ambush:'Засада',howl:'Зов стаи',ram:'Таран',rip:'Пробой брони',drain:'Кража энергии',burn:'Ожог',shell:'Панцирь до оглушения',bloom:'Вампиризм',surge:'Ярость при ранении'};
function stop54(msg){
 if(!tracker54)return;
 if(target?.scout){target=null;routeState()}
 tracker54=null;lethal58=false;
 if(msg)streakNotice(msg);
 rangeHUD();
}
function rangeHUD(){
 if(!s?.honors?.camps)return;
 const count=s.hunts.chain?.count||0;
 if(chainKey54!==s.hunts.chain?.at){
   chainKey54=s.hunts.chain?.at;
   chainAt54=performance.now()+Math.min(8000,Math.max(0,(chainKey54||0)*1000+8000-Date.now()));
   if([10,30,50,100].includes(count)&&chainAt54>performance.now())streakNotice('Серия ×'+count+' · +8 энергии');
 }
 const button=$('huntOpen');
 button.classList.toggle('scouting',!!tracker54);
 const txt=count>=2&&performance.now()<chainAt54?'×'+count:'';
 if(button.dataset.chain!==txt)button.dataset.chain=txt;
}
function start54(full=false){
 lethal58=full===true;
 $('huntBook').close();tab('play');releaseKeys();target=null;
 tracker54=s.region;rangeHUD();streakNotice('Выслеживание · нажми «Охота», чтобы остановиться');
}
function rangeBook(body,v){
 const card=info(body,'','section');card.className='ranges54';
 const h=v.hunts,tracks=h.tracks||[],found=h.caches?.[v.region]||[];
 info(card,'Дальние угодья · '+tracks.length+' / 20','strong');
 if(v.hp&&v.first_night!=='danger'&&!v.bell.battle){
   regionButton(card,'Автопоиск и бой',start54,'huntGold');
   if(!v.watch?.raid&&v.hp>30){
     regionButton(card,'Автоохота до победы',()=>start54(true),'full58');
     info(card,'Этот режим убивает обычных зверей и ищет следующего. Касание останавливает охоту.','small');
   }
   info(card,'Остановка при 30 HP, у вожака и перед выбором судьбы зверя. Вручную двигайся, чтобы прервать поиск.','small');
 }
 guide58(card);
 info(card,'За новый след +3 пыли. Серия до 8 с между ударами. На ×10, ×30, ×50 и ×100 прибавляется по 2 к урону. Рекорд ×'+(h.stats.chain||0),'p');
 if(['spare','kill'].includes(v.first_night))info(card,'Бирка тени · +2 к урону по диким зверям','small');
 const list=info(card,'','div');list.className='routes54';
 v.honors.camps.forEach(([name,x,y],i)=>{
   const n=tracks.filter(id=>Math.floor(id/5)===i).length;
   regionButton(list,name+' · '+n+'/5',()=>{$('huntBook').close();navigateTo(x,y)});
 });
 const book=info(card,'','details');info(book,'Бестиарий и тайники · '+found.length+'/4','summary');
 v.honors.beasts.forEach(([name,art,hp,trait],i)=>{
   if(i%5===0)info(book,v.honors.camps[Math.floor(i/5)][0],'h4');
   const row=info(book,'','div');row.className='beast54';row.append(tile(art,true));
   info(row,(tracks.includes(i)?'✓ ':'')+name+' · '+rangeTraits[trait],'span');
 });
 v.frontier.caches.forEach(([x,y],i)=>{
   if(!found.includes(i))regionButton(book,'Тайник '+(i+1)+' · '+x+', '+y,()=>{$('huntBook').close();navigateTo(x,y)});
 });
}
document.addEventListener('pointerdown',e=>{
 if(tracker54)stop54();
},true);
document.addEventListener('keydown',()=>stop54(),true);
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop54()});
setInterval(()=>{
 if(!s?.honors?.camps)return;
 rangeHUD();
 if(!tracker54)return;
 if(s.first_night==='danger'||lethal58&&s.watch?.raid||s.region!==tracker54||s.hunts.run||paused||s.echo||s.moon||s.bell.battle||s.embers.lane!==null||$('play').hidden||document.querySelector('dialog[open]'))return stop54();
 if(s.hp<=30)return stop54('Мало здоровья · отступи к костру');
 if(busy||walk||driving||keys.size||performance.now()<combatReady)return;
 const m=!packSafe(s)&&nearestWild();
 if(m){
   if(m.elite||m.opener||!lethal58&&m.hp*2<=m.max)return stop54(m.elite?'Вожак · прими бой вручную':'Реши судьбу зверя');
   wildAction(m,lethal58?'auto':'assist');return;
 }
 if(target)return;
 const next=s.pack.filter(p=>p.hp&&!p.opener&&!p.elite&&!concealed58(p)&&(lethal58||p.hp*2>p.max)&&(!p.trait||p.trait!=='ambush'||p.revealed))
   .sort((a,b)=>distanceTo(a)-distanceTo(b))[0];
 if(!next)return stop54('След потерян');
 target={x:next.x,y:next.y,track:next.id,scout:true};follow();
},170);
function rangeTerrain(ctx){
 if(!s.honors?.camps)return;
 ctx.save();
 for(let i=0;i<650;i++){
   const x=(i*167%421)/10-21,y=(i*91%419)/10-21;
   if(Math.max(Math.abs(x),Math.abs(y))<12)continue;
   const [u,v]=iso(x,y);
   sprite(ctx,'scenery',[6,12,13,14][i%4],u,v,12+i%15);
 }
 s.honors.camps.forEach(([name,x,y],i)=>{
   const [a,b]=iso(x,y);
   ctx.save();ctx.translate(a,b);ctx.scale(1,.52);
   const tint=['#357c38','#cc6b27','#1296c4','#8941ae'][i];
   const glow=ctx.createRadialGradient(0,0,30,0,0,240);
   glow.addColorStop(0,tint+'99');glow.addColorStop(1,tint+'00');
   ctx.fillStyle=glow;ctx.fillRect(-240,-240,480,480);
   ctx.strokeStyle='#ffde9a88';ctx.lineWidth=2;ctx.setLineDash([12,7]);ctx.beginPath();ctx.arc(0,0,88,0,7);ctx.stroke();ctx.restore();
   for(let j=0;j<7;j++)sprite(ctx,'scenery',[14,11,6,10][i],a+Math.cos(j)*92,b+Math.sin(j)*48,24+j*2);
 });
 ctx.restore();
}
function rangeMarkers(){
 if(!s.honors?.camps)return;
 const found=s.hunts.caches?.[s.region]||[];
 g.save();
 for(const [i,[x,y]] of s.frontier.caches.entries()){
   if(found.includes(i))continue;
   const [u,v]=iso(x,y);sprite(g,'gilded',i,u,v,zoomed?46:86);
 }
 g.restore();
}
function rangeAtlas(){
 if(zoomed||!s.honors?.camps)return;
 const scale=Math.min(4.5,c.width/c.clientWidth/camera.k);
 g.save();g.textAlign='center';g.textBaseline='middle';g.font='bold 11px system-ui';
 if(camera.k*c.clientWidth/c.width>.18)for(const [i,[name,x,y]] of s.honors.camps.entries()){
   const [a,b]=iso(x,y),w=g.measureText(name).width+18;
   g.save();g.translate(a,b-14*scale);g.scale(scale,scale);
   g.beginPath();g.roundRect(-w/2,-10,w,20,7);
   g.fillStyle='#0b1c28ed';g.fill();g.strokeStyle=['#a5e199','#f2a270','#6ddfe7','#d6aeff'][i];g.lineWidth=1;g.stroke();
   g.fillStyle='#fff4d2';g.fillText(name,0,0);g.restore();
   points.push({o:{x,y},a,b,rect:[a-w/2*scale,b-24*scale,a+w/2*scale,b-4*scale]});
 }
 const [a,b]=iso(visual.x,visual.y);
 g.strokeStyle='#ffdc76';g.lineWidth=2*scale;g.beginPath();g.arc(a,b-15,7*scale,0,7);g.stroke();
 g.restore();
}
