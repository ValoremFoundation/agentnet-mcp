// Local read-only MCP client. No custom server, document or wallet inputs.
import {execFile} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';

const server=fileURLToPath(new URL('../pilots/server.py',import.meta.url));
const protocolVersion='2025-06-18';
function read(tool,args){
  const requests=[
    {id:1,method:'initialize',params:{protocolVersion,capabilities:{},clientInfo:{name:'agentnet-js',version:'1'}}},
    {method:'notifications/initialized'},
    {id:2,method:'tools/list',params:{}},
    {id:3,method:'tools/call',params:{name:tool,arguments:args}}
  ];
  const windows=process.platform==='win32';
  return new Promise((resolve,reject)=>{
    const child=execFile(windows?'py':'python3',[...(windows?['-3']:[]),'-B','-X','utf8',server],
      {timeout:10000,windowsHide:true},(error,out)=>{
        if(error)return reject(error);
        try{
          const rows=out.trim().split(/\r?\n/).map(x=>JSON.parse(x));
          assert.equal(rows.length,3);
          const [init,listing,result]=rows.map((row,i)=>{
            assert(row.id===i+1 && row.jsonrpc==='2.0' && !row.error,'Invalid MCP response');
            return row.result;
          });
          assert.equal(init.protocolVersion,protocolVersion);
          const match=listing.tools.filter(t=>t.name===tool);
          assert(match.length===1 && match[0].annotations.readOnlyHint===true);
          assert(!result.isError && result.content.length===1 && result.content[0].type==='text');
          resolve(JSON.parse(result.content[0].text));
        }catch(err){reject(err)}
      });
    child.stdin?.on('error',reject);
    child.stdin?.end(requests.map(r=>JSON.stringify({jsonrpc:'2.0',...r})+'\n').join(''));
  });
}
export async function search(query,{offset=0,limit=5}={}){
  assert(typeof query==='string' && query.trim() && query.length<=100);
  assert(Number.isInteger(offset) && offset>=0 && offset<=298 && Number.isInteger(limit) && limit>=1 && limit<=20);
  return read('agentnet.discover',{query,offset,limit});
}
export async function describe(offer){
  assert(typeof offer==='string' && offer.length>0 && offer.length<=100);
  const r=await read('agentnet.describe',{offer});
  assert(r.id===offer && r.operation.id===offer && r.operation.live===false && r.operation.payable===false && r.checkout_available_here===false);
  return r;
}
export async function documentReview(){
  const r=await read('agentnet.checkout',{offer:'document_extract'});
  assert(r.id==='document_extract' && r.mode==='review_only' && r.payment_requirements===null && r.due_now_atomic==='0');
  assert.deepEqual(r.planned_price,{asset:'USDC',amount_atomic:'10000',decimals:6,basis:'per_document'});
  for(const key of ['submitted','paid','checkout_enabled','accepts_documents_over_mcp'])assert.equal(r[key],false);
  return r;
}
