// Evolution v5. Filenames in the supplied archive disagree with the actual rows.
// hero <- monsters_a, groups a/b/c/d <- hero/monsters_c/monsters_d/monsters_b.
const hdImages=new Map(),hdSounds=Object.create(null);
const classicArt=new URLSearchParams(location.search).get('classic')==='1';
// Only mark a sheet ready after decode. Back off failed URLs instead of keeping a
// permanently empty slot or retrying from every draw call.
const textureJobs=new Map();
function requestSheet(id,ready){
 if(textureJobs.has(id))return;
 let attempt=0;
 function load(){
  const image=new Image();
  textureJobs.set(id,image);
  if(!id.startsWith('hd_'))art.set(id,image);
  image.decoding='async';
  if(id.startsWith('hd_motion_')||id.startsWith('mid_'))image.fetchPriority='low';
  const timer=setTimeout(failed,12000);
  function failed(){
   clearTimeout(timer);
   image.onload=image.onerror=null;
   if(art.get(id)===image)art.delete(id);
   if(attempt++<3){
    setTimeout(load,[350,1400,4500][attempt-1]);
   }else{
    setTimeout(()=>{textureJobs.delete(id);dirty=true},30000);
   }
  }
  image.onerror=failed;
  image.onload=()=>{
   clearTimeout(timer);
   if(!image.naturalWidth)return failed();
   ready(image);textureJobs.delete(id);dirty=true;
  };
  image.src='ember/'+id+'.webp'+(attempt?'?retry='+attempt:'');
 }
 load();
}
function hdAsset(key){
 if(key!=='coast'&&key!=='forms'&&(classicArt||quality==='low'))return null;
 if(!hdImages.has(key)){
  if(key==='sounds'){
   hdImages.set(key,null);
   const tag=document.createElement('script');
   tag.src='ember/hd_sounds.js';
   tag.onload=()=>tag.remove();
   tag.onerror=()=>{tag.remove();setTimeout(()=>hdImages.delete(key),4000)};
   document.head.appendChild(tag);
  }else requestSheet('hd_'+key,img=>registerHD(key,img));
 }
 return hdImages.get(key);
}
function registerHD(key,img){
 let source=img;
 if(key==='hero'){
  source=document.createElement('canvas');
  source.width=img.width;source.height=img.height;
  const ctx=source.getContext('2d');
  ctx.drawImage(img,0,0);
  const pixels=ctx.getImageData(0,0,img.width,img.height),d=pixels.data;
  for(let i=3;i<d.length;i+=4)d[i]=(d[i]-221)*11;
  ctx.putImageData(pixels,0,0);
  source.addEventListener('contextrestored',()=>{if(hdImages.get(key)===source){hdImages.delete(key);dirty=true}});
 }
 if(key==='coast')paper56=null;
 hdImages.set(key,source);dirty=true;
}
function hdFrame(ctx,key,row,col,x,y,size,anchor=.93){
 const src=hdAsset(key);if(!src)return false;
 const w=src.width/(key==='environment'||key==='ui'?4:8),h=src.height/4;
 const left=Math.round(w*col),top=Math.round(h*row);
 ctx.drawImage(src,left+2,top+2,Math.round(w*(col+1))-left-4,Math.round(h*(row+1))-top-4,x-size/2,y-size*anchor,size,size);
 return true;
}
function hdCat(ctx,size,slot,half,hurt=false){
 const step=2*(slot-4)+Number(half);
 let row=0,col=reduced?0:Math.floor(clock/150)%8;
 if(!reduced){
   if(hurt){row=3;col=5}
   else if(slot>=12){row=3;col=[0,1,2,3,4,4,3,0][step-16]}
   else if(slot>=4){row=running?2:1;col=step%8}
 }
 return hdFrame(ctx,'hero',row,col,0,0,size*.98);
}
function hdBeast(index,size,moving=false,attack=0,alert=false,phase=null){
 if(!(index>=0&&index<16))return false;
 if(!classicArt&&quality!=='low')return creature53(index,size,moving,attack,alert,phase);
 const col=reduced?0:attack>0?Math.round(4+3*attack):alert?4:moving?(phase===null?Math.floor(clock/82)%8:Math.floor(phase*8)%8):[0,1,2,1][Math.floor(clock/235+index)%4];
 return hdFrame(g,'abcd'[index>>2],index%4,col,0,0,size);
}
function hdPlant(row,x,y,size){
 const f=reduced?0:Math.floor(clock/(row<2?135:480))%4;
 return hdFrame(g,'environment',row,f,x,y,size);
}
function hdAudio(id){
 hdAsset('sounds');
 if(classicArt||quality==='low'||!hdSounds[id])return null;
 const data=Uint8Array.from(atob(hdSounds[id]),ch=>ch.charCodeAt(0));
 return audio.decodeAudioData(data.buffer).catch(()=>null);
}
