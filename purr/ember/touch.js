// A drag on empty ground in the left half spawns the pad under the thumb.
let stickPointer=null,stickOrigin=null,stickVector=[0,0];
function releaseStick(){
 keys.delete('Stick');stickVector=[0,0];
 if(stickPointer===null)return;
 const stick=$('stick'),id=stickPointer;stickPointer=null;
 if(stick.hasPointerCapture(id))stick.releasePointerCapture(id);
 stick.classList.remove('held');stick.style.translate='';$('thumb').style.transform='';
}
function dragStick(e){
 if(e.pointerId!==stickPointer)return;
 const x=e.clientX-stickOrigin.x,y=e.clientY-stickOrigin.y,r=stickOrigin.r;
 const d=Math.hypot(x,y),factor=Math.min(1,r/(d||1));
 $('thumb').style.transform='translate('+x*factor+'px,'+y*factor+'px)';
 if(d<r*.16){keys.delete('Stick');return}
 stickVector=screenVector(x,y,Math.min(1,(d/r-.16)/.84));
 keys.set('Stick',true);keyboardStep();
}
function touchSetup(){
 setupCombat();
 const stick=$('stick'),mode=$('stickMode');
 try{
  const value=localStorage.getItem('purr.stick');
  if(['on','off','auto'].includes(value))mode.value=value;
 }catch{}
 function prefer(){
   releaseStick();document.body.dataset.stick=mode.value;
 }
 mode.onchange=()=>{prefer();try{localStorage.setItem('purr.stick',mode.value)}catch{}};
 prefer();
 stick.onpointerdown=e=>{
   if(stickPointer!==null||e.button!==0||!s||!s.hp||paused||s.moon||s.echo||s.embers.lane!==null||$('play').hidden)return;
   e.preventDefault();releaseKeys();target=null;routeState();
   const rect=stick.getBoundingClientRect();
   stickOrigin={x:rect.x+rect.width/2,y:rect.y+rect.height/2,r:rect.width*.31};
   stickPointer=e.pointerId;stick.setPointerCapture(e.pointerId);stick.classList.add('held');
   dragStick(e);
 };
 let pending;
 c.addEventListener('pointerdown',e=>{
   if(e.pointerType!=='touch'||e.clientX>innerWidth*.5||stickPointer!==null||!stick.offsetWidth||
      getComputedStyle(stick).visibility==='hidden'||!s?.hp||paused||s.echo||s.moon||s.embers.lane!==null||!e.isPrimary)return;
   pending={id:e.pointerId,x:e.clientX,y:e.clientY};e.preventDefault();
 },true);
 c.addEventListener('pointermove',e=>{
   if(pending?.id!==e.pointerId||Math.hypot(e.clientX-pending.x,e.clientY-pending.y)<8)return;
   const box=stick.getBoundingClientRect(),r=box.width/2;
   const x=Math.max(box.x+r, pending.x),y=Math.min(box.y+r,Math.max(c.getBoundingClientRect().top+r,pending.y));
   pending=null;releaseKeys();target=null;routeState();
   stick.style.translate=(x-box.x-r)+'px '+(y-box.y-r)+'px';
   stickOrigin={x,y,r:r*.62};stickPointer=e.pointerId;
   stick.setPointerCapture(e.pointerId);stick.classList.add('held');dragStick(e);
 });
 c.addEventListener('pointercancel',()=>pending=null);
 c.addEventListener('pointerup',e=>{
   if(pending?.id!==e.pointerId)return;
   pending=null;mapPress(e);
 });
 stick.onpointermove=dragStick;
 stick.onpointerup=stick.onpointercancel=stick.onlostpointercapture=e=>{
   if(e.pointerId===stickPointer)releaseStick();
 };
 // A tap begun before a rotation cannot become a walk on the rotated map.
 addEventListener('resize',()=>{pending=null;releaseStick();dirty=true});
 $('raidAction').onclick=()=>{releaseKeys();act({kind:'raid_attack'})};
 const panes=[...document.querySelectorAll('#heroTabs button')];
 for(const button of panes)button.onclick=()=>{
   for(const other of panes){
     $(other.dataset.pane).hidden=other!==button;
     other.setAttribute('aria-pressed',String(other===button));
   }
   $('identity').hidden=button.dataset.pane!=='summaryPane';
   document.querySelector('aside').scrollTop=0;
 };
}
function coatFilter(){
 const palette=activePalette();
 if(palette)return 'hue-rotate('+cases.find(row=>row[2]===palette[0])[5]+'deg) saturate(1.2)';
 if(wearsNight())return 'hue-rotate(198deg) saturate(1.3)';
 return ({snow:'grayscale(1) brightness(1.8)',smoke:'grayscale(.85) brightness(.77)',honey:'hue-rotate(15deg) saturate(1.35)'})[s.dye]||'none';
}
let portraitAt=-Infinity;
function paintLikeness(){
 if($('hero').hidden||($('archive').open||$('boutique').open)||!sheet('hero'))return;
 const still=reduced||quality==='low';
 if(!still&&clock-portraitAt<78)return;
 portraitAt=clock;
 const brush=$('likeness').getContext('2d'),t=still?0:clock*.001;
 brush.clearRect(0,0,264,272);
 brush.save();brush.scale(2,2);
 const star=brush.createRadialGradient(65,70,2,65,70,67);
 star.addColorStop(0,'#fff0aaab');star.addColorStop(.6,'#f6b9603a');star.addColorStop(1,'#ffc36b00');
 brush.fillStyle=star;brush.fillRect(0,0,132,136);
 for(let i=0;i<15;i++){
   const age=(t*.18+i*.381)%1,x=5+(i*39%122)+Math.sin(t+i)*6,y=122-age*110;
   brush.globalAlpha=Math.sin(Math.PI*age)*.9;
   ellipseOn(brush,x,y,i%2?.9:1.3,1.05,'#fff4a5');
 }
 brush.globalAlpha=1;
 ellipseOn(brush,66,111,43,7,'#09172284');
 brush.translate(65,111);
 const size=99+evolution(s).stage*4;
 const blink=Math.floor(t*10)%43;
 const frame=blink===36?2:blink===37?3:blink>25&&blink<36?1:0;
 brush.scale(1,1+Math.sin(t*2.9)*.012);
 brush.filter=coatFilter();formSprite(brush,size,frame)||hdCat(brush,size,frame,false)||sprite(brush,'hero',frame,0,0,size);brush.filter='none';
 regalia(size,frame,brush);
 if(wearsNight()){
   ellipseOn(brush,16,-58,6,6,'#ffec99');ellipseOn(brush,18,-59,5,5,'#263554');
 }
 brush.restore();
}

