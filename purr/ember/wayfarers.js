// Asset coordinates are the painted bounds, not a uniform crop.
const nature581='landscape581',goods581='journey581';
const sites581={
 sky:['Звёздный дождь',goods581,15,51,'Собери светящиеся осколки, пока не сменился ветер.',[['collect','Собрать · +6 пыли и 12 опыта']]],
 merchant:['Караван',goods581,0,76,'«Мы переправляемся через реку до смены ветра. Что возьмёшь в дорогу?»',[['buy','Купить 3 припаса · 6 монет'],['sell','Продать 3 припаса · +5 монет']]],
 visitor:['Странница',goods581,1,55,'«Ночью у перевала я потеряла сумку. Слышишь? Там до сих пор кто-то скребётся…»',[['help','Поделиться · −1 припас, +1 репутация и 14 опыта'],['listen','Выслушать · +6 опыта']]],
 crate:['Ящик',goods581,4,30,'Доски поддались. Внутри что-то звенит.',[['smash','Разбить · +4 монеты и припас']]],
 barrel:['Бочка',goods581,5,33,'На крышке клеймо торговцев с перевала.',[['smash','Разбить · +2 припаса']]],
 inn:['Таверна «Усы»',nature581,9,83,'У печки нашлось одно свободное место. Суп вернёт до 35 здоровья и 30 энергии.',[['meal','Заказать суп · 4 монеты']],12],
 smith:['Кузница',nature581,10,78,'«Видишь блёстки в старых застёжках? Это лунная пыль. Я могу её извлечь».',[['temper','Переплавить · −3 припаса, +8 пыли']],13],
 den:['Логово',goods581,2,80,'Под землёй гулко стучат когти. Хозяин выйдет к тебе. Победи его или пощади, чтобы получить 3 припаса.',[['wake','Вызвать хозяина']]],
 cave:['Тайная пещера',nature581,15,86,'За корнями спрятан старый маяк. Твоего огня хватит на один путь. Выбор сохранится для этого региона.',[['light','Зажечь маяк · −2 припаса, +18 пыли и 24 опыта'],['search','Обыскать нишу · +15 монет и 8 пыли']]],
 hamlet:['Забытый посёлок',nature581,14,86,'За дверью висит детский плащ. Рядом обугленная табличка с надписью «Мы вернёмся». Выбор останется в этом регионе.',[['restore','Отстроить дома · −4 припаса, +3 репутации и 30 опыта'],['search','Забрать кошель · +20 монет и 5 пыли']]]
};
function stamp581(ctx,id,i,x,y,w,anchor=.89){
 const img=sheet(id);if(!img)return false;
 const a=i%4,b=i>>2,ys=id===nature581?[0,312,579,897,1231]:[0,315,620,938,1254];
 const xs=id===nature581?[0,313,625,940,1254]:[0,314,629,943,1254];
 const h=w*(ys[b+1]-ys[b])/314;
 ctx.drawImage(img,xs[a]+2,ys[b]+2,xs[a+1]-xs[a]-4,ys[b+1]-ys[b]-4,x-w*.5,y-h*anchor,w,h);
 return true;
}
function icon581(id,i,w,klass='token581'){
 const canvas=document.createElement('canvas');canvas.width=canvas.height=w*2;canvas.className=klass;
 canvas.setAttribute('aria-hidden','true');
 const draw=()=>stamp581(canvas.getContext('2d'),id,i,w,w,1.83*w,.5);
 if(!draw()){
  const img=art.get(id);
  img?.addEventListener('load',draw,{once:true});
 }
 return canvas;
}
function gear581(slot){return icon581(goods581,({weapon:8,armor:9,accessory:10})[slot]??6,42)}
const siteLabel581=(key,v)=>key==='sky'?v.journey.title:key==='hamlet'&&v.village.rebuilt?.includes(v.region)?'Возрождённый посёлок':sites581[key][0];
let selected581='',loot581=null,visiting581=false;
function openSite581(key){
 if(!s?.journey||s.hunts.run||!s.hp||s.first_night==='danger'||s.echo||s.moon||s.embers.lane!==null||s.bell.battle)return;
 selected581=key;fieldMenu('Тропы');
}
function clocks581(){
 const counter=$('time581');
 if(!counter||!$('huntBook').open||!s?.journey)return;
 const left=Math.max(0,Math.ceil(s.journey.end-now58()));
 counter.textContent=left?Math.floor(left/60)+':'+String(left%60).padStart(2,'0'):'Смена событий';
 if(!left){
   for(const btn of document.querySelectorAll('#journey581 button[data-act]'))btn.disabled=true;
   const refresh=$('refresh581');if(refresh)refresh.hidden=false;
 }
}
setInterval(clocks581,500);
function journeyBook581(root,v){
 const w=v.journey;
 if(!w||v.hunts.run||!v.hp||v.first_night==='danger'||v.bell.battle){regionButton(root,'Назад к охоте',()=>fieldMenu('Охота'));return}
 const box=info(root,'','section');box.id='journey581';
 const ribbon=info(box,'','div');ribbon.className='ribbon581';
 info(ribbon,w.dark?'Ночной дозор':'Дневной путь','strong');
 const counter=info(ribbon,'','time');counter.id='time581';counter.title='До смены встреч';
 const reset=regionButton(box,'Показать новые встречи',async()=>{
   if(!busy&&await act({kind:'prowl'}))openSite581('');
 });reset.id='refresh581';reset.hidden=true;
 info(box,v.coins+' монет   ·   '+v.village.supplies+' припасов   ·   '+v.bell.dust+' пыли','small');
 const key=selected581;
 if(!w.places[key]){
   info(box,'Выбери место. Кот сам найдёт дорогу. Новые встречи появляются каждые 6 минут.','p');
   const landmark=site61(v.region);
   if(landmark){
     const dist=Math.abs(v.x-landmark.x)+Math.abs(v.y-landmark.y);
     const route=regionButton(box,landmark.name+' · '+(dist<=1?'рядом':dist+' кл.'),()=>trailTo(landmark.x,landmark.y),'road581');
     route.dataset.landmark=v.region;
     route.setAttribute('aria-label','Ориентир: '+landmark.name+' · проложить путь');
   }
   const grid=info(box,'','div');grid.className='grid581';
   for(const [id,[name,atlas,num]] of Object.entries(sites581)){
     const xy=w.places[id];if(!xy)continue;
     const seen=w.done.includes(id),dist=Math.abs(v.x-xy[0])+Math.abs(v.y-xy[1]);
     const btn=regionButton(grid,'',()=>openSite581(id));
     btn.dataset.site=id;
     btn.append(icon581(atlas,num,60));
     const line=info(btn,'','span');
     info(line,siteLabel581(id,v),'b');info(line,seen?'✓ Готово':dist<=1?'Рядом':dist+' кл.','small');
     if(seen)btn.className='seen581';
   }
 }else{
   const [x,y]=w.places[key],near=closeTo(x,y),done=w.done.includes(key);
   const [,atlas,i,,description,actions,interior]=sites581[key];
   const header=info(box,'','div');header.className='header581';
   regionButton(header,'‹ Тропы',()=>openSite581(''));
   info(header,siteLabel581(key,v),'h3');
   const inside=near&&interior!==undefined;
   const image=icon581(inside?goods581:atlas,inside?interior:key==='hamlet'&&v.village.rebuilt?.includes(v.region)?8:i,226,'art581');
   box.append(image);
   if(key==='visitor'||key==='merchant')image.classList.add('speaking581');
   const last=done&&v.chronicle?.slice().reverse().find(e=>e.kind==='journey'&&e.region===v.region&&e.conditions?.site===key);
   info(box,done?last?.text||'Здесь уже побывали.':description,'p');
   if(!done&&!near){
     regionButton(box,'Проложить путь · '+x+', '+y,()=>trailTo(x,y),'huntGold').dataset.go=key;
   }else if(!done){
     const fees={buy:[6,0],sell:[0,3],help:[0,1],restore:[0,4],temper:[0,3],light:[0,2],meal:[4,0]};
     for(const [op,label] of actions){
       const [coins,stock]=fees[op]||[0,0];
       const btn=regionButton(box,label,async()=>{
         if(busy||visiting581)return;
         visiting581=true;
         try{
           const ok=await act({kind:'journey',site:key,op,cycle:w.cycle,region:v.region});
           if(!ok){
             if($('huntBook').open)info(box,'Встреча недоступна. Проверь припасы и время. Для логова нужен свободный зверь рядом с тропой.','small');
             return;
           }
           if(key==='den'||op==='smash'){
             $('huntBook').close();streakNotice(s.events.at(-1));
           }else if($('huntBook').open)drawHuntBook();
         }finally{visiting581=false}
       },'huntGold');
       btn.dataset.act=op;
       btn.disabled=v.coins<coins||v.village.supplies<stock||op==='meal'&&v.hp>=100&&v.energy>=100;
     }
   }
 }
 clocks581();
}
function worldSites581(objects){
 if(!s.journey||s.hunts.run||s.echo||s.moon||s.first_night==='danger'||s.embers.lane!==null)return;
 for(const [site,[x,y]] of Object.entries(s.journey.places)){
   if(s.journey.done.includes(site)&&!['hamlet','cave','inn','smith','den'].includes(site))continue;
   objects.push({x,y,site,name:siteLabel581(site,s)});
 }
}
function drawSite581(o,x,y){
 const [,id,num,size]=sites581[o.site],done=s.journey.done.includes(o.site);
 const near=distanceTo(o)<=1,repaired=o.site==='hamlet'&&s.village.rebuilt?.includes(s.region);
 if(Math.abs(x-camera.x)>c.width/2/camera.k+100||Math.abs(y-camera.y)>c.height/2/camera.k+110)return;
 g.save();
 const [a,b]=iso(visual.x,visual.y);
 if(y>=b&&y-b<size*.92&&Math.abs(a-x)<size*.57)g.globalAlpha=.37;
 const wave=reduced?0:Math.sin(clock*.003+x);
 contact(g,x,y,size);
 const lift=o.site==='sky'?8+wave*3:o.site==='visitor'?1+wave:0;
 if(!stamp581(g,id,repaired?8:num,x,y-lift,size))sprite(g,'scenery',o.site==='crate'?5:8,x,y,size);
 if(!done){
   const gold=o.site==='sky'?'#d7adff':'#ffce61';
   const gy=y-size*.93-5+wave*2;
   g.fillStyle=gold;g.strokeStyle='#4b2d26';g.lineWidth=1.1;
   g.beginPath();g.moveTo(x,gy-5);g.lineTo(x+4,gy);g.lineTo(x,gy+5);g.lineTo(x-4,gy);g.closePath();g.fill();g.stroke();
 }
 g.restore();
 if((!zoomed||near)&&!done)points.push({o,name:o.name,a:x,b:y});
 else points.push({o,a:x,b:y,iconOnly:true});
}
function journeyResult581(a,old,v){
 if(a.kind!=='journey')return;
 const [x,y]=old.journey.places[a.site];
 loot581={x,y,at:performance.now(),broken:a.op==='smash',zone:v.region};
 sample(a.op==='smash'?'attack':'loot',.115);
}
function scatter581(){
 if(!loot581||loot581.zone!==s.region||reduced)return;
 const t=(clock-loot581.at)/910;if(t<0||t>=1)return;
 const [x,y]=iso(loot581.x,loot581.y);
 g.save();g.globalAlpha=Math.min(1,(1-t)*3);
 if(loot581.broken)for(let i=0;i<11;i++){
   g.save();g.translate(x+t*38*Math.cos(i*4),y-92*t*(1-t)+t*18*Math.sin(i*4));g.rotate(i+t*10);
   g.fillStyle=i%2?'#773922':'#e3ac63';g.fillRect(-3,-1,7,3);g.restore();
 }
 stamp581(g,goods581,6,x,y-46*t,32);
 g.restore();
}
