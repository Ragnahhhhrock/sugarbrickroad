const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1000,height:855},deviceScaleFactor:2});
await p.goto('file:///home/user/promo/site/logo-animated.svg');
await p.waitForTimeout(800);
await p.evaluate(()=>{const s=document.documentElement;s.setAttribute('width','1000');s.setAttribute('height','855');s.style.background='transparent';s.pauseAnimations();});
for(let i=0;i<144;i++){await p.evaluate(t=>document.documentElement.setCurrentTime(t),i/30);
 await p.screenshot({path:`frames/logoanim/${String(i).padStart(4,'0')}.png`,omitBackground:true});}
await b.close();})();
