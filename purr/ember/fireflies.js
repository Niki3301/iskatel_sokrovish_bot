// Permanent, non-consumable looks. No paid changes to player state or PvP.
const lanternPass='purr_firefly_pass';
const familiars=[
 ['purr_owl','Сова Иней','#86dafa','owl'],
 ['purr_bat','Крылан Уголёк','#ff8760','bat'],
 ['purr_moth','Мотылёк Мята','#67e9b3','moth']
];
const goldTrack=[
 ['amber','След янтаря','#ffc35b','trail'],['mist','Сова Дымка','#c9afff','owl'],
 ['frost','Искры инея','#9ef5ff','trail'],['veil','Мотылёк Шёлк','#ffc0df','moth'],
 ['leaf','Свет рощи','#83ffa7','trail'],['nightwing','Крылан Нокс','#9e96ff','bat'],
 ['rose','Звёздная пыль','#ff8eb9','trail'],['dawn','Сова Заря','#ffce60','owl']
];
// Preserve the original eight permanent unlocks and their IDs.
const passThemes=[['сакуры','#ff89b8'],['прилива','#50d3fc'],['лавы','#ff7244'],['рассвета','#ffc545'],['мха','#98df65'],['грозы','#b19aff'],['северной звезды','#d7faff']];
for(const [i,[name,tint]] of passThemes.entries()){
 for(const [j,[kind,label]] of [['trail','Пыль'],['bat','Крылан'],['trail','Кольца'],['moth','Мотылёк'],['trail','Лепестки'],['owl','Сова']].entries()){
   goldTrack.push(['glow_'+i+'_'+j,label+' '+name,tint,kind,j/2]);
 }
}
let passPage=0;
const wisp=['wisp','Светлячок','#caff74','moth'];
const fluff=['fluff','Шмель Пушок','#ffc139','bee'];
const lights=[...familiars,...goldTrack,wisp,fluff];
const awaitingSync=new Set();
let shopPage=0,lightTrial=null,trialEnd=0,spinPending=false;
const lightGear={pet:null,trail:null};
function confirmedGoods(rows){
 return new Set(rows.filter(p=>p?.productID&&!p.errorCode&&(!p.status||['success','paid'].includes(p.status))).map(p=>p.productID));
}
function unlocked(item){
 if(!s?.lantern)return false;
 if(item===fluff)return !!s.camp?.bonded;
 if(item===wisp)return s.lantern.claimed.includes(7);
 const i=goldTrack.indexOf(item);
 return i<0?ownedCases.has(item[0]):ownedCases.has(lanternPass)&&s.lantern.points>=s.rewards?.levels[i];
}
function slotFor(item){return item[3]==='trail'?'trail':'pet'}
function lightChoice(key){
 if(lightGear[key]===null){
   try{lightGear[key]=storage?.getItem('purr.light.'+key)||''}catch{lightGear[key]=''}
 }
 const item=lights.find(a=>a[0]===lightGear[key]&&slotFor(a)===key);
 return item&&unlocked(item)?item:null;
}
function wearLight(item){
 if(item===fluff)petIdle60=clock;
 lightTrial=null;
 if(unlocked(item)){
   const key=slotFor(item);
   lightGear[key]=lightChoice(key)===item?'':item[0];
   try{storage?.setItem('purr.light.'+key,lightGear[key])}catch{}
 }else{lightTrial=item;trialEnd=performance.now()+12000}
 $('boutique').close();dirty=true;
}
function lightIcon(ctx,item,t,rest=0){
 const [, ,color,kind]=item;
 const oval=(x,y,w,h,fill,rot=0)=>{
   ctx.fillStyle=fill;ctx.beginPath();ctx.ellipse(x,y,w,h,rot,0,Math.PI*2);ctx.fill();
 };
 const halo=ctx.createRadialGradient(0,0,1,0,0,24);
 halo.addColorStop(0,color+'bd');halo.addColorStop(1,color+'00');oval(0,0,24,24,halo);
 if(kind==='trail'){
   for(let i=0;i<5;i++){
     ctx.save();ctx.translate(i*7-14,Math.sin(i*1.6+t)*6);ctx.rotate(.78);
     ctx.fillStyle=i%2?'#fffbd9':color;if(item[4]===1){ctx.lineWidth=1.6;ctx.strokeStyle=color;ctx.beginPath();ctx.arc(0,0,3,0,7);ctx.stroke()}
     else if(item[4]===2)oval(0,0,4,2,color,t+i);
     else ctx.fillRect(-3,-3,6,6);
     ctx.restore();
   }
   return;
 }
 drawFamiliar(ctx,item,t,rest);
}
function fireflyArt(x,y,dir){
 if(clock>=trialEnd)lightTrial=null;
 const pick=k=>lightTrial&&slotFor(lightTrial)===k?lightTrial:lightChoice(k);
 const pet=s.village?.trip&&pick('pet')===fluff?null:pick('pet'),trail=pick('trail'),t=reduced?0:clock*.005;
 if(impact?.kind==='rescue'&&clock-impact.at<1350){
   const a=Math.max(0,clock-impact.at)/1350;
   g.save();g.translate(x,y-30);g.globalAlpha=Math.min(1,4*(1-a));
   g.strokeStyle='#ffed93';g.lineWidth=2;
   g.beginPath();g.arc(0,0,reduced?34:27+a*24,0,Math.PI*2);g.stroke();
   if(!reduced&&quality!=='low'){
     g.fillStyle='#fff9bb';
     for(let j=0;j<9;j++){g.rotate(Math.PI*2/9);g.fillRect(25+25*a,-2,3,4)}
   }
   g.translate(0,-39);lightIcon(g,fluff,t*2);g.restore();
   return;
 }
 if(!pet&&!trail)return;
 g.save();
 if(trail){
   for(let i=0;i<(quality==='low'?3:7);i++){
     const a=(i/7+t*.13)%1;
     g.globalAlpha=1-a;g.fillStyle=trail[2];
     const u=x-dir*(10+a*42),v=y-2-a*16+5*Math.sin(i*2+t);
     if(trail[4]===1){g.strokeStyle=trail[2];g.lineWidth=1.3;g.beginPath();g.arc(u,v,2+a*4,0,7);g.stroke()}
     else if(trail[4]===2){g.beginPath();g.ellipse(u,v,4,1.8,a*7+t,0,7);g.fill()}
     else{g.fillRect(u-3,v-1,6,2);g.fillRect(u-1,v-3,2,6)}
   }
   g.globalAlpha=1;
 }
 if(pet){
   const rest=restPet60(pet);
   const u=x-dir*37,v=y-48+36*rest;
   if(!petFollow||reduced||clock-petFollow.at>200||Math.hypot(u-petFollow.x,v-petFollow.y)>120)petFollow={x:u,y:v,at:clock};
   const f=1-Math.exp(-(clock-petFollow.at)/112);
   petFollow.x+=(u-petFollow.x)*f;petFollow.y+=(v-petFollow.y)*f;petFollow.at=clock;
   g.translate(petFollow.x,petFollow.y+Math.sin(t)*3*(1-rest));
   lightIcon(g,pet,t*2,rest);
 }
 g.restore();
}
function miniature(node,item){
 const canvas=document.createElement('canvas');canvas.width=canvas.height=112;
 const ctx=canvas.getContext('2d');ctx.translate(56,56);ctx.scale(2.25,2.25);
 canvas.lightItem=item;lightIcon(ctx,item,0);canvas.setAttribute('aria-hidden','true');node.append(canvas);
}
function sale(node,id){
 if(ownedCases.has(id))return;
 const product=caseCatalog.find(p=>p.id===id);
 if(awaitingSync.has(id)){info(node,"Проверь покупки внизу магазина","small");return}
 if(!product||!shopApi||practice){info(node,'Продажа пока недоступна','small');return}
 const btn=regionButton(node,'Купить · '+product.price,async()=>{
   if(caseBusy||shopBusy||ownedCases.has(id)||paused)return;
   caseBusy=true;btn.disabled=true;
   const status=$('vaultStatus');status.textContent='Подтверди покупку в Яндекс Играх';
   try{
     const purchase=await shopApi.purchase({id});
     if(!confirmedGoods([purchase]).has(id))throw Error();
     awaitingSync.add(id);
     const restored=confirmedGoods(await shopApi.getPurchases());
     if(!restored.has(id))throw Error();
     awaitingSync.delete(id);ownedCases=restored;status.textContent='Покупка подтверждена';sample('loot');
   }catch{status.textContent='Нет подтверждения. Если оплата прошла, нажми «Проверить покупки».'}
   finally{caseBusy=false;drawVault()}
 },'goldBtn');
}
function tryButton(node,item){
 const on=lightChoice(slotFor(item))===item;
 regionButton(node,unlocked(item)?on?'Снять':'Надеть':'Примерить · 12 с',()=>wearLight(item));
}
function specialShop(root){
 const tabs=$('marketTabs');tabs.replaceChildren();
 if(practice||!s.rewards)shopPage=0;
 tabs.hidden=practice||!s.rewards;
 ['Лавка','Спутники','Пропуск','Колесо'].forEach((label,i)=>{
   const b=regionButton(tabs,label,()=>{
     if(spinPending)return;
     shopPage=i;$('vaultStatus').textContent='';drawVault();$('boutique').scrollTop=0;
   });
   b.setAttribute('aria-pressed',String(i===shopPage));
 });
 $('rack').hidden=shopPage!==0;
 if(!shopPage)return false;
 if(shopPage===1){
   info(root,'Крылатые спутники','h3');
   info(root,'Летают рядом с героем. Не занимают место волчонка и не меняют силу.','small');
   for(const item of [...familiars,fluff,wisp]){
     const row=info(root,'','div');row.className='goods';miniature(row,item);
     const body=info(row,'','div');info(body,item[1],'strong');tryButton(body,item);
     if(item===fluff)info(body,unlocked(item)?'Друг с ночной охоты':'Бесплатно за две тени на охоте','small');
     else if(item!==wisp)sale(body,item[0]);
     else if(!unlocked(item))info(body,'Бесплатно за 8-й уровень пропуска','small');
   }
 }else if(shopPage===2)passPanel(root);
 else wheelPanel(root);
 return true;
}
function passPanel(root){
 const {points,claimed}=s.lantern,{levels,free}=s.rewards;
 const paid=ownedCases.has(lanternPass);
 const head=info(root,'','div');head.className='passSky';
 info(head,'Тропа огней','h3');info(head,'Уровень '+levels.filter(n=>points>=n).length+' из '+levels.length+' · '+points+' / '+levels.at(-1)+' огней','strong');
 const meter=info(head,'','progress');meter.max=levels.at(-1);meter.value=points;
 info(head,'+20 за задание дня, +10 за сундук рассвета, +5 за колесо и за победу или пощаду. Ещё по 3 за волну разлома и дела поселения.','small');
 info(head,paid?'Премиум открыт навсегда':'Без срока. Премиум откроет все пройденные уровни. Только украшения.','small');
 sale(head,lanternPass);
 const pages=info(root,'','div');pages.className='trackPages';
 for(let i=0;i<levels.length;i+=10){
   regionButton(pages,(i+1)+'–'+Math.min(levels.length,i+10),()=>{passPage=i;drawVault()}).disabled=passPage===i;
 }
 const grid=info(root,'','div');grid.className='passGrid';
 for(const name of ['Огни','Бесплатно','Премиум'])info(grid,name,'strong');
 levels.forEach((v,i)=>{
   if(i<passPage||i>=passPage+10)return;
   const ready=points>=v;
   info(grid,String(v),'b').className=ready?'lit':'';
   const gift=info(grid,'','div');info(gift,free[i],'small');
   if(claimed.includes(i))info(gift,'Получено','span').className='lit';
   else if(ready)regionButton(gift,'Забрать',()=>act({kind:'lantern_claim',tier:i}),'goldBtn');
   else info(gift,'Ещё '+(v-points),'small');
   const look=info(grid,'','div');miniature(look,goldTrack[i]);info(look,goldTrack[i][1],'small');tryButton(look,goldTrack[i]);
 });
}
function wheelPanel(root){
 const {wheel}=s.rewards,day=s.daily.day,done=s.lantern.spin_day===day;
 const box=info(root,'','div');box.className='wheelRoom';info(box,'Колесо светлячков','h3');
 const disc=info(box,'','div');disc.className='wheel';
 wheel.forEach((name,i)=>{
   const cell=info(disc,name,'span');cell.style.transform='rotate('+60*i+'deg) translateY(-73px) rotate('+(-60*i)+'deg)';
 });
 if(done){
   disc.style.transform='rotate('+(-60*s.lantern.slot)+'deg)';
   for(const cell of disc.children)cell.style.transform+=' rotate('+(60*s.lantern.slot)+'deg)';
   if(spinPending&&!reduced)disc.animate([{transform:'rotate(0)'},{transform:'rotate('+(1080-60*s.lantern.slot)+'deg)'}],{duration:1350,easing:'cubic-bezier(.15,.55,.18,1)'});
   info(box,'Выпало '+wheel[s.lantern.slot],'strong');info(box,'Следующее вращение в 03:00 МСК','small');
 }else regionButton(box,'Крутить бесплатно',async()=>{
   if(busy||spinPending)return;
   spinPending=true;
   try{if(await act({kind:'wheel',day}))sample('loot')}
   finally{spinPending=false}
 },'goldBtn');
 info(box,'Один бесплатный поворот в день. У каждого из шести секторов шанс 1 из 6.','small');
}
