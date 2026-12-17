// Evolution v5. Filenames in the supplied archive disagree with the actual rows.
// hero <- monsters_a, groups a/b/c/d <- hero/monsters_c/monsters_d/monsters_b.
const hdImages=new Map(),hdSounds=Object.create(null);
const classicArt=new URLSearchParams(location.search).get('classic')==='1';
function hdAsset(key){
 if(key!=='coast'&&key!=='forms'&&(classicArt||quality==='low'))return null;
 if(!hdImages.has(key)){
   hdImages.set(key,null);
   const tag=document.createElement('script');
   tag.src='ember/hd_'+key+'.js';
   tag.onload=tag.onerror=()=>tag.remove();
   document.head.appendChild(tag);
 }
 return hdImages.get(key);
}
function registerHD(key,url){
 const img=new Image();
 img.onload=()=>{
   let source=img;
   if(key==='hero'){
     // Suppress translucent cream matte once, never during the animation loop.
     source=document.createElement('canvas');
     source.width=img.width;source.height=img.height;
     const ctx=source.getContext('2d');
     ctx.drawImage(img,0,0);
     const pixels=ctx.getImageData(0,0,img.width,img.height),d=pixels.data;
     for(let i=3;i<d.length;i+=4)d[i]=(d[i]-221)*11;
     ctx.putImageData(pixels,0,0);
     hdAsset('ui');
   }
   hdImages.set(key,source);dirty=true;
 };
 img.src=url;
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
function hdBeast(index,size,moving=false,attack=0,alert=false){
 if(!(index>=0&&index<16))return false;
 if(!classicArt&&quality!=='low')return creature53(index,size,moving,attack,alert);
 const col=reduced?0:attack>0?Math.round(4+3*attack):alert?4:moving?Math.floor(clock/82)%8:[0,1,2,1][Math.floor(clock/235+index)%4];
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
