const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:430,height:932},deviceScaleFactor:3});
 await p.goto('http://localhost:8765/app/mp-018aa2f13082/index.html');
 await p.evaluate(()=>{});
 const st=JSON.parse(require('fs').readFileSync('st.json','utf8'));
 await p.evaluate(s=>localStorage.setItem('tq-morning-plan-v1',JSON.stringify(s)),st);
 await p.reload(); await p.waitForTimeout(800);
 const boxes=await p.evaluate(()=>{
   const out=[]; const all=[...document.querySelectorAll('*')];
   for(const L of ['A','B','C','D','E']){
     const el=all.find(e=>e.children.length===0 && e.textContent.trim().startsWith('Example '+L+' ·'));
     let c=el; while(c.parentElement && (c.parentElement.textContent.match(/Example [A-E] ·/g)||[]).length<2) c=c.parentElement;
     const r=c.getBoundingClientRect(); out.push({x:r.x,y:r.y+scrollY,w:r.width,h:r.height,cls:c.className});
   } return out;});
 console.log(JSON.stringify(boxes));
 for(let i=0;i<5;i++){const r=boxes[i]; await p.screenshot({path:`card${i}.png`,fullPage:true,clip:{x:r.x,y:r.y,width:r.w,height:r.h}});}
 // header crop
 await p.screenshot({path:'head.png',clip:{x:0,y:0,width:430,height:boxes[0].y}});
 await b.close();
})();
