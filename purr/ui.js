const shapes={
 map:'M3 5l6-3 6 3 6-3v17l-6 3-6-3-6 3z M9 2v17M15 5v17',
 cat:'M3 13L4 3l6 4h4l6-4 1 10c1 10-19 10-18 0Z M8 12v2m8-2v2m-5 2h2l-1 1z',
 bag:'M5 10V8a7 6 0 0 1 14 0v2M5 10h14l2 9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z M8 15h8v6H8z M9 7h6',
 book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
 team:'M3 20v-1a6 5 0 0 1 12 0v1M9 4a4 4 0 1 0 .01 0M16 5a4 4 0 0 1 0 7m2 3q4 1 4 5',
 pin:'M12 22S4 14 4 9a8 8 0 0 1 16 0c0 5-8 13-8 13Z M12 6a3 3 0 1 0 .01 0',
 fire:'M12 2c1 7-5 6-4 12-2-1-2-3-2-4-7 14 17 17 13 2l-2-4-1 3q0-6-4-9Z M12 14q-5 7 0 7t0-7',
 star:'M12 1l3 8 7 3-7 3-3 8-3-8-7-3 7-3z',
 in:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6 M8 12h8m-4-4v8',
 out:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6 M8 12h8',
 off:'M3 9h4l5-5v16l-5-5H3z M16 9l6 6m0-6-6 6',
 on:'M3 9h4l5-5v16l-5-5H3z M16 8q4 4 0 8m3-11q7 7 0 14'
};
function glyph(key){
 return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="'+shapes[key]+'"/></svg>';
}
for(const el of document.querySelectorAll('[data-glyph]'))el.insertAdjacentHTML('afterbegin',glyph(el.dataset.glyph));
for(const el of document.querySelectorAll('[data-tab]')){
 el.title=el.textContent;
 el.onclick=()=>tab(el.dataset.tab==='play'&&!$('play').hidden?'atlas':el.dataset.tab);
}
function syncRoads(){
 for(const b of $('paths').children){
   const x=b.id==='portalQuick'&&s.region!=='cradle'?-8:8;
   b.classList.toggle('entry',closeTo(x,0));
 }
}
function tab(id){
 if(id!=='play'&&(!s||practice||s.echo||s.embers.lane!==null))return;
 if(id!=='play')releaseKeys();
 if(id==='hero'){portraitAt=-Infinity;document.querySelector('[data-pane=summaryPane]').click()}
 $('backMap').hidden=id==='play';
 $('mapLabel').textContent=id==='play'?'Карта':'Мир';
 $('mapLabel').parentElement.title=$('mapLabel').textContent;
 if(id==='atlas'){
   $('areaName').textContent=document.querySelector('.hint').textContent;
   $('roads').append($('paths'));
 }else if($('paths').parentElement===$('roads'))$('repeatHunt').before($('paths'));
 if(id!=='play'&&target){target=null;routeState()}
 for(const el of document.querySelectorAll('[data-tab]')){
   if(el.dataset.tab===id)el.setAttribute('aria-current','page');
   else el.removeAttribute('aria-current');
 }
 for(const page of document.querySelectorAll('article'))page.hidden=page.id!==id;
 if(s&&realm){if(id!=='play'){fillRecord();heroStats();renderRpg()}if(id==='team'){drawStandings();pollWorld()}if(id==='journal')drawEndgame()}
 document.body.classList.toggle('panel',id!=='play');
 document.querySelector('aside').scrollTop=0;
 dirty=true;
}
addEventListener('keydown',e=>{if(e.key==='Escape')tab('play')});
function goCamp(){
 releaseKeys();
 if(!s||paused)return;
 if(!s.hp){act({kind:'return_home'});return}
 if(Math.abs(s.x)+Math.abs(s.y)<=1){act({kind:'rest'});return}
 tab('play');target={x:0,y:0};follow();
}
function foldGoal(folded){
 $('play').classList.toggle('folded',folded);
 $('foldGoal').setAttribute('aria-expanded',String(!folded));
 $('foldGoal').setAttribute('aria-label',folded?'Показать цель':'Свернуть цель');
 $('play').scrollTop=0;
}
function updateHUD(){
 syncPaths79();
 $('bellOpen').hidden=practice||!s.archive||!s.hp||!!s.echo||s.embers.lane!==null;
 if(!s.hp||s.echo||s.embers.lane!==null)foldGoal(false);
 const ev=evolution(s),key='cat'+(ev.path||1)+'-'+(ev.stage+1);
 if($('avatar').dataset.key!==key){
   $('avatar').dataset.key=key;
   $('avatar').replaceChildren(icon(key,40));
 }
 $('level').textContent=1+Math.floor(s.xp/30);
 $('heroName').textContent=s.name;
 $('openGrowth').hidden=!s.archive?.growth;
 $('heroStage').textContent=ev.name+(s.archive?.growth?.active>=0?' · '+formNames[s.archive.growth.active]:'');
 $('heroRank').textContent='Уровень '+(1+Math.floor(s.xp/30))+(s.archive?.growth?' · Мощь '+s.archive.traits.might:'');
 $('heroXP').value=s.xp%30;
 $('heroNext').textContent=(30-s.xp%30)+' опыта до роста';
 $('stick').hidden=!!(!s.hp||s.echo||s.moon||s.embers.lane!==null);
 if($('stick').hidden)releaseStick();
 $('life').style.width=s.hp+'%';
 $('hp').textContent='Здоровье  '+s.hp+'/100';
 $('stamina').style.width=s.energy+'%';
 $('energy').textContent='Энергия  '+s.energy+'/100';
 $('coins').textContent=s.coins.toLocaleString('ru');
 $('xy').textContent='X '+s.x+'   ·   Y '+s.y;
 $('latest').textContent=s.events.at(-1)||'';
 $('camp').title=Math.abs(s.x)+Math.abs(s.y)<=1?'Отдохнуть':'К костру';
 $('camp').setAttribute('aria-label',$('camp').title);
 document.querySelector('.hint').textContent=titles[zones.indexOf(s.region)];
 for(const b of document.querySelectorAll('#near button')){
   if(/Атаковать|Помочь|Поговорить|задание|Собрать|письмо/.test(b.textContent))b.classList.add('primary');
 }
 for(const b of document.querySelectorAll('#paths button'))b.removeAttribute('style');
 syncRoads();routeState();localRaid();
 if(!s.hp)$('near').hidden=true;else $('near').hidden=false;
}
function setupUI(){
 $('sound').innerHTML=glyph('off');
 $('zoom').innerHTML=glyph(zoomed?'out':'in');
 $('foldGoal').onclick=()=>foldGoal(!$('play').classList.contains('folded'));
 $('roads').addEventListener('click',e=>{if(e.target.closest('button'))tab('play')},true);

 $('team').append(social);
 $('challenges').append(endgame);
 endgame.open=true;
 nick.setAttribute('aria-label',nick.placeholder);$('editName').append(nick,rename);
 $('team').append(duelPanel,raidPanel);
 $('team').querySelector('h2').after(partyPanel);
 $('pack').append(marketPanel);
 chatInput.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)send.click()};
 new ResizeObserver(()=>{dirty=true}).observe(c);
}
function pine(ctx,x,y,z,fog){
 ctx.save();ctx.translate(x,y);ctx.scale(z,z);
 ctx.fillStyle='#15372955';ctx.beginPath();ctx.ellipse(6,0,26,9,0,0,7);ctx.fill();
 ctx.fillStyle='#573f31';ctx.fillRect(-4,-24,8,25);
 const colors=fog?['#163b38','#215044','#2a6050','#326e55']:['#21513a','#337347','#4c8b4e','#6ca453'];
 for(let i=0;i<4;i++){
   let r=27-i*4,b=-13-i*14;
   ctx.fillStyle=colors[i];
   ctx.beginPath();ctx.moveTo(0,b-32);
   for(const [dx,dy] of [[1,-2],[.52,-4],[.63,2],[.18,0],[.04,5],[-.32,0],[-.69,2],[-.55,-4],[-1,-1]])ctx.lineTo(r*dx,b+dy);
   ctx.closePath();ctx.fill();
   ctx.fillStyle='#f9eb9030';ctx.beginPath();ctx.moveTo(0,b-32);ctx.lineTo(-r,b-1);ctx.lineTo(-.45*r,b-6);ctx.fill();
 }
 ctx.restore();
}
let shoreZone='',shoreline;
function landscape(){
 if(mapEdge()>21){sea56();return}
 if(!shoreline||shoreZone!==s.region){
   shoreZone=s.region;
   const frost=['ice','ascended'].includes(shoreZone),ash=['ash','under'].includes(shoreZone);
   const waterColors=frost?['#c3ebff','#5785aa','#2f4271']:ash?['#c34722','#56202b','#190f20']:
    ['forest','forbidden'].includes(shoreZone)?['#2c8d90','#193955','#181f39']:['#52b3a5','#296970','#153943'];
   shoreline=document.createElement('canvas');shoreline.width=1620;shoreline.height=1200;
   const ctx=shoreline.getContext('2d');ctx.translate(360,300);
   let seed=341,rand=()=>((seed=seed*16807%2147483647)/2147483647);
   const water=ctx.createRadialGradient(450,280,130,450,280,600);
   water.addColorStop(0,waterColors[0]);water.addColorStop(.58,waterColors[1]);water.addColorStop(1,waterColors[2]);
   ctx.fillStyle=water;ctx.fillRect(-360,-300,1620,1200);
   for(let i=0;i<2900;i++){
     let x=rand()*1620-360,y=rand()*1200-300;
     ctx.fillStyle=rand()<.5?'#b9ffff26':'#10484e38';
     ctx.fillRect(x,y,rand()*19+3,rand()*2+.5);
   }
   for(let row=-2;row<=16;row++)for(let i=-6;i<30;i++){
     let x=i*42+rand()*22,y=row*36+rand()*18-8;
     if(Math.abs(x-450)/425+Math.abs(y-285)/221<1.34||y>300)continue;
     ctx.globalAlpha=.46+rand()*.32;
     if(!sprite(ctx,'scenery',frost?3:ash?11:shoreZone==='forbidden'?2:i%6?0:1,x,y,77+rand()*53))pine(ctx,x,y,.7+rand()*.65,1);
     ctx.globalAlpha=1;
   }
   for(const [offset,color] of [[36,'#7bd1b8'],[32,'#23505a'],[25,'#4e5851'],[15,'#796950'],[6,'#426448']]){
     ctx.beginPath();ctx.moveTo(450,64+offset);ctx.lineTo(875,285+offset);ctx.lineTo(450,506+offset);ctx.lineTo(25,285+offset);ctx.closePath();
     ctx.fillStyle=color;ctx.fill();
   }
   for(let i=0;i<34;i++){
     let x=25+i*25,y=506-Math.abs(450-x)*.52;
     ctx.fillStyle='#392f3440';ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+8,y+5);ctx.lineTo(x+8,y+29);ctx.lineTo(x,y+30);ctx.fill();
   }
   cliff(ctx,rand,frost?6:ash?11:12);
 }
 g.save();g.translate(450,285);g.scale(landScale(),landScale());g.translate(-450,-285);drawVisible(shoreline,-360,-300,1,landScale());
 shoals();g.restore();
}
function ground(a,b,x,y,g,ellipse){
 const n=Math.abs(x*101+y*19+x*y*3);
 if(n%4===0)return;
 const road=Math.abs(y)<=1||(x===2&&y>=0&&y<=3);
 g.fillStyle=road?'#85553040':'#223d3433';
 for(let i=1;i<5;i++){
   const k=n*i,xx=a+k%25-12,yy=b+(k*7)%11-5;
   g.fillRect(xx,yy,road?4:2,road?1.4:2);
 }
 if(!road&&n%9===1){
   ellipse(a,b-2,2,2,'#ffec9c');ellipse(a+5,b+1,1.8,1.8,'#ffefd2');
 }
}
let points=[];
function mark(o,a,b){
 if(o.player||o.dying)return;
 const names={wolf:'Волк',raid:'Древний зверь',ash_guardian:'Пепельный страж',ash_boss:'Пепельный владыка',ice_boss:'Ледяной хранитель',valley_beast:'Хранитель долины',boar:'Кабан',forest_wolf:'Лунный волк',boss:'Древний страж',ruins_boss:'Страж глубин',under_boss:'Обсидиановый король',forbidden_boss:'Безымянный страж',ancient_boss:'Прародитель',ascended_boss:'Владыка вечности'};
 const name=o.wild?o.name:o.optional?o.name:o.portal?'Портал':o.npc?(o.name||(o.sage?'Мудрец Ива':'Лиска')):names[o.enemy];
 if(!name)return;
 points.push({name,o,a,b});
}
function nameplates(){
 const [px,py]=iso(visual.x,visual.y);
 const [_,qx,qy]=goal();
 const occupied=[[px-30,py-48,px+30,py+5]];
 const left=camera.x-c.width/2/camera.k,top=camera.y-c.height/2/camera.k;
 const right=2*camera.x-left,bottom=2*camera.y-top;
 const opening=zoomed&&wildernessView110(visual)>.25;
 const scale=Math.min(opening?1.55:1.25,Math.max(.7,c.width/c.clientWidth/camera.k*1.03));
 const city=cityLabelMode120();
 const labels=city?[...points].sort((a,b)=>cityLabelRank120(b.o,qx,qy)-cityLabelRank120(a.o,qx,qy)||distanceTo(a.o)-distanceTo(b.o)):
  opening?wildernessLabels110(points,qx,qy):points;
 const meeting=fireside160();
 const minorBudget=c.clientWidth>c.clientHeight?4:3;
 let minorDrawn=0;
 for(const pt of labels){
   const {name,o,a,b}=pt;
   if(pt.iconOnly)continue;
   const quest=o.x===qx&&o.y===qy&&!o.remote;
   if(meeting&&(name==='Лиска'||!quest&&!o.wild?.opener&&o.wild?.mode!=='warn'&&distanceTo(o)>2.5))continue;
   const cityRank=city?cityLabelRank120(o,qx,qy):0;
   if(city&&cityRank<0)continue;
   const minor=city?cityRank<4:opening&&wildernessLabelRank110(o,qx,qy)<3;
   if(minor&&minorDrawn>=minorBudget)continue;
   if(a<left+5||a>right-5||b<top+30||b>bottom+26)continue;
   g.save();g.font='600 12px system-ui';g.textAlign='center';g.textBaseline='middle';
   const w=Math.min(g.measureText(name).width+16,152);
   let cx=Math.max(left+w*scale/2+4,Math.min(right-w*scale/2-4,a));
   const rise=o.portal?73:['boss','ash_guardian'].includes(o.enemy)?78:53;
   for(const cy of [b-rise,b+16,b-rise-22]){
     const rect=[cx-w*scale/2,cy-10*scale,cx+w*scale/2,cy+10*scale];
     if(rect[1]<top+6||rect[3]>bottom-8||occupied.some(([l,t,r,d])=>rect[2]>l&&rect[0]<r&&rect[3]>t&&rect[1]<d))continue;
     occupied.push(rect);pt.rect=rect;if(minor)minorDrawn++;
     g.translate(cx,cy);g.scale(scale,scale);
     g.fillStyle=quest?'#ffda8f':'#101f28e8';g.beginPath();g.roundRect(-w/2,-10,w,20,8);g.fill();
     g.strokeStyle=quest?'#ffedbc':o.npc?'#deb378ab':o.wild?'#d8806c96':'#98c6d475';g.lineWidth=.85;g.stroke();
     g.fillStyle=quest?'#38250e':o.portal?'#9ae8ff':o.npc?'#ffe9b0':'#fff4e4';
     g.fillText(name,0,0,138);
     break;
   }
   g.restore();
 }
}
function selectPoint(u,v){
 const found=points.slice().reverse().find(({o,a,b,rect})=>!o.remote&&(
    (rect&&u>=rect[0]&&u<=rect[2]&&v>=rect[1]&&v<=rect[3])||
    ((u-a)/21)**2+((v-b+21)/22)**2<=1));
 if(found){
   if(found.o.arch110){visitArch110();return true}
   if(found.o.archWeaponRack){visitArchWeaponRack130();return true}
   if(found.o.rainKey){rainOpen76(found.o.rainKey);return true}
   if(found.o.site){openSite581(found.o.site);return true}
   if(found.o.wild){
     const m=found.o.wild;
     if(distanceTo(m)<=1)wildAction(m,'strike');else navigateTo(m.x,m.y);
     return true;
   }
   const {x,y}=found.o;
   if(Math.abs(x-s.x)+Math.abs(y-s.y)<=1){
     target=null;tab('play');
     if(found.o.wolf&&!found.o.dying&&s.hp&&performance.now()-attackAt>300){
       if(found.o.optional)act({kind:'challenge'});else if(found.o.enemy==='raid')openRaid63();
       else act({kind:'attack',target:found.o.enemy});
     }
     return true;
   }
   target={x,y};follow();return true;
 }
 return false;
}
function heroStats(){
 const pane=$('stats');pane.replaceChildren();
 const stat=(label,value,bar=false)=>{
  const el=document.createElement('span'),strong=document.createElement('b');
  strong.textContent=value;el.append(label,strong);pane.append(el);
  if(bar)el.className='bar';
  return el;
 };
 const xp=stat('До следующего уровня',30-s.xp%30+' опыта',true);
 const progress=document.createElement('progress');progress.max=30;progress.value=s.xp%30;xp.append(progress);
 for(const [label,value] of [['Опыт',s.xp],['Хищник',s.power],['Милосердие',s.mercy],['Тень',s.shadow],['Оружие',s.weapon],['Броня',s.armor],['Амулет',s.amulet],['Кольцо',s.accessory]])stat(label,value??'—');
}
function routeState(){
 if(!s)return;
 const btn=$('route').querySelector('button');
 if(!btn)return;
 const [,x,y]=goal(),close=Math.abs(x-s.x)+Math.abs(y-s.y)<=1;
 btn.hidden=!!(s.hp&&!target&&close);
 btn.textContent=!s.hp?'Возродиться':target?'Стоп':'Идти';
}
function localRaid(){
 const b=$('raidAction');
 b.hidden=!nearRaid63()||(!packSafe(s)&&!!nearestWild());
 if(!b.hidden){
   b.onclick=openRaid63;
   b.querySelector('strong').textContent=raidState.hp?'Круг зверя':'Победа';
   b.querySelector('small').textContent=raidState.hp+' HP';
   b.setAttribute('aria-label','Открыть Круг Древнего зверя');
 }
 renderRaid63();
}
