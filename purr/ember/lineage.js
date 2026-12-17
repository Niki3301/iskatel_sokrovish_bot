const branches55=[["Хищник", "Побеждай диких зверей", "claw", "Первый удар", "по невредимой цели"], ["Страж", "Блокируй удары стаи", "renew", "Заслон", "при блоке"], ["Тень", "Уворачивайся или хитри", "shadow", "Тихий шаг", "по оглушённой цели"], ["Мистик", "Собирай воспоминания и побеждай во снах", "mystic", "Лунный свет", "в разломе и прорыве"], ["Следопыт", "Исследуй земли и находи следы", "tracker", "Дальний след", "за границей дозора"], ["Алхимик", "Собирай травы и вари зелья", "alchemy", "Живица", "при здоровье до 50"], ["Мастер", "Создавай вещи и наноси руны", "artisan", "Механизм", "при атаке вихрем"], ["Зверь", "Охоться и осваивай третий удар", "beast", "Рёв", "на третьем ударе"], ["Повелитель", "Помогай жителям и щади зверей", "lord", "Верность", "рядом с Дымком или Пушком"], ["Аномалия", "Изучай осколки прошлой жизни", "anomaly", "Разрыв", "против вожака"]];
const pairs55=[[0, 1, "Багряный бастион"], [2, 4, "Сумеречный дозор"], [3, 5, "Звёздный лекарь"], [6, 7, "Сердце машины"], [8, 9, "Венец затмения"]];
const needs55=[[], [0], [0], [1], [2], [3], [4], [5], [6], [7, 8]];
const names55=["Искра", "Натиск", "Стойкость", "Прилив", "Отзвук", "Пульс", "Сбор", "Порыв", "Оберег", "Пробуждение"];
const effects55=["Урон +1", "Урон +2", "Лечение 1", "Энергия +2", "Урон +3", "Лечение 2", "Пыль за победу +1", "Урон +4", "Энергия +3", "Урон +5 и лечение 2"];
const formNames=branches55.map(p=>p[0]).concat(pairs55.map(p=>p[2]));
const glows55=['#ff8349','#98d5ff','#b382ff','#78f7ff','#b7ed76','#61f7cc','#ffc978','#ff995e','#ffdfa0','#d3a6ff','#ffa578','#8aebdb','#bfabff','#ffc574','#f6a0fa'];
let branch55=null,lastPortrait55=-1;
function usingForm(){
 return s?.archive?.growth?.active>=0&&!wearsNight()&&!activePalette()&&!!hdAsset('forms');
}
function formSprite(ctx,size,slot,id){
 if(id===undefined){
  if(!usingForm())return false;
  id=s.archive.growth.active;
 }
 if(id<0)return false;
 const src=hdAsset('forms');if(!src)return false;
 const step=!reduced&&slot>=4&&slot<12;
 const pace=[18,14,22,17,21,16,15,20,16,19,16,21,17,18,19][id];
 const phase=reduced?0:clock*(step?pace:3.6)*.001+id;
 const breath=Math.sin(phase),stride=step?Math.cos(phase)*.045:0;
 ctx.save();
 ctx.scale(size,size);
 ctx.fillStyle=glows55[id];ctx.globalAlpha*=.25;
 ctx.beginPath();ctx.ellipse(0,-.045,.39+.03*breath,.071,0,0,2*Math.PI);ctx.fill();
 ctx.restore();
 ctx.save();ctx.scale(size,size);
 ctx.translate(0,-.94-(step?.034*Math.abs(breath):.013*breath));
 const x=id%5*230,y=Math.floor(id/5)*230,hip=.77+(step?.034*Math.abs(breath):.013*breath);
 ctx.drawImage(src,x,y,230,177,-.5,0,1,hip);
 for(let j=0;j<2;j++){
  ctx.save();ctx.translate(-.5+.5*j,hip-.003);
  ctx.transform(1,0,(j?1:-1)*stride*4,1,0,0);
  ctx.drawImage(src,x+115*j,y+177,115,53,0,0,.5,.23-Math.max(0,(j?1:-1)*stride));
  ctx.restore();
 }
 ctx.restore();return true;
}
function paintGrowth(){
 const canvas=$('growthArt');
 if(!canvas||!$('archive').open||clock-lastPortrait55<45)return;
 lastPortrait55=clock;
 const ctx=canvas.getContext('2d'),id=+canvas.dataset.form;
 ctx.clearRect(0,0,256,256);ctx.save();ctx.translate(128,223);
 if(!formSprite(ctx,225,0,id))hdCat(ctx,205,0,false)||sheet('hero')&&sprite(ctx,'hero',0,0,0,205);
 ctx.restore();
}
function growthCard(root,id){
 const t=s.archive.traits,a=s.archive.growth,box=info(root,'','div');
 box.className='growthCard';box.style.setProperty('--glow',glows55[id]||'#ffcb79');
 const c=info(box,'','canvas');c.width=c.height=256;c.id='growthArt';c.dataset.form=id;
 const col=info(box,'','div');
 info(col,formNames[id]||evolution(s).name,'h2');
 info(col,'Мощь '+t.might+' · Ур. '+(1+Math.floor(s.xp/30)),'b');
 info(col,'Очки талантов '+(a.total-s.bell.tree.nodes.length)+' / '+a.total,'small');
 return col;
}
function powerUI(root){
 const b=s.bell,gain=Math.floor(b.bank/3600),col=growthCard(root,s.archive.growth.active);
 regionButton(col,'Эволюция',()=>{archivePage=5;archiveUI()},'amber');
 const box=info(root,'','div');box.className='night55';
 info(box,'Ночной сбор · '+Math.floor(b.seconds/3600)+' ч '+Math.floor(b.seconds/60%60)+' мин','b');
 const bar=info(box,'','progress');bar.max=28800;bar.value=b.seconds;
 info(box,'После 2 минут вне игры · до 8 ч · '+s.archive.traits.rate+' пыли/ч','small');
 if(gain)regionButton(box,'Забрать '+gain+' пыли',()=>sendBell('claim'),'amber');
}
function growthUI(root){
 const a=s.archive.growth,nodes=s.bell.tree.nodes;
 if(branch55===null)branch55=a.active>=0?a.active:Math.max(0,a.scores.findIndex(n=>n>=3));
 const i=branch55,col=growthCard(root,i),available=a.forms.includes(i);
 const sel=info(root,'','select');sel.id='branch55';sel.ariaLabel='Предпросмотр пути';
 formNames.forEach((v,j)=>sel.add(new Option(v+(j>=10?' · гибрид': ' · '+nodes.filter(n=>Math.floor(n/10)===j).length+'/10'),j)));
 sel.value=i;sel.onchange=()=>{branch55=+sel.value;archiveUI()};
 if(available)regionButton(col,a.active===i?'Снять облик':'Надеть',()=>sendBell('skin',{id:a.active===i?-1:i}),'amber');
 else info(col,'Предпросмотр','small');
 if(wearsNight()||activePalette())info(root,'Выбранный в магазине костюм скрывает облик на карте.','small');
 const pair=pairs55.findIndex(([l,r],n)=>i===l||i===r||i===10+n),[l,r,title]=pairs55[pair];
 if(i<10){
  const [,hint,,name,condition]=branches55[i],ready=a.scores[i]>=3;
  info(root,ready?name+' · '+nodes.filter(n=>Math.floor(n/10)===i).length+'/10':hint+' · '+a.scores[i]+'/3','h3');
  const perk=['Крит +1%','Броня +1','Интервал −8 мс','Сила +1','Поиск +3','Лечение +1','Крит. урон +4%','Здоровье +5','Сила +1 с Дымком, иначе +1 за два узла','Сила +1 за два узла, вихрь с третьего'][i];
  info(root,'Сны · '+perk+'. В стае бонусы действуют '+condition+'.','small');
  const grid=info(root,'','div');grid.className='talents55';
  names55.forEach((label,j)=>{
   const key=i*10+j,known=nodes.includes(key),needs=needs55[j].filter(n=>!nodes.includes(i*10+n));
   const btn=regionButton(grid,(known?'✓ ':'')+label,()=>sendBell('talent',{id:key}),known?'learned55':'');
   info(btn,effects55[j],'small');
   if(needs.length)info(btn,'После «'+needs.map(n=>names55[n]).join('» и «')+'»','small');
   btn.disabled=known||!ready||nodes.length>=a.total||!!needs.length;
  });
 }
 info(root,title+' · '+['Броня +3','Интервал −40 мс','Лечение +3','Крит. урон +20%','Сила +5'][pair]+' в снах','h3');
 for(const j of [l,r])regionButton(root,formNames[j]+' '+Math.min(3,nodes.filter(n=>Math.floor(n/10)===j).length)+'/3',()=>{branch55=j;archiveUI()});
 info(root,'Рост героя · '+(evolution(s).stage+1)+'/6. Ступени открываются на уровнях 2, 5, 10, 25 и 50. Для последних двух пройди 1 и 3 испытания эволюции.','small');
 info(root,'+1 очко за уровень, +2 за испытание эволюции. Максимум 30. Сброс вернёт очки и снимет облик.','small');
 if(nodes.length){
  const reset=regionButton(root,'Сбросить таланты',()=>{reset.textContent='Подтвердить сброс';reset.onclick=()=>sendBell('reset_tree')});
 }
}
