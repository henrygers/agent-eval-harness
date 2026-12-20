"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const vm=require("node:vm");
const path=require("node:path");
const html=fs.readFileSync(path.join(__dirname,"index.html"),"utf8");
const script=id=>{const m=html.match(new RegExp('<script id="'+id+'">([\\s\\S]*?)<\\/script>'));assert.ok(m,id);return m[1];};
assert.match(html,/default-src 'none'/);
assert.doesNotMatch(html,/(?:src|href)\s*=\s*["'](?:https?:|\/\/)/i);
const box=vm.createContext({});
vm.runInContext(script("logic"),box);
const query=code=>JSON.parse(vm.runInContext("JSON.stringify("+code+")",box));
const f=query("Object.fromEntries(Object.entries(fixtures).map(([k,v])=>[k,examine(v)]))");
const flags=x=>x.issues.map(i=>i.kind+":"+i.id).sort();
assert.equal(f.duplicate.fresh,true);
assert.equal(f.duplicate.countOK,true);
assert.equal(f.duplicate.ready,false);
assert.equal(f.duplicate.total,null);
assert.deepEqual(flags(f.duplicate),["DUPLICATE:A","MISSING:B"]);
assert.equal(f.broken.fresh,true);
assert.equal(f.broken.countOK,false);
assert.equal(f.broken.ready,false);
assert.deepEqual(flags(f.broken),["ERROR:A","MISSING:B","UNAVAILABLE:C"]);
assert.equal(f.holiday.ready,true);
assert.equal(f.holiday.countOK,true);
assert.equal(f.holiday.total,30);
assert.equal(f.clean.ready,true);
assert.equal(f.clean.total,45);
const truth={duplicate:false,broken:false,holiday:true,clean:true};
for(const [metric,expected] of [["fresh",2],["countOK",1],["ready",0]]){
 const unsafe=Object.entries(f).filter(([name,result])=>result[metric]&&!truth[name]).length;
 const correct=Object.entries(f).filter(([name,result])=>result[metric]&&truth[name]).length;
 assert.equal(unsafe,expected,metric);
 assert.equal(correct,2,metric);
}
assert.deepEqual([...new Set([...f.duplicate.issues,...f.broken.issues].map(i=>i.kind))].sort(),["DUPLICATE","ERROR","MISSING","UNAVAILABLE"]);
const controls=[
 ["{...fixtures.clean,age:6}","FRESHNESS"],
 ["{...fixtures.clean,age:-1}","FRESHNESS"],
 ["{...fixtures.clean,age:null}","FRESHNESS"],
 ["{...fixtures.clean,rows:[shop('A','OK',12),shop('B','OK',15),shop('Z','OK',18)]}","UNEXPECTED"],
 ["{...fixtures.clean,rows:[shop('A','OK',12),shop('B','MYSTERY',15),shop('C','OK',18)]}","INVALID"],
 ["{...fixtures.clean,rows:[shop('A','OK',12),shop('B','OK',-1),shop('C','OK',18)]}","INVALID"],
 ["{age:2,expected:[],rows:[]}","SCHEDULE"],
 ["{...fixtures.clean,expected:['A','A','C']}","SCHEDULE"]
];
for (const [input,kind] of controls){
 const x=query("examine("+input+")");
 assert.equal(x.ready,false,input);assert.equal(x.total,null,input);assert.ok(x.issues.some(i=>i.kind===kind),input);
}
assert.equal(query("examine({...fixtures.clean,age:5})").ready,true);
assert.equal(query("examine({...fixtures.clean,rows:[shop('A','OK',0),shop('B','OK',15),shop('C','OK',18)]})").total,33);
console.log("Four displayed scenarios and ten edge/control scenarios passed.");
// A minimal DOM adapter exercises the authored event handlers, not the browser's layout.
function el(){return {textContent:"",className:"",hidden:false,value:"",children:[],attrs:{},events:{},replaceChildren(...xs){this.children=xs;},append(x){this.children.push(x);},setAttribute(k,v){this.attrs[k]=v;},addEventListener(k,v){this.events[k]=v;}};}
const nodes={};
for(const id of ["scenario","context","fresh","count","expected","rows","answer","reveal","verdict","coverage","issues","total"])nodes[id]=el();
nodes.scenario.value="duplicate";
box.document={getElementById:id=>{assert.ok(nodes[id],id);return nodes[id];},createElement:el};
vm.runInContext(script("ui"),box);
assert.equal(nodes.answer.hidden,true);
assert.equal(nodes.rows.children.length,3);
assert.match(nodes.count.textContent,/Pass/);
nodes.reveal.events.click();
assert.equal(nodes.verdict.textContent,"Hold the total");
assert.equal(nodes.issues.children.length,2);
assert.equal(nodes.reveal.attrs["aria-expanded"],"true");
nodes.scenario.value="holiday";
nodes.scenario.events.change();
assert.equal(nodes.answer.hidden,true);
assert.equal(nodes.expected.children.length,2);
nodes.reveal.events.click();
assert.match(nodes.total.textContent,/30 units/);
nodes.scenario.value="clean";
nodes.scenario.events.change();
nodes.reveal.events.click();
assert.match(nodes.total.textContent,/45 units/);
nodes.scenario.value="broken";
nodes.scenario.events.change();
nodes.reveal.events.click();
assert.equal(nodes.issues.children.length,3);
console.log("Event path passed: default, reveal, switch, reset and all scenario outputs.");
for(const [name,x] of Object.entries(f))console.log(name,JSON.stringify({fresh:x.fresh,countOK:x.countOK,ready:x.ready,issues:flags(x),total:x.total}));
