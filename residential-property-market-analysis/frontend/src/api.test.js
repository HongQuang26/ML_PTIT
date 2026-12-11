import {test} from 'node:test';
import assert from 'node:assert/strict';
import {requestJSON, resolveApi, validPrediction} from './api.js';

test('API selection supports local development and explicit environment override', () => {
  assert.equal(resolveApi({hostname:'localhost', configured:''}), 'http://127.0.0.1:8000');
  assert.equal(resolveApi({hostname:'site', configured:'https://prod/', environment:'https://preview/'}), 'https://preview');
});
test('malformed or nonfinite predictions do not reach rendering', () => {
  const response={prediction:10, lower:0, upper:20, cqr:null, explanation:null, warnings:[]};
  assert.ok(validPrediction(response));
  assert.ok(!validPrediction({...response, prediction:NaN}));
  assert.ok(!validPrediction({...response, cqr:{lower:3,upper:2}}));
});
test('HTTP failures, cancellation and timeout produce useful errors', async t => {
  const original=globalThis.fetch;
  t.after(()=>{globalThis.fetch=original});
  globalThis.fetch=async()=>({ok:false,status:502,json:async()=>{throw new SyntaxError('HTML gateway page')}});
  await assert.rejects(requestJSON('/'),/Máy chủ chưa xử lý/);
  globalThis.fetch=async()=>({ok:false,status:422,json:async()=>({detail:'Năm xây dựng không hợp lệ.'})});
  await assert.rejects(requestJSON('/'),/Năm xây dựng/);
  globalThis.fetch=async(_url,{signal})=>new Promise((_resolve,reject)=>{
    const abort=()=>reject(new DOMException('aborted','AbortError'));
    if(signal.aborted)abort();else signal.addEventListener('abort',abort,{once:true});
  });
  await assert.rejects(requestJSON('/',{},5),/phản hồi quá lâu/);
  const controller=new AbortController();
  const request=requestJSON('/',{signal:controller.signal}); controller.abort();
  await assert.rejects(request,{name:'AbortError'});
});
