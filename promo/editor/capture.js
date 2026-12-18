// usage: node cap.js <segment> ; writes frames to frames/<segment>/0000.jpg at 30fps (1080x1920)
const {chromium}=require('playwright');const fs=require('fs');
const seg=process.argv[2];
const SEGS={
 home:{secs:5},
 runA:{level:1,secs:26,score:0},
 runB:{level:6,secs:20,score:11800},
 runC:{level:8,secs:24,score:16300},
 runD:{level:11,secs:24,score:29900},
 over:{level:9,secs:6,score:27450,over:true},
};
const S0=SEGS[seg];
(async()=>{
const out='frames/'+seg;fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:540,height:960},deviceScaleFactor:2});
await p.clock.install({time:new Date('2026-12-18T10:00:00')});
await p.goto('http://localhost:8080/');
await p.evaluate(()=>document.fonts.ready);
await p.clock.runFor(1500);
if(S0.level!=null){
  await p.evaluate(o=>{const X=__sbr;X.startGame('touch');
    if(o.level>0){X.S.level=o.level-1;X.S.prevLanes=null;X.nextLevel();}
    X.S.score=o.score;X.S.eaten=Math.round(o.score/90);X.S.bestCombo=24;
    if(o.combo)X.S.combo=o.combo;
    window.__bot=()=>{const S=X.S;if(S.phase==='play'&&S.teeth<5){S.teeth=5;}if(S.phase!=='play')return;let t=null;
      for(const b of S.bricks)if(b.st==='ride'&&b.p<1.04&&(!t||b.p>t.p)&&!(X.isBad(b.type)))t=b;
      if(!t)return;S.facing=t.lane;
      // don't chomp if a sour brick is further down the same lane
      const bad=S.bricks.some(b=>b.st==='ride'&&b.lane===t.lane&&X.isBad(b.type)&&b.p>t.p&&b.p<1.05);
      if(!bad&&t.p>0.84&&(window.__lc||0)<performance.now()-120){window.__lc=performance.now();X.chomp();}};
  },S0);
}
const N=Math.round(S0.secs*30);let acc=0;
for(let i=0;i<N;i++){
  if(S0.over&&i===45)await p.evaluate(()=>{__sbr.S.teeth=0;__sbr.gameOver();});
  for(let k=0;k<2;k++){await p.evaluate(()=>window.__bot&&__bot());const step=(i*2+k+1)*1000/60-acc;acc+=Math.round(step);await p.clock.runFor(Math.round(step));}
  await p.screenshot({path:`${out}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:90});
}
if(S0.over){ // share card images
  for(const story of [false,true]){
    const d=await p.evaluate(async s=>{const f=await __sbr.shareCard(s);return await new Promise(r=>{const fr=new FileReader();fr.onload=()=>r(fr.result);fr.readAsDataURL(f);});},story);
    fs.writeFileSync(`frames/sharecard${story?'_story':''}.`+(d.startsWith('data:image/png')?'png':'jpg'),Buffer.from(d.split(',')[1],'base64'));
  }
}
await b.close();console.log(seg,N,'frames');})();
