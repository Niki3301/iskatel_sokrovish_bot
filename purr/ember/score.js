// «Огни на воде» • original 6/8 score. AudioContext time freezes with the game.
let audio=null,master=null,soundOn=false,concert=null;
function soundSetup(){
 for(const id of ['music','effects','ambience581']){
   const el=$(id);
   try{el.value=localStorage.getItem('purr.'+id)??el.value}catch{}
   el.oninput=()=>{
    try{localStorage.setItem('purr.'+id,el.value)}catch{}
    if(concert)concert.mix();
   };
 }
 $('sound').onclick=async()=>{
  try{
   if(!audio){
    audio=new (window.AudioContext||window.webkitAudioContext)();
    concert=createConcert(audio);
   }
   soundOn=!soundOn;
   if(soundOn&&!paused){
    hdAsset("sounds");
    await audio.resume();
    if(!soundOn||paused)return;
    concert.start();
    if(!$('dialogue').hidden)say(+$('dialogue').dataset.actor);
   }else{
    concert.stop();await audio.suspend();
   }
   $('sound').innerHTML=glyph(soundOn?'on':'off');
   $('sound').setAttribute('aria-pressed',String(soundOn));
  }catch(e){soundOn=false;concert?.stop();$('sound').textContent='Звук недоступен'}
 };
}
function createConcert(ctx){
 const out=ctx.createDynamicsCompressor();
 out.threshold.value=-14;out.knee.value=14;out.ratio.value=5;out.connect(ctx.destination);
 const bus=(to,level)=>{const b=ctx.createGain();b.gain.value=level;b.connect(to);return b};
 master=bus(out,0);
 const music=bus(out,0),ambience=bus(out,0);
 function mix(){
  ambience.gain.setTargetAtTime(+$('ambience581').value/100,ctx.currentTime,.08);
  music.gain.setTargetAtTime(+$('music').value/100,ctx.currentTime,.026);
  master.gain.setTargetAtTime(+$('effects').value*.008,ctx.currentTime,.026);
 }
 mix();
 const delay=ctx.createDelay(1);
 delay.delayTime.value=.425;bus(delay,.23).connect(delay);
 const wet=bus(music,.26);delay.connect(wet);
 const wave=partials=>ctx.createPeriodicWave(new Float32Array(partials.length),Float32Array.from(partials));
 const harp=wave([0,1,.46,.25,.16,.06,.018,.02]),reed=wave([0,1,.13,.16,.032,.017]),strings=wave([0,1,.44,.3,.19,.12,.08,.05,.03]);
 const hiss=ctx.createBuffer(1,ctx.sampleRate*3,ctx.sampleRate),d=hiss.getChannelData(0);
 for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1;
 function pan(node,p,to){
   if(!ctx.createStereoPanner){node.connect(to);return}
   const stereo=ctx.createStereoPanner();stereo.pan.value=p;node.connect(stereo);stereo.connect(to);
 }
 function env(node,to,at,peak,attack,len,p=0,echo=false){
   const v=ctx.createGain();node.connect(v);pan(v,p,to);
   if(echo)v.connect(delay);
   v.gain.setValueAtTime(0,at);v.gain.linearRampToValueAtTime(peak,at+attack);
   v.gain.exponentialRampToValueAtTime(.00001,at+len);
 }
 function note(at,hz,len,amp,w,p=0,to=music,end=hz,attack=.008,echo=false){
   const src=ctx.createOscillator();
   if(w)src.setPeriodicWave(w);
   src.frequency.setValueAtTime(hz,at);
   if(end!==hz)src.frequency.exponentialRampToValueAtTime(end,at+len*.66);
   env(src,to,at,amp,attack,len,p,echo);src.start(at);src.stop(at+len+.01);
 }
 function brush(at,from,end,len,amp,p,to=master){
   const src=ctx.createBufferSource(),filter=ctx.createBiquadFilter();
   src.buffer=hiss;filter.type='bandpass';filter.Q.value=1.3;
   filter.frequency.setValueAtTime(from,at);filter.frequency.exponentialRampToValueAtTime(end,at+len*.72);
   src.connect(filter);env(filter,to,at,amp,len*.21,len,p);src.start(at,Math.random());src.stop(at+len);
 }
 function accent(id,p=0,offset=0){
   if(!soundOn||paused||ctx.state!=='running')return;
   const t=ctx.currentTime+offset;
   if(id==='critical'){
    brush(t,2600,420,.15,.28,p);note(t,128,.29,.26,null,p,master,46);
    note(t+.035,1320,.31,.095,harp,p,master,760);
   }else if(id==='hit'||id==='attack'){
    brush(t,690,4200,.23,.27,-p);
    note(t+.064,151,.34,.32,null,p,master,43);
    brush(t+.064,2100,310,.21,.38,p);
   }else if(id==='block'){
    note(t,186,.22,.21,null,p,master,84);
    [640,1019,1590,2108].forEach((h,i)=>note(t,h,.75-i*.11,.11/(1+i),null,p,master,h*.985));
    brush(t,5900,1800,.108,.31,p);
   }else if(id==='dodge'){
    brush(t,410,2380,.25,.33,-.72);brush(t+.056,1770,410,.29,.24,.72);
   }else if(id==='step'){
    const rock=['city','ice','under','ancient'].includes(s?.region);
    brush(t,rock?2400:700,400,.11,.17,p);brush(t+.152,rock?2600:1350,170,.12,.13,-p);
   }else if(id==='loot'||id==='portal'){
    [523.25,659.25,784,1174.66,1568].forEach((h,i)=>note(t+i*.079,h*(id==='portal'?.5:1),1.45,.105,harp,i*.3-.6,master));
    brush(t,540,6800,.66,.07,0);
   }else if(id==='alert'){
    note(t,115,.53,.17,strings,p,master,58,.056);brush(t,220,670,.58,.31,p);
   }else if(id==='tap')note(t,828,.135,.067,harp,p,master,624);
 }
 const call=voice581(ctx,brush,note,reed,strings);
 const air=ambience581(ctx,ambience,note,brush,reed,harp,strings);
 const chords=[[50,57,62,66,69],[45,52,59,64,69],[47,54,62,66,71],[43,50,59,62,69],
   [50,57,64,66,69],[45,52,61,64,69],[43,50,59,62,66],[45,52,57,62,64]];
 const melody=[[78,0,76,74,0,0],[0,71,73,76,0,0],[74,0,0,69,0,71],[67,0,0,0,0,0],
  [0,69,74,78,0,81],[76,0,73,0,0,69],[71,0,74,0,76,0],[69,0,0,0,0,0]];
 const hz=n=>440*2**((n-69)/12);
 let step=0,next=0,timer=null;
 function play(t){
   const beat=step%6,bar=Math.floor(step/6)%8,phrase=Math.floor(step/48)%4;
   const fight=!!s&&(!effectQuiet()||s.embers.lane!==null||performance.now()-attackAt<3400);
   const cave=['ash','under','forbidden'].includes(s?.region);
   const transpose=cave?-5:s?.region==='ice'?5:0;
   const chord=chords[(bar+(phrase===2?4:0))%8];
   if(!beat){
    air(t,fight);
    note(t,hz(chord[0]-12+transpose),3.7,.123,strings,-.14,music,undefined,.29);
    note(t,hz(chord[1]+transpose),3.9,.065,reed,.37,music,undefined,.43);
    if(fight||cave)brush(t,280,60,.9,.36,-.3,music);
    if(!cave&&!fight&&bar%3===0){
     brush(t,590,1200,1.88,.058,.41,ambience);

    }
   }
   if(fight){
    if(s.hp<=35||nearestWild()?.elite){
      if(beat%2===0)note(t,hz(chord[0]-12),.34,.16,strings,.26,music,56,.015);
      brush(t+.08,680,106,.17,.19,-.45,music);
    }
    note(t,beat%3?161:97,.39,beat%3?.073:.24,null,-.24,music,beat%3?82:42);
    brush(t+.138,4400,790,.105,.12,.43,music);
   }
   const h=hz(transpose+chord[[0,2,3,1,4,2][beat]]);
   if(fight||phrase!==3||beat%3===0)note(t,h,1.65,.102,harp,beat%2?.45:-.45,music,h*.998,.009,true);
   const key=melody[bar][beat];
   if(key&&phrase!==2&&!fight){
    const f=hz(key+transpose-(phrase===1?12:0));
    note(t,f*.989,1.44,.084,reed,.19,music,f*1.007,.088,true);
    note(t+.04,f*2,.61,.012,null,-.12,music,f*1.996,.1);
   }
   step++;return fight?.229:.294;
 }
 function effectQuiet(){return packSafe(s)||!nearestWild()}
 function schedule(){
   if(paused||!soundOn||ctx.state!=='running')return;
   if(next<ctx.currentTime)next=ctx.currentTime+.027;
   while(next<ctx.currentTime+.25)next+=play(next);
 }
 return {accent,mix,call,ambience,start(){if(timer!==null)return;schedule();timer=setInterval(schedule,115)},
  stop(){clearInterval(timer);timer=null},get step(){return step},get music(){return music}};
}
document.addEventListener('click',e=>{
 if(e.target.closest('nav button,#atelier,#shopClose,#foldGoal,#zoom'))concert?.accent('tap');
});
