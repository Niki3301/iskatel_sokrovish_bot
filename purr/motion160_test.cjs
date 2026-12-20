const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const source=fs.readFileSync(__dirname+'/ember/frontier.js','utf8');
vm.runInNewContext(source.slice(source.indexOf('// Visual-only actor tracks.'))+`
 const pt=(x,y)=>({x,y});
 const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-8,[a,b]);
 const first=retargetMotion160(null,pt(0,0),pt(1,0),0,1000,1,2.1);
 near(readMotion160(first,0).vx,0);near(readMotion160(first,1000).vx,0);
 near(readMotion160(first,1000).x,1);near(readMotion160(first,1500).x,1);
 let prev=0,maxStep=0;
 for(let t=0;t<=1000;t+=10){const p=readMotion160(first,t);assert.ok(p.x>=prev&&p.x<=1);maxStep=Math.max(maxStep,p.x-prev);prev=p.x;}
 const cutoff=620,at=readMotion160(first,cutoff);
 const next=retargetMotion160(first,pt(1,0),pt(2,0),cutoff,820,1,2.1);
 const swap=readMotion160(next,cutoff);
 near(at.x,swap.x);near(at.vx,swap.vx);near(at.distance,swap.distance);
 near(gaitMotion160(at,.17,.89).phase,gaitMotion160(swap,.17,.89).phase);
 assert.notEqual(gaitMotion160(at,motionSeed160('actor-01'),.89).phase,gaitMotion160(at,motionSeed160('actor-02'),.91).phase);
 const reversal=retargetMotion160(first,pt(1,0),pt(-.1,0),cutoff,800,-1,2.1);
 near(readMotion160(reversal,cutoff).x,at.x);near(readMotion160(reversal,cutoff).vx,0);
 assert.ok(readMotion160(reversal,cutoff+80).x<at.x);
 assert.equal(retargetMotion160(first,pt(1,0),pt(8,5),cutoff,900,1,2.1),null);
 assert.equal(separationMotion160(12,48,48,21),0);
 assert.ok(Math.abs(separationMotion160(12,47.99,48,21))<.00001);
 near(separationMotion160(0,0,48,21),0);
 console.log('Motion: max 10 ms step '+maxStep.toFixed(5)+' tile; endpoint speeds 0; contiguous position/velocity/gait; safe reversal, teleport cut, contact boundary.');
`,{assert,console});
