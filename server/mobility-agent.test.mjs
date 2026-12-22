import {test} from 'node:test';
import assert from 'node:assert/strict';
import {guidedPlan,executePlan,answerQuestion} from './mobility-agent.mjs';
test('all eight seasons reconcile to validated count',async()=>{const r=await executePlan(guidedPlan('How has ridership changed since 2018?'));assert.equal(r.rows.length,8);assert.equal(r.rows.reduce((s,v)=>s+v.value,0),23079509);});
test('June year comparison',async()=>{const r=await executePlan(guidedPlan('Compare June 2024 with June 2025.'));assert.equal(r.rows.length,2);assert.equal(r.rows[0].value,469132);});
test('station ranking is ordered',async()=>{const r=await executePlan(guidedPlan('Which stations lost the most bikes in June 2025?'));assert.equal(r.rows.length,8);assert.ok(r.rows.every((x,i)=>x.value>=0&&(!i||x.value<=r.rows[i-1].value)));});
test('named station comparison',async()=>{const r=await executePlan(guidedPlan('Compare Kaivopuisto and Laivasillankatu in 2025.'));assert.equal(r.rows.length,2);});
test('validation',async()=>{const r=await executePlan(guidedPlan('How accurate is the Python model?'));assert.equal(r.rows[0].value,17.74);});
test('unavailable model yields explicit fallback',async()=>{const r=await answerQuestion('What is live bike inventory?', {chat:{completions:{create:async()=>{throw Error()}}}});assert.equal(r.rows.length,0);assert.equal(r.mode,'Guided fallback');});
test('forecast two actual tool calls, not fabricated figures',async()=>{let calls=0;const r=await executePlan(guidedPlan('Compare warm and rainy weather on 2027-06-15.'),async p=>{calls++;return {total:p.temperature*100,lower:1,upper:10000,activeStations:450}});assert.equal(calls,2);assert.deepEqual(r.rows.map(x=>x.value),[2200,1000]);});
test('follow-up passes bounded previous plan to model',async()=>{
 const previous=guidedPlan('Compare June 2024 with June 2025.');
 const next={...previous,month:7};
 const r=await answerQuestion('What about July?',{chat:{completions:{create:async request=>{
 const payload=JSON.parse(request.messages[1].content);
 assert.equal(payload.previous[0].plan.month,6);
 assert.equal(payload.question,'What about July?');
 return {choices:[{message:{content:JSON.stringify(next)}}]};
 }}}},[{question:'Compare June 2024 with June 2025.',plan:previous}]);
 assert.equal(r.mode,'AI tool selection');assert.equal(r.plan.month,7);assert.equal(r.rows.length,2);
});
