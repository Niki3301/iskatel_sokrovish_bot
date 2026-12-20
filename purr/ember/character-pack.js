/* Cosmetic adapter: only local images + declarative frame data; never game state. */
const characterPack=(()=>{
 const folders=new Map([['test','ember/character-pack/'],['vector','ember/fitil-prototype/'],['painted','ember/fox-and-ember/']]);
 const preference='purr.characters';
 const roles=['hero','liska','trader','mars','grom','iva'];
 // These windows are visual only. A pack cannot change server cooldowns or hit timings.
 const durations=Object.freeze({attack:320,hurt:170,dodge:320,guard:360});
 const inside=(age,limit)=>Number.isFinite(age)&&age>=0&&age<limit;
 function motion({attack,hurt,dodge,guard,walking,gait,clock}){
   if(inside(hurt,durations.hurt))return ['hurt',hurt];
   if(inside(dodge,durations.dodge))return ['dodge',dodge];
   if(inside(attack,durations.attack))return ['attack',attack];
   if(inside(guard,durations.guard))return ['guard',guard];
   return walking?['walk',gait]:['idle',clock];
 }
 function frameIndex(mode,time,length){
   const elapsed=Number.isFinite(time)?Math.max(0,time):0;
   const duration=durations[mode];
   if(duration)return Math.min(length-1,Math.floor(elapsed/duration*length));
   return Math.floor(elapsed/(mode==='walk'?60:95))%length;
 }
 const packs=new Map();
 let chosen='painted';

 function validate(data){
   if(!data||data.schema!==1||!data.actors||!data.actors.hero)throw Error('Character pack schema');
   const result=new Map();
   for(const role of roles){
     const a=data.actors[role];if(a===undefined)continue;
     if(!a||typeof a.file!=='string'||!(/^[a-z0-9][a-z0-9_-]{0,40}\.(png|webp)$/).test(a.file)||
         !Number.isFinite(a.scale)||a.scale<.5||a.scale>1.6)throw Error('Character image');
     const tracks={};
     for(const side of ['left','right']){
       tracks[side]={};
       for(const mode of ['idle','walk','attack','guard','hurt','dodge','talk']){
         const track=a[side]?.[mode];
         if(track===undefined&&mode!=='idle'&&mode!=='walk')continue;
         if(!Array.isArray(track)||track.length<1||track.length>24||
           !track.every(f=>Array.isArray(f)&&f.length===6&&f.every(Number.isInteger)&&
             f[0]>=0&&f[1]>=0&&f[0]<2048&&f[1]<2048&&f[2]>0&&f[3]>0&&
             f[2]<=256&&f[3]<=256&&f[4]>=0&&f[4]<=f[2]&&f[5]>=0&&f[5]<=f[3]))throw Error('Character frames');
         tracks[side][mode]=track;
       }
     }
     result.set(role,{file:a.file,scale:a.scale,smooth:a.smoothing===true,tracks});
   }
   return result;
 }
 function reflect(){
   const pack=packs.get(chosen), enabled=!!pack?.images.has('hero');
   const badge=$('testSpritesBadge');
   badge.hidden=!enabled;
   badge.textContent=chosen==='painted'?'Рисованный пак · тест':chosen==='vector'?'Векторный прототип':'Тестовые спрайты';
   $('testSpritesNotice').textContent=chosen==='classic'?'Используется исходный визуал.':
     enabled?(chosen==='painted'?'Фитиль, Лиска, Марс, Гром и Ива. Новые NPC меняют позу в диалоге.':chosen==='vector'?'Упрощённый прототип Фитиля. Остальные персонажи без изменений.':'Временный пак персонажей. Прогресс не меняется.'):
     pack?.unavailable?'Пак не загрузился. Используется исходный визуал.':'Загружаются тестовые спрайты…';
   dirty=true;
 }
 const fetchImage=(folder,a)=>new Promise((resolve,reject)=>{
   const img=new Image();
   img.onload=()=>{
     if(!Object.values(a.tracks).flatMap(t=>Object.values(t)).flat().every(f=>
       f[0]+f[2]<=img.naturalWidth&&f[1]+f[3]<=img.naturalHeight)){reject(Error('Frame outside sprite sheet'));return}
     resolve(img);
   };
   img.onerror=reject;img.src=folder+a.file;
 });
 function load(key){
   const folder=folders.get(key);
   if(!folder||packs.has(key))return;
   const pack={manifest:null,images:new Map(),unavailable:false};
   packs.set(key,pack);
   fetch(folder+'manifest.json').then(r=>{if(!r.ok)throw Error('Missing character pack');return r.json()}).then(validate)
     .then(async data=>{
       pack.manifest=data;
       await Promise.all([...data].map(async ([role,a])=>{
         try{pack.images.set(role,await fetchImage(folder,a))}catch{if(role==='hero')pack.unavailable=true}
         if(chosen===key)reflect();
       }));
     }).catch(()=>{pack.unavailable=true;if(chosen===key)reflect()});
 }
 function setup(){
   try{const saved=localStorage.getItem(preference);if(saved==='classic'||folders.has(saved))chosen=saved}catch{}
   const select=$('characterLook');
   if(!select)return;
   select.value=chosen;
   select.onchange=()=>{
     chosen=folders.has(select.value)?select.value:'classic';
     try{localStorage.setItem(preference,chosen)}catch{}
     reflect();load(chosen);
   };
   reflect();load(chosen);
 }
 function hasMotion(role,dir,mode){
   const pack=packs.get(chosen);
   return !!(pack?.images.has('hero')&&pack.images.has(role)&&pack.manifest?.get(role)?.tracks[dir<0?'left':'right']?.[mode]);
 }
 function draw(ctx,role,dir,state,elapsed,size){
   const pack=packs.get(chosen);
   const img=pack?.images.get(role), a=pack?.manifest?.get(role);
   if(!pack||!img||!a||!pack.images.has('hero'))return false;
   const facing=a.tracks[dir<0?'left':'right'];
   const mode=Object.hasOwn(facing,state)?state:'idle';
   const track=facing[mode];
   const [x,y,w,h,ox,oy]=track[frameIndex(mode,elapsed,track.length)];
   const factor=size*a.scale/32;
   ctx.save();
   /* Existing renderer already mirrors actor space. Manifest provides actual left frames. */
   if(dir<0)ctx.scale(-1,1);
   ctx.imageSmoothingEnabled=a.smooth;
   ctx.drawImage(img,x,y,w,h,-ox*factor,-oy*factor,w*factor,h*factor);
   ctx.restore();
   return true;
 }
 return Object.freeze({setup,draw,motion,hasMotion});
})();
