const isYa=typeof practiceHero!=='undefined'||document.documentElement.dataset.platform==='ya';
const saveName='purr.checkpoint.1';
let practice=false;
let storage, ysdk, paused=false, started=false, slot;
const gameURL=isYa?'https://purr-rebirth-alpha.onrender.com':'';
function pauseGame(value){
  paused=value;
  if(value){releaseKeys();target=null;routeState()}
  pauseSound(value);
  if(started)ysdk?.features?.GameplayAPI?.[value?'stop':'start']();
}
document.addEventListener('visibilitychange',()=>pauseGame(document.hidden||platformPaused));
let platformPaused=false;
async function platformInit(){
  if(isYa){
    ysdk=await YaGames.init();
    // Yandex mobile embeds already reserve space outside the game iframe.
    if(window.parent!==window&&ysdk.deviceInfo?.isMobile?.())document.documentElement.classList.add('embeddedMobile');
    const lang=ysdk.environment?.i18n?.lang;
    document.documentElement.lang=['ru'].includes(lang)?lang:'ru';
    ysdk.on('game_api_pause',()=>{platformPaused=true;pauseGame(true)});
    ysdk.on('game_api_resume',()=>{platformPaused=false;pauseGame(document.hidden)});
    try{storage=await ysdk.getStorage()}catch{storage=window.localStorage}
    slot=storage.getItem('purr.slot');
    if(!slot){
      slot=Array.from(crypto.getRandomValues(new Uint8Array(32)),v=>v.toString(16).padStart(2,'0')).join('');
      storage.setItem('purr.slot',slot);
    }
  }else{

    window.Telegram?.WebApp?.expand();
    try{storage=window.localStorage}catch{}
  }
}
function remember(v){
  const persistent=v.persistent;delete v.persistent;
  const copy=v.checkpoint;
  delete v.checkpoint;
  let saved=false;
  if(persistent&&storage){try{storage.removeItem(saveName)}catch{}}
  if(copy&&storage){
    try{storage.setItem(saveName,JSON.stringify(copy));saved=true}catch{}
  }
  $('save').textContent=persistent?'Сохранено в PostgreSQL':saved?'Резервная копия на устройстве':'Только на сервере · временно';
  return v;
}
async function request(path,options={}){
  if(practice)return practiceMove(JSON.parse(options.body));
  const headers={...options.headers};
  if(isYa)headers['X-Purr-Slot']=slot;
  const r=await fetch(gameURL+path,{...options,headers,credentials:isYa?'omit':'same-origin',signal:AbortSignal.timeout(path==='/world'?8000:isYa&&!started?12000:90000)});
  if(r.status===401&&started)lost();
  return r;
}
function lost(){
  paused=true;
  $('msg').textContent='Связь с миром потеряна. ';
  let b=document.createElement('button');
  b.textContent='Переподключиться';b.onclick=()=>location.reload();$('msg').append(b);
}
async function boot(){
  try{
    const visuals=['hero','scenery','actors','meadow'].map(id=>{
      sheet(id);
      const img=art.get(id)||textureJobs.get(id);
      return Promise.race([img?.decode().catch(()=>{}),new Promise(resolve=>setTimeout(resolve,3000))]);
    });
    const session=async()=>{
      await platformInit();
      let checkpoint=null;
      try{checkpoint=JSON.parse(storage?.getItem(saveName)||'null')}catch{}
      const r=await request('/state',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({checkpoint})});
      return {r,checkpoint,payload:r.ok?await r.json():null};
    };
    // World geometry and the saved character are independent downloads.
    // Wait for both before the first render (and before the practice fallback).
    const [world,player]=await Promise.allSettled([loadRealm(),session()]);
    if(world.status==='rejected')throw world.reason;
    if(player.status==='rejected'){
      if(!isYa)throw player.reason;
      await Promise.all(visuals);startPractice();return;
    }
    const {r,checkpoint,payload}=player.value;
    if(isYa&&!r.ok&&!(checkpoint&&r.status===400)){await Promise.all(visuals);startPractice();return}
    if(!r.ok){
      if(checkpoint&&r.status===400){
        $('msg').textContent='Не удалось подтвердить копию. Проверь cookie в этом браузере. ';
        let b=document.createElement('button');
        b.textContent='Начать заново';
        b.onclick=()=>{if(confirm('Удалить копию на устройстве?')){storage.removeItem(saveName);location.reload()}};
        $('msg').append(b);return;
      }
      throw Error();
    }
    await Promise.all(visuals);
    s=remember(payload);render();rainDock76();archWeaponHUD();dispatch140HUD();drawEndgame();$('msg').textContent='';
    started=true;
    if(!isYa)window.Telegram?.WebApp?.ready();
    ysdk?.features?.LoadingAPI?.ready();
    pauseGame(document.hidden||platformPaused);
    refreshStore();pollWorld();
  }catch(e){
    if(isYa&&realm&&!started&&!practice){startPractice();return}
    console.error(e);lost()
  }
}
function icon(key,width=38){
  if(typeof atlas==='undefined'||atlas[key]===undefined)return null;
  let image=new Image(width,width);
  image.alt='';
  image.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(sprites[atlas[key]]);
  return image;
}
const zones=['cradle','forest','valley','city','ash','ice','ruins','under','exile','forbidden','ancient','ascended'];
const titles=['Зелёная колыбель','Шепчущий лес','Долина забытых когтей','Город тысячи крыш','Пепельные пустоши','Ледяные территории','Затонувшие руины','Подземное королевство','Земли изгнанников','Запретная территория','Древние владения','Земли высших существ'];
function goal(){
  if(practice&&s.hp&&!s.wolf&&s.hunt==='done')return ['Спасти костёр',0,0];
  if(!s.hp)return ['Вернуться к костру',0,0];
  switch(s.region){
    case 'cradle':
      if(s.quest==='new')return ['Найти Лиску',2,1];
      if(s.wolf)return ['Встретить волка',-3,2,'wolf',35,1];
      if(s.trail==='found')return ['Вернуть сумку',2,1];
      if(s.hunt==='active'&&s.companion&&!s.trail&&s.boar)return ['Взять след у ручья',1,3];
      if(s.trail==='scent'&&s.boar)return ['Отвести кабана',5,-3,'boar',60,2];
      if(s.hunt==='new'||s.hunt==='active'&&s.inventory.includes('Шкура кабана'))return [s.hunt==='new'?'Взять задание':'Отдать шкуру',2,1];
      if(s.boar)return ['Охота на кабана',5,-3,'boar',60,2];
      break;
    case 'forest':
      if(s.sage==='new')return ['К мудрецу Иве',-4,-3];
      if(s.boss)return [s.boss===120&&!s.pact?'Песня Стража':'Древний страж',6,4,'boss',120,3];
      break;
    case 'valley':if(s.valley_beast)return [s.pact==='roots'&&!s.valley_reward?'Тайная тропа':'Хранитель долины',3,2,'valley_beast',85,4];break;
    case 'city':
      if(s.city_quest==='new')return ['Получить письмо',2,1];
      if(s.city_quest==='active')return ['К кузнецу Грому',-3,2];
      break;
    case 'exile':if(!s.faction)return ['Выбрать союз',2,1];break;
    default:{
      if(s.region==='ash'&&s.ash_guardian)return ['Пепельный страж',4,2,'ash_guardian',150,5];
      const key=s.region+'_boss';
      if(s[key])return ['Босс региона',5,3,key,({ash:160,ice:210,ruins:260,under:320,forbidden:380,ancient:450,ascended:600})[s.region],zones.indexOf(s.region)+2];
    }
  }
  return s.region==='ascended'?['Испытания у костра',0,0]:['К восточному порталу',8,0];
}
function routePanel(){
  const [name,x,y,key,max,id]=goal(),panel=$('route'),ev=evolution(s);
  const close=Math.abs(x-s.x)+Math.abs(y-s.y)<=1;
  panel.replaceChildren();
  partyRouteShortcut68(panel);
  const speaker=cast.findIndex(n=>n.zone===s.region&&n.x===x&&n.y===y);
  const boss=key&&realm.bosses.find(b=>b.key===key);
  const pic=boss?tile(boss.id,true):speaker>=0?portrait(speaker):icon(key?'boss'+id:'cat'+(ev.path||1)+'-'+(ev.stage+1),52);
  if(pic&&(boss||speaker>=0||key))panel.append(pic);
  let title=document.createElement('strong');
  title.textContent=name+(key?' · '+s[key]+'/'+max:'');
  if(key){
    const meter=document.createElement('progress');meter.max=max;meter.value=s[key];title.append(meter);
    const turn=s[key==='boss'?'boss_turn':s.region+'_turn'];
    if(close&&s.guard)title.append('Защита активна');
    else if(close&&['boss','ash_boss','ice_boss','ruins_boss','under_boss','ancient_boss','ascended_boss'].includes(key)&&turn%3===2)title.append('Сильный удар!');
  }
  const hint=document.createElement('small');
  hint.textContent=!s.hp?'Ты пал в бою':close?'Ты на месте':(Math.abs(s.x-x)+Math.abs(s.y-y))+' кл.';
  if(key&&!close&&s.hp){
    title.firstChild.textContent=name;
    hint.textContent=s[key]+'/'+max+' · '+hint.textContent;
  }
  title.append(hint);
  panel.append(title);
  const b=document.createElement('button');
  b.textContent=!s.hp?'Возродиться':close?'Действия':target?'Стоп':'Идти';
  b.onclick=()=>{
    if(!s.hp){target=null;act({kind:'return_home'});return}
    if(target){target=null;routeState();return}
    releaseKeys();target={x,y};follow();
  };
  panel.append(b);
}
let flash=null;
const particles=new Map();
function effect(x,y,damage,contact){
  if(reduced)return;
  flash={x,y,damage,at:contact?[contact.a,contact.b]:null,time:performance.now(),type:zones.indexOf(s.region)%8+1};
}
function drawEffect(){
  if(!flash)return;
  const age=(clock-flash.time)/720;
  if(age>=1){flash=null;return}
  const [x,y]=flash.at||iso(flash.x,flash.y),key='fx'+flash.type+'-'+Math.floor(age*8);
  if(!particles.has(key))particles.set(key,icon(key,96));
  const img=particles.get(key);
  g.save();g.globalAlpha=Math.min(1,(1-age)*3);
  if(img?.naturalWidth)g.drawImage(img,x-48,y-70,96,96);
  g.font='bold 24px system-ui';g.textAlign='center';g.lineWidth=4;
  g.strokeStyle='#432820';g.fillStyle='#ffdc85';
  g.strokeText('−'+flash.damage,x,y-64-age*38);g.fillText('−'+flash.damage,x,y-64-age*38);
  g.restore();
}
let zoomed=true;
let camera={x:450,y:300,k:1};
function changeZoom(){
  zoomed=!zoomed;focus56=null;
  $('zoom').classList.toggle('wide53',!zoomed);
  $('zoom').innerHTML=glyph(zoomed?'out':'in');
  dirty=true;
}
const phoneGPU64=matchMedia('(pointer:coarse)');
function paint(){
  const [x,y]=iso(visual.x,visual.y);
  const viewW=c.clientWidth,viewH=c.clientHeight;
  if(!viewW||!viewH)return;
  // Auto trades some device-pixel supersampling for headroom on touch phones.
  // High is still selectable and keeps the original detail and pixel budget.
  const budget=quality==='high'?3200000:quality==='low'?380000:phoneGPU64.matches?640000:950000;
  const scale=Math.min(quality==='low'?1:2,window.devicePixelRatio||1,Math.sqrt(budget/(viewW*viewH)));
  const w=Math.round(viewW*scale),h=Math.round(viewH*scale);
  if(c.width!==w||c.height!==h){c.width=w;c.height=h}
  const fit=Math.min(w/900,h/600);
  const closeK=Math.max(fit,Math.min(w/280,h/230,Math.max(1.9,Math.min(4,viewW/280,viewH/475))*scale));
  const opening=wildernessView110(visual);
  const focus=hearthFocus160();
  camera=followLens(zoomed?{x:x+focus*14,y:y-12-opening*6+focus*(viewW>viewH?16:4),k:closeK*(1+.27*focus)*(1-opening*(viewW>viewH?.12:.16))}:{x:450,y:282,k:Math.min(w/870,h/545)/landScale()});
  chart56();
  if(mapEdge()<=21){g.fillStyle='#153943';g.fillRect(0,0,w,h)}
  g.save();
  g.translate(w/2,h/2);g.scale(camera.k,camera.k);g.translate(-camera.x,-camera.y);
  draw();
  if(target){
    const [tx,ty]=iso(target.x,target.y);
    g.strokeStyle='#ffed9f';g.lineWidth=2;g.beginPath();g.ellipse(tx,ty,18,9,0,0,Math.PI*2);g.stroke();
  }
  if(!reduced)drawEffect();
  if(quality!=='low')atmosphere();
  weather();wildernessFrame110();
  if(focus){
    // Cool the edges of the clearing. Keep the two faces in unobstructed light.
    const shade=haloSheet('hearthDepth160',[[0,'#07172800'],[.31,'#07172800'],[.57,'#0716223b'],[1,'#041222a6']]);
    g.save();g.globalAlpha=focus;
    const rx=Math.max(151,w/camera.k*.83),ry=Math.max(126,h/camera.k*.87);
    g.drawImage(shade,x+14-rx,y-26-ry,rx*2,ry*2);
    g.restore();
  }
  wind();rainWeather76();
  counterEffect();previousLife();
  g.restore();
}
