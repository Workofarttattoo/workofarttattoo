const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const source = fs.readFileSync('woa-booking-submit.js', 'utf8');
async function scenario(mode) {
  let listener, status, events = [], requests = [], timer, cleared = [];
  const mk = () => ({textContent:'',classList:{remove(){}},setAttribute(){},appendChild(){},href:''});
  const button = {textContent:'Send request',disabled:false,insertAdjacentElement(_,node){status=node;}};
  const form = {id:'woa-form-piercing',dataset:{},getAttribute(){return 'https://formsubmit.co/test@example.test';},
    querySelector(){return button;},checkValidity(){return true;},setAttribute(){},removeAttribute(){},
    addEventListener(_,fn){listener=fn;}};
  const doc = {getElementById(id){return id==='woa-booking-app'?{}:id==='woa-form-piercing'?form:null;},
    createElement:mk,createTextNode:s=>s,dispatchEvent:e=>events.push(e)};
  const ctx = {document:doc,window:{},AbortController,CustomEvent:class{constructor(type,opts){this.type=type;this.detail=opts.detail;}},
    FormData:class {get(){return '';} forEach(fn){fn('piercing','service_type');fn('unused','_next');}},
    Date,Math,JSON,Error};
  Object.assign(ctx.window,{FormData:ctx.FormData,AbortController,sessionStorage:{removeItem:k=>cleared.push(k)},
    setTimeout:fn=>{timer=fn;return 1;},clearTimeout(){},
    fetch:(url,opts)=>{requests.push({url,opts}); if(mode==='timeout') return new Promise((resolve,reject)=>opts.signal.addEventListener('abort',()=>reject(new Error('timeout'))));return Promise.resolve({ok:mode!=='500',status:mode==='500'?500:200,json:async()=>({success:mode==='ok'?'true':false})});}});
  vm.runInNewContext(source,ctx);
  const pending = listener({preventDefault(){}});
  assert.equal(button.disabled,true);
  assert.match(status.textContent,/Sending/);
  await listener({preventDefault(){}});
  assert.equal(requests.length,1);
  if(mode==='timeout')timer();
  await pending;
  assert.equal(requests[0].url,'https://formsubmit.co/ajax/test@example.test');
  assert.equal(JSON.parse(requests[0].opts.body)._next,undefined);
  assert.equal(cleared.length,1);
  if(mode==='ok'){assert.equal(events.length,1);assert.equal(button.disabled,true);assert.match(status.textContent,/request was sent/);}
  else{assert.equal(events.length,0);assert.equal(button.disabled,false);assert.match(status.textContent,/couldn't confirm/);}
}
(async()=>{for(const mode of ['ok','500','timeout','unconfirmed'])await scenario(mode); console.log('Booking AJAX tests passed: success, duplicate prevention, HTTP 500, timeout, unconfirmed provider response.');})().catch(e=>{console.error(e);process.exitCode=1;});