// Small shoals follow the southern shore, outside the walkable diamond.
function shoals(){
 if(quality==='low'||['ash','under','ice','ascended'].includes(s.region))return;
 const halfW=c.width/(camera.k*2),halfH=c.height/(camera.k*2);
 if(camera.y+halfH<418||Math.abs(camera.x-450)>halfW+300)return;
 const t=reduced?0:clock*.001;
 g.save();
 for(let i=0;i<12;i++){
   const angle=t*(i<6?.18:-.14)+i*.73;
   const x=(i<6?329:570)+Math.cos(angle)*98;
   const y=568-Math.abs(x-450)*.37+Math.sin(angle)*24+i%3*10;
   if(Math.abs(x-camera.x)>halfW+21||Math.abs(y-camera.y)>halfH+18)continue;
   g.save();g.translate(x,y);
   const wave=Math.sin(t*4+i*7);
   const dx=-98*Math.sin(angle),dy=-Math.sign(x-450)*.37*dx+24*Math.cos(angle);
   g.rotate(Math.atan2(dy,dx)+(i<6?0:Math.PI)+.08*wave);
   const size=.64+i%4*.15;g.scale(size,size);
   g.globalAlpha=.5;
   ellipseOn(g,1,3,11,3.2,'#0b3949a0');
   g.save();g.translate(-6,0);g.rotate(.52*wave);
   g.fillStyle='#ffe6bb';g.beginPath();g.moveTo(1,0);g.quadraticCurveTo(-6,-1,-10,-4);
   g.lineTo(-8,0);g.lineTo(-10,4);g.quadraticCurveTo(-5,1,1,0);g.fill();g.restore();
   ellipseOn(g,0,0,9,3.4,i%3?'#ffaf52':'#fff9df');
   ellipseOn(g,4,-.5,3,2.4,i%3?'#fff1c6':'#ff792e');
   ellipseOn(g,-2,1,2.5,1.7,'#dc572b');
   g.restore();
   const age=(t*.45+i*.42)%1;
   g.strokeStyle='rgba(195,255,246,'+(.4*(1-age))+')';g.lineWidth=.86;
   g.beginPath();g.ellipse(x,y,6+age*18,2+age*6,0,.2,2.6);g.stroke();
 }
 g.restore();
}

