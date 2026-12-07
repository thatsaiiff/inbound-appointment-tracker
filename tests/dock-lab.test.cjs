const {readFileSync}=require('node:fs');
const assert=require('node:assert/strict');
const test=require('node:test');
const vm=require('node:vm');
const html=readFileSync('public/dock-lab.html','utf8');
const script=html.match(/<script id="dock-lab-script">([\s\S]*?)<\/script>/)[1];
class Element {
  constructor(tag){this.tag=tag;this.textContent='';this.value='';this.childNodes=[];this.events={};}
  append(...nodes){if(this.tag==='select'&&this.childNodes.length===0&&nodes[0])this.value=nodes[0].value;this.childNodes.push(...nodes);}
  replaceChildren(...nodes){this.childNodes=nodes;}
  addEventListener(type,handler){this.events[type]=handler;}
  fire(type){this.events[type]();}
}
function fixture() {
  const nodes=new Map();
  for(const id of ['case','slot','hold-reason','book','hold','reset','brief','facts','slots','activity','feedback']){
    const n=new Element(['case','slot','hold-reason'].includes(id)?'select':'div');
    if(id==='slot'||id==='hold-reason') n.append(new Element('option'));
    nodes.set(id,n);
  }
  const doc={getElementById:id=>nodes.get(id),createElement:tag=>new Element(tag)};
  const api=vm.runInNewContext(script+'\ndockLab();',{document:doc});
  const get=id=>nodes.get(id);
  return {api,get,pick:id=>{get('case').value=id;get('case').fire('change');},book:id=>{get('slot').value=id;get('book').fire('click');},hold:id=>{get('hold-reason').value=id;get('hold').fire('click');}};
}
test('new booking and occupied-slot guard',()=>{
  const {get,book}=fixture();
  book('A2');assert.match(get('feedback').textContent,/already booked/);
  book('A1');assert.match(get('feedback').textContent,/Booked TR-101/);
  assert.match(get('activity').childNodes[0].textContent,/A1/);
});
test('invalid rebooking keeps original; valid rebooking releases it',()=>{
  const {get,pick,book}=fixture();
  pick('TR-102');
  book('A3');assert.match(get('feedback').textContent,/blocked/);
  book('B1');assert.match(get('feedback').textContent,/Wrong facility/);
  assert.match(get('slots').childNodes[1].childNodes[4].textContent,/TR-102/);
  book('A4');assert.match(get('feedback').textContent,/Rebooked TR-102/);
  assert.equal(get('slots').childNodes[1].childNodes[4].textContent,'Available');
  assert.match(get('slots').childNodes[3].childNodes[4].textContent,/TR-102/);
});
test('document hold, capacity hold, and reset',()=>{
  const {get,pick,book,hold}=fixture();
  pick('TR-103');book('A5');assert.match(get('feedback').textContent,/Paperwork not cleared/);
  hold('documents');assert.match(get('feedback').textContent,/Held TR-103/);
  pick('TR-104');book('A6');assert.match(get('feedback').textContent,/too short/);
  book('A7');assert.match(get('feedback').textContent,/after the shipment cutoff/);
  hold('capacity');assert.match(get('feedback').textContent,/site scheduler/);
  get('reset').fire('click');
  assert.equal(get('case').value,'TR-101');
  assert.equal(get('activity').childNodes[0].textContent,'No changes yet.');
});
test('ETA, cutoff, unload and dock type rules check actual duration',()=>{
  const {api}=fixture();
  const state=api.initial();
  assert.match(api.book(state,'TR-102','A1').message,/estimated arrival/);
  assert.match(api.book(state,'TR-102','A5').message,/Dock type/);
  assert.equal(api.book(state,'TR-102','A4').ok,true); // 12:15 exactly meets cutoff.
  assert.equal(api.hold(state,'TR-102','capacity').ok,false);
});
