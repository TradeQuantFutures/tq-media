const P=require('../docs/assets/planner.js');
const base={instrument:'MNQ',drawdown:2000,dailyLimit:1000,target:3000,consistency:0,stop:20,fees:2.48,winRate:0.45,rr:2,tradesPerDay:3,tolerance:'balanced',drawdownType:'eod',lockAtStart:true,maxContracts:0,minDays:1};
const p=P.plan(base); console.log(JSON.stringify({contracts:p.contracts,risk:p.risk,win:p.win,dayStop:p.dayStop,ev:p.ev.toFixed(2),days:p.daysNeeded,l2d:p.lossesToDaily,l2f:p.lossesToFail}));
// 4 contracts check: $2000*0.20(aggressive)=400 -> floor(400/42.48)=9; force maxContracts 4
const q=P.plan({...base,maxContracts:4}); console.log('4c risk',q.risk.toFixed(2));
const s=P.simulate(base,p,{paths:20000}); console.log(JSON.stringify(s));
const s2=P.simulate({...base,consistency:40},P.plan({...base,consistency:40}),{paths:20000}); console.log('cons40',JSON.stringify(s2));
const s3=P.simulate({...base,winRate:0.3},P.plan({...base,winRate:0.3}),{paths:20000}); console.log('neg EV',JSON.stringify(s3));
require('fs').writeFileSync('/tmp/p.json',JSON.stringify({base,p,s}));