function setupShortcuts(){
 const dialog=$('quickChat'),room=$('chatRoom'),notice=$('chatNotice');
 const anchor=document.createComment('location chat');
 messages.before(anchor);
 chatInput.setAttribute('aria-label','Сообщение в локацию');
 $('leaveChat').onclick=()=>dialog.close();
 dialog.onclose=()=>anchor.after(messages,chatInput,send);
 send.onclick=async()=>{
   const text=chatInput.value.trim();
   if(!text||send.disabled)return;
   send.disabled=true;notice.textContent='';
   try{
     if(!await act({kind:'chat',text})){
       notice.textContent='Подожди пару секунд и отправь ещё раз';
       return;
     }
     if(chatInput.value.trim()===text)chatInput.value='';
     if(dialog.open)dialog.close();
     pollWorld();
   }finally{send.disabled=false}
 };
 $('shortcuts').onclick=async e=>{
   const button=e.target.closest('button');
   if(!button||!s||practice||paused||s.echo||s.moon||s.embers.lane!==null)return;
   releaseKeys();target=null;routeState();
   if(pulseJob)await pulseJob;
   if(button.id==='openChat'){
     notice.textContent='';room.append(messages,chatInput,send);
     dialog.showModal();messages.scrollTop=messages.scrollHeight;chatInput.focus();pollWorld();
   }else if(button.id==='openPrefs'){
     tab('hero');document.querySelector('[data-pane=prefsPane]').click();
   }else if(button.id==='openShop')$('atelier').click();
   else if(button.id==='powerUp'){
     if(s.archive&&!walk&&!busy&&!s.bell.battle){
       $('bellOpen').click();archivePage=1;archiveUI();
     }else{
       tab('hero');document.querySelector('[data-pane=skillsPane]').click();
     }
   }
 };
}

const speech=new Map();
function syncSpeech(world){
 const now=performance.now();
 speech.clear();
 for(const m of world.chat){
   const left=6500-1000*Math.max(0,world.server_time-m.at);
   if(m.sender&&left>0){
     speech.delete(m.sender);
     speech.set(m.sender,{text:m.text,until:now+left,zone:s.region});
   }
 }
}
function drawSpeech(objects){
 if(!speech.size)return;
 const scale=c.width/c.clientWidth/camera.k,placed=[];
 const left=camera.x-c.width/2/camera.k,top=camera.y-c.height/2/camera.k;
 for(const [id,m] of [...speech].reverse()){
   if(m.until<=clock||m.zone!==s.region){speech.delete(id);continue}
   if(placed.length===4)continue;
   const o=objects.find(p=>p.player?id===s.public_id:p.speaker===id);
   if(!o)continue;
   const [a,b]=iso(o.x,o.y),x=(a-left)/scale,y=(b-top)/scale;
   if(x<0||x>c.clientWidth||y<0||y>c.clientHeight)continue;
   g.save();g.translate(left,top);g.scale(scale,scale);
   g.font='600 13px system-ui';g.textAlign='center';g.textBaseline='middle';
   const lines=[''];
   for(const ch of m.text.replace(/\s+/gu,' ')){
     if(g.measureText(lines.at(-1)+ch).width>152){
       if(lines.length===3){lines[2]=lines[2].slice(0,-2)+'…';break}
       lines.push('');
     }
     lines[lines.length-1]+=ch;
   }
   const w=Math.max(42,...lines.map(t=>g.measureText(t).width+24)),h=lines.length*17+10;
   const u=Math.max(6,Math.min(c.clientWidth-w-6,x-w/2));
   let v=y-62/scale-h;
   if(v<6)v=y+23;
   for(const r of placed)if(u<r.u+r.w&&u+w>r.u&&v<r.v+r.h+6&&v+h+6>r.v)v=r.v-h-7;
   if(v>=5&&v+h<c.clientHeight){
     placed.push({u,v,w,h});
     const tx=Math.max(u+14,Math.min(u+w-14,x)),ty=v<y?v+h:v;
     g.globalAlpha=Math.min(1,(m.until-clock)/350);
     g.fillStyle=o.player?'#fff1c8':'#e0fffa';g.strokeStyle='#352634';g.lineWidth=1.6;
     g.beginPath();g.roundRect(u,v,w,h,11);g.stroke();g.fill();
     g.beginPath();g.moveTo(tx-6,ty);g.lineTo(tx,ty+(v<y?8:-8));g.lineTo(tx+6,ty);g.stroke();g.fill();
     g.fillStyle='#192e39';lines.forEach((t,i)=>g.fillText(t,u+w/2,v+14+i*17));
   }
   g.restore();
 }
}
