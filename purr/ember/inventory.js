// The same loot bonuses used by server.py: accessories add damage, and set
// thresholds are applied once, not once per set. Base gear is unchanged here.
const lootSlots62={weapon:'Оружие',armor:'Броня',accessory:'Аксессуары'};
const lootTier62=['Обычный','Необычный','Редкий','Эпический','Легендарный','Мифический'];
let lootFilter62='all',lootInspect62='',lootStamp62='',merchantStamp62='';
function lootTotals62(items){
 const sets=new Map();
 let attack=0,armor=0;
 for(const i of items){
   if(i.slot==='armor')armor+=i.bonus;else attack+=i.bonus;
   if(i.set&&!i.tactical78)sets.set(i.set,(sets.get(i.set)||0)+1);
 }
 if([...sets.values()].some(n=>n>=2))attack+=4;
 if([...sets.values()].some(n=>n>=3))armor+=5;
 return {attack,armor,sets};
}
function signed62(n){return n>0?'+'+n:String(n)}
function renderLoot62(restore){
 const items=s.loot||[],equipped=s.equipped_loot||{},canSell=s.region==='city'&&Math.abs(s.x-2)+Math.abs(s.y-1)<=1;
 if(!items.some(i=>i.id===lootInspect62))lootInspect62='';
 const stamp=JSON.stringify([items,equipped,canSell,lootFilter62,lootInspect62]);
 if(stamp===lootStamp62)return;
 lootStamp62=stamp;
 let pane=$('lootPanel');
 if(!pane){pane=document.createElement('details');pane.id='lootPanel';pane.open=true;$('bag').after(pane)}
 const focus=restore||pane.contains(document.activeElement)&&document.activeElement.dataset.focus;
 pane.replaceChildren();
 info(pane,'Добыча · '+items.length+'/100','summary');
 const current=items.filter(i=>equipped[i.slot]===i.id),stats=lootTotals62(current);
 if(current.length){
   info(pane,'Бонус от добычи: +'+stats.attack+' урона / +'+stats.armor+' защиты','small').className='lootOverview62';
   for(const [name,n] of stats.sets)info(pane,'Комплект «'+name+'» · '+n+'/3','small').className='lootOverview62';
 }
 const filters=info(pane,'','div');filters.className='lootFilters62';filters.setAttribute('role','group');filters.setAttribute('aria-label','Фильтр добычи');
 for(const [key,title] of Object.entries({all:'Все',...lootSlots62,active:'Надето'})){
   const btn=regionButton(filters,title,()=>{lootFilter62=key;lootInspect62='';renderLoot62('filter-'+key)});
   btn.dataset.focus='filter-'+key;btn.setAttribute('aria-pressed',String(lootFilter62===key));
 }
 const shown=items.filter(i=>lootFilter62==='all'||lootFilter62===i.slot||(lootFilter62==='active'&&equipped[i.slot]===i.id))
   .sort((a,b)=>Number(equipped[b.slot]===b.id)-Number(equipped[a.slot]===a.id)||lootTier62.indexOf(b.rarity)-lootTier62.indexOf(a.rarity)||b.bonus-a.bonus);
 if(!shown.length)info(pane,items.length?'Здесь пока ничего нет.':'Добычи пока нет. Снаряжение появится после охоты и вылазок.','p').className='lootOverview62';
 for(const item of shown){
   const active=equipped[item.slot]===item.id,expanded=lootInspect62===item.id;
   const row=info(pane,'','div');row.className='lootCard62';row.dataset.rarity=String(lootTier62.indexOf(item.rarity));
   const header=info(row,'','div');header.className='lootHeader62';
   header.append(gear581(item.slot));
   const body=info(header,'','div');
   info(body,item.name,'strong');
   info(body,item.rarity+' · +'+item.bonus+(item.slot==='armor'?' защиты':' урона'),'small');
   if(item.crafted)info(body,'Личный трофей · нельзя продать или разобрать','small');
   if(item.set)info(body,'Комплект «'+item.set+'»'+(item.tactical78?' · 2 вещи · только в боях Города':''),'small');
   if(active){info(body,'Надето','small').className='lootActive62';continue}
   const cmp=regionButton(row,expanded?'Свернуть сравнение':'Сравнить',()=>{lootInspect62=expanded?'':item.id;renderLoot62('inspect-'+item.id)});
   cmp.dataset.focus='inspect-'+item.id;cmp.setAttribute('aria-expanded',String(expanded));
   if(!expanded)continue;
   const old=current.find(i=>i.slot===item.slot);
   const next=lootTotals62([...current.filter(i=>i.slot!==item.slot),item]);
   const panel=info(row,'','div');panel.className='lootCompare62';
   info(panel,'Сейчас: '+(old?old.name:'нет добычи в этом слоте'),'small');
   info(panel,'Замена: '+item.name,'small');
   info(panel,'Итог с учётом комплектов: '+signed62(next.attack-stats.attack)+' к урону / '+signed62(next.armor-stats.armor)+' к защите','strong');
   for(const name of new Set([...stats.sets.keys(),...next.sets.keys()])){
     const a=stats.sets.get(name)||0,b=next.sets.get(name)||0;
     if(a!==b)info(panel,'«'+name+'»: '+a+'/3 → '+b+'/3','small');
   }
   const status=info(panel,'','small');status.setAttribute('role','status');
   const equip=regionButton(panel,'Надеть',async()=>{
     if(!await act({kind:'equip_loot',id:item.id}))status.textContent='Не удалось надеть. Экипировка не изменена.';
   });
   equip.dataset.focus=cmp.dataset.focus;
   if(canSell&&!item.crafted)regionButton(panel,'Продать · '+item.value+' монет',()=>act({kind:'sell_loot',id:item.id}));
 }
 if(focus)([...pane.querySelectorAll('button')].find(b=>b.dataset.focus===focus)||filters.querySelector('[aria-pressed="true"]'))?.focus({preventScroll:true});
}
function renderMerchant62(counts){
 const shop=$('shop'),near=s.region==='cradle'&&Math.abs(s.x-2)+Math.abs(s.y-1)<=1;
 const stamp=JSON.stringify([near,s.coins,s.weapon,counts]);
 if(merchantStamp62===stamp)return;
 merchantStamp62=stamp;shop.replaceChildren();
 if(!near){info(shop,'Подойди к Лиске, чтобы торговать.','p');return}
 info(shop,'Кошелёк: '+s.coins+' монет','strong');
 const status=info(shop,'','small');status.setAttribute('role','status');
 const trade=async (kind,item)=>{
   status.textContent='';
   if(!await act({kind,item}))status.textContent='Сделка не прошла. Баланс не изменён.';
 };
 info(shop,'Купить','h3');
 for(const [item,price] of [['Лечебная трава',5],['Деревянный коготь',12]]){
   const row=info(shop,'','div');row.className='lootCard62';
   info(row,item,'strong');
   const blocked=item==='Деревянный коготь'&&s.weapon;
   info(row,blocked?'Уже есть оружие':item==='Лечебная трава'?'В рюкзаке: '+(counts[item]||0):'Стартовое оружие','small');
   const btn=regionButton(row,'Купить · '+price+' монет',()=>trade('buy',item));
   btn.disabled=!!blocked||s.coins<price;
   if(!blocked&&btn.disabled)info(row,'Не хватает '+(price-s.coins)+' монет','small');
 }
 info(shop,'Продать','h3');
 const tradable=[['Лечебная трава',2],['Клык',4],['Лунный клык',10]].filter(([item])=>counts[item]);
 if(!tradable.length)info(shop,'Нет вещей для продажи.','small');
 for(const [item,price] of tradable)regionButton(shop,item+' ×'+counts[item]+' · +'+price+' монет',()=>trade('sell',item));
}
