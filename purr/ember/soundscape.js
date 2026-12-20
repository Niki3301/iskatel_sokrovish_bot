// Pitches, formants, durations and spacing are different for every patrol species.
// All envelopes share the existing mixer and AudioContext, including its pause clock.
const calls581=[
 [249,106,810,.46,2],[97,61,420,.29,3],[3270,1580,5400,.09,4],[1140,1660,5700,.46,1],
 [118,42,255,.62,2],[1060,380,1950,.74,2],[360,174,1080,.18,2],[180,365,520,.76,1],
 [430,79,3150,.35,3],[3400,1730,3900,.12,3],[555,139,710,.44,2],[786,460,1640,.21,2]
];
function voice581(ctx,brush,note,reed,strings){
 return (id,pan,hit=false)=>{
   if(!audioReady()||!calls581[id])return;
   const [base,end,noise,dur,count]=calls581[id],at=ctx.currentTime+.012;
   for(let j=0;j<count;j++){
     const t=at+j*dur*.66,pitch=(hit?.77:1)*(1-j*.064);
     const level=(id===3||id===2?.014:base>1300?.029:.079)/(1+j*.37);
     note(t,base*pitch,dur,level,id===5||id===9?reed:strings,pan,master,end*pitch,.024);
     if(base<700)note(t,base*1.043*pitch,dur*.93,level*.46,reed,pan,master,end*.91,.015);
     brush(t,noise,noise*(id===3?.85:.41),dur*.87,id===3?.24:.14,pan,master);
   }
 };
}
const air581=[
 [980,1840,0],[650,2360,1],[440,1230,0],[1260,658,2],[235,97,3],[2900,1568,4],
 [1250,788,5],[285,392,6],[1830,990,0],[390,494,4],[835,1318,2],[1640,1760,4]
];
function ambience581(ctx,channel,note,brush,reed,harp,strings){
 let phrase=0;
 return function(t,fight){
   if(!s||!realm)return;
   const [wind,hz,kind]=air581[zones.indexOf(s.region)]||air581[0];
   const p=Math.sin(phrase*2.39)*.66,night=s.journey?.dark;
   const amp=fight?.036:.095;
   brush(t,wind,wind*(night?.58:1.55),2.05,amp,p,channel);
   const nearby=id=>{const a=s.journey?.places[id];return a&&Math.hypot(s.x-a[0],s.y-a[1])<3};
   if(!fight){
     if(kind===5||cell56(s.x,s.y)==='='||s.x>=25&&s.x<=31){
       brush(t,640,1530,1.94,.145,-.6,channel);
       brush(t+.55,1650,530,1.43,.101,.63,channel);
     }
     if(nearby('smith')||kind===2&&phrase%4===0){
       for(const n of [1,2.77,3.8])note(t+.16,hz*n,.87,.038/n,null,p,channel,hz*n*.99);
     }else if(kind===3||Math.abs(s.x)+Math.abs(s.y)<3){
       for(let i=0;i<5;i++)brush(t+i*.27,2400+i*213,570,.063,.17,-.35,channel);
     }else if(kind===4||kind===6){
       if(phrase%2===0)note(t,hz,1.85,.034,harp,p,channel,hz*1.012,.077);
       if(kind===6)note(t+.41,hz*2,.24,.048,null,-p,channel,hz*1.2);
     }else if(night){
       for(let i=0;i<4;i++)note(t+i*.143,3280,.108,.021,null,p,channel,3530,.04);
     }else if(phrase%2===0){
       for(let i=0;i<3;i++)note(t+i*.18,hz*(1+i*.11),.21,.034,reed,p,channel,hz*(i===1?.88:1.46),.036);
     }
   }else if(nearestWild()?.elite){
     note(t,74,1.12,.14,strings,-.26,channel,47,.09);
     brush(t+.44,156,62,.45,.27,.25,channel);
   }
   phrase++;
 };
}

// A soft, continuous blend along the walk from the Cradle through the Old Arch.
// This is an audio-only zone: no collision, trigger or progression data.
function landscapeMix120(hero){
 if(hero?.region!=='cradle')return [0,0,1];
 const q=hero.rain?.quarter;
 if(q&&!['roof','market','forge'].includes(q))return [0,0,1];
 const x=hero.x+(hero.sx||0)/1000,y=hero.y+(hero.sy||0)/1000;
 const chapel=Math.min(1,Math.max(0,(6-Math.hypot(x-10,y-12))/4));
 const arch=Math.min(1,Math.max(0,(5-Math.hypot(x-12,y-14))/3));
 const u=q?1:Math.max(chapel,arch),ruin=u*u*(3-2*u);
 return [1-ruin,ruin,0];
}
function landscapeAir120(ctx,buses,note,brush,harp){
 let aim=[0,0,1],gustAt=0,stoneAt=0,bellAt=0,atRuin=false,bells=0,windParts=0,stoneParts=0;
 const gains=[buses.outdoor.gain,buses.ruin.gain,buses.legacy.gain];
 function tick(hero,quiet,enabled){
   const t=ctx.currentTime,weights=landscapeMix120(hero);
   weights.forEach((v,i)=>{
     if(Math.abs(v-aim[i])>=.02||v!==aim[i]&&(v===0||v===1)){
       gains[i].setTargetAtTime(v,t,.31);
       aim[i]=v;
     }
   });
   // Muted/in-combat transitions update the blend without scheduling new sounds.
   const deep=weights[1]>.62;
   if(enabled&&deep&&!atRuin)bellAt=Math.max(bellAt,t+.70);
   atRuin=enabled&&deep;
   if(!enabled||!quiet)return;
   if(weights[0]>.05&&t>=gustAt){
     ++windParts;gustAt=t+5.4;
     brush(t+.025,585,990,1.9,.053,-.32,buses.outdoor);
     brush(t+.24,1130,770,1.38,.027,.28,buses.outdoor);
   }
   if(weights[1]>.05&&t>=stoneAt){
     ++stoneParts;stoneAt=t+5.9;
     brush(t+.025,310,535,1.90,.043,-.27,buses.ruin);
     brush(t+.44,870,340,1.37,.023,.24,buses.ruin);
   }
   if(deep&&t>=bellAt){
     ++bells;bellAt=t+13.5;
     // Near-silent metallic tail: detuned upper partials, not an FX notification.
     [246.94,617.6,1007.8].forEach((f,i)=>note(t+.02+i*.019,f,2.1-i*.50,[.031,.015,.006][i],i?null:harp,-.23+i*.15,buses.ruin,f*.997,.03));
   }
 }
 return {tick,reset(){atRuin=false},buses,get target(){return [...aim]},get cues(){return {bells,windParts,stoneParts,bellAt,gustAt,stoneAt}}};
}
