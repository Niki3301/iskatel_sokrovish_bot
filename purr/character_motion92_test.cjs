const assert=require('node:assert/strict');
const {readFileSync}=require('node:fs');
const vm=require('node:vm');
const source=readFileSync('ember/character-pack.js','utf8');
const frames=n=>Array.from({length:4},(_,i)=>[n+i*10,0,10,20,5,20]);
const sample={idle:frames(0),walk:frames(100),attack:frames(200),dodge:frames(300),guard:frames(400),hurt:frames(500)};
const reverse=Object.fromEntries(Object.entries(sample).map(([m,t])=>[m,t.map(f=>[f[0]+700,...f.slice(1)])]));
const elements=Object.fromEntries(['characterLook','testSpritesBadge','testSpritesNotice'].map(n=>[n,{}]));
const local={getItem:()=>'test',setItem:()=>{}};
const manifest={schema:1,actors:{hero:{file:'test.webp',scale:1,smoothing:true,right:sample,left:reverse}}};
let data=manifest;
class Image {
 set src(v){this.naturalWidth=1450;this.naturalHeight=20;queueMicrotask(()=>this.onload())}
}
const runtime={Image,dirty:false,$:n=>elements[n],localStorage:local,fetch:async()=>({ok:true,json:async()=>data})};
const pack=vm.runInNewContext(source+'\ncharacterPack',runtime);
const phase=(...values)=>Object.fromEntries(['attack','hurt','dodge','guard','walking','gait','clock'].map((k,i)=>[k,values[i]]));
const expect=(args,mode,elapsed)=>assert.deepEqual(Array.from(pack.motion(phase(...args))),[mode,elapsed]);
async function run(){
 pack.setup();
 await new Promise(resolve=>setImmediate(resolve));
 assert.equal(elements.testSpritesBadge.hidden,false);
 let chosen;
 const canvas={save(){},restore(){},scale(x){assert.equal(x,-1)},drawImage(_,x){chosen=x}};
 const draw=(mode,time,dir=1)=>{assert.equal(pack.draw(canvas,'hero',dir,mode,time,32),true);return chosen};
 for(const [mode,start,period] of [['attack',200,320],['dodge',300,320],['guard',400,360],['hurt',500,170]]){
  assert.equal(draw(mode,0),start);
  assert.equal(draw(mode,period/2),start+20);
  assert.equal(draw(mode,period-1),start+30);
  assert.equal(draw(mode,period*2),start+30);
 }
 assert.equal(draw('walk',0),100);assert.equal(draw('walk',61),110);assert.equal(draw('walk',241),100);
 assert.equal(draw('attack',0,-1),900);
 assert.equal(draw('__proto__',0),0);
 assert.equal(canvas.imageSmoothingEnabled,true);
 expect([10,-5,-5,-5,false,0,800],'attack',10);
 expect([10,14,9,7,false,0,800],'hurt',14);
 expect([10,-1,9,7,false,0,800],'dodge',9);
 expect([321,-1,320,40,false,0,800],'guard',40);
 expect([321,170,320,-40,true,90,800],'walk',90);
 expect([320,170,320,360,false,0,800],'idle',800);
 elements.characterLook.value='classic'; elements.characterLook.onchange();
 assert.equal(pack.draw(canvas,'hero',1,'idle',0,32),false);
 assert.equal(elements.testSpritesBadge.hidden,true);
 console.log('Frame windows, one-shot animations, loops, directions, smoothing and fallback passed.');
}
run().catch(e=>{console.error(e);process.exitCode=1});
