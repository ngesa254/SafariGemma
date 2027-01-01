/* DOM contract smoke test. Exercises data/filter/export logic, not a browser renderer. */
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'../../site/benchmark.html'),'utf8');
const source=html.match(/<script>([\s\S]*?)<\/script>/)[1];
class Element{
 constructor(tag){this.tag=tag;this.children=[];this.value='';this.attributes={};this.handlers={};this.ownText='';this.files=[]}
 set textContent(v){this.ownText=String(v);this.children=[]}
 get textContent(){return this.ownText+this.children.map(v=>typeof v==='string'?v:v.textContent).join('')}
 get options(){return this.children}
 append(...v){this.children.push(...v)}
 replaceChildren(...v){this.ownText='';this.children=v}
 remove(i){this.children.splice(i,1)}
 setAttribute(k,v){this.attributes[k]=v}
 addEventListener(k,f){this.handlers[k]=f}
 click(){if(this.tag==='a') downloads.push(this.download);return this.handlers.click?.({target:this})}
}
const ids={};for(const m of html.matchAll(/id="([^"]+)"/g))ids[m[1]]=new Element('div');
for(const k of ['language','dataset','visibility']){ids[k]=new Element('select');const a=new Element('option');a.value=k==='visibility'?'all':'';ids[k].append(a);ids[k].value=a.value;}
const downloads=[];
let blob;
const context={document:{getElementById:k=>ids[k],createElement:t=>new Element(t),createTextNode:s=>s},structuredClone,Set,Array,Object,JSON,Number,String,Blob,URL:{createObjectURL:b=>{blob=b;return 'blob:test'},revokeObjectURL(){}},setTimeout:()=>{},console};
vm.runInNewContext(source,context);
assert.equal(ids.coverage.textContent,'0 / 6');
assert.equal(ids.scored.textContent,'0');
assert.equal(ids.body.children.length,6);
ids.language.value='Kiswahili';ids.language.handlers.change();assert.equal(ids.body.children.length,2);
ids.cer.click();assert.equal(ids.cer.attributes['aria-pressed'],'true');
ids.reset.click();assert.equal(ids.body.children.length,6);assert.equal(ids.wer.attributes['aria-pressed'],'true');
(async()=>{
 const d=JSON.parse(fs.readFileSync(path.join(__dirname,'../../site/benchmark-data.json'),'utf8'));
 d.rows[0].clips=12;d.rows[0].protocol='mock-test';d.rows[0].scores.e1={wer:23.1,cer:12.2,source:'test only; synthetic fixture never bundled in dashboard'};
 ids.import.files=[{name:'mock-only.json',size:1000,text:async()=>JSON.stringify(d)}];
 await ids.import.handlers.change({target:ids.import});
 assert.equal(ids.scored.textContent,'1');assert.equal(ids.coverage.textContent,'1 / 6');
 assert(ids.body.textContent.includes('23.10'));ids.cer.click();assert(ids.body.textContent.includes('12.20'));
 ids.export.click();assert.equal(downloads[0],'safarinjema-cer-benchmark.csv');
 assert((await blob.text()).includes('12.2'));
 d.rows[0].scores.e1.source='';
 ids.import.files=[{name:'invalid.json',size:1000,text:async()=>JSON.stringify(d)}];
 await ids.import.handlers.change({target:ids.import});assert(ids.detail.textContent.includes('Import rejected'));
 console.log('PASS - blank scores, filter, metric toggle, mock import, CSV export, evidence validation.');
})().catch(e=>{console.error(e);process.exitCode=1});
