const assert=require('node:assert/strict');
const {create,validate,blank}=require('./account.js');
const id='00000000-0000-4000-8000-000000000001';
const config={url:'https://test.supabase.co',key:'sb_publishable_test',mode:'email_otp_pilot'};
let rows=[],requests=[],clock=1000,conflict=false;
const respond=(data,status=200)=>({ok:status>=200&&status<300,status,text:async()=>data===null?'':JSON.stringify(data)});
const mock=async(url,opts)=>{
 const path=url.slice(config.url.length);requests.push({path,method:opts.method,headers:opts.headers});
 if(path==='/auth/v1/otp')return respond({});
 if(path==='/auth/v1/verify'||path==='/auth/v1/token?grant_type=password')return respond({access_token:'test-token',refresh_token:'not-stored',expires_in:60,user:{id}});
 if(path==='/auth/v1/user')return respond({id,email_confirmed_at:'2026-12-10T00:00:00Z',is_anonymous:false});
 if(path.startsWith('/auth/v1/logout'))return respond(null,204);
 assert.equal(opts.headers.Authorization,'Bearer test-token');
 if(opts.method==='GET')return respond(rows);
 if(opts.method==='POST'||opts.method==='PATCH'){if(conflict)return respond([]);const b=JSON.parse(opts.body);rows=[{revision:b.revision,payload:b.payload}];return respond(rows);}
 if(opts.method==='DELETE'){const old=rows;rows=[];return respond(old);}
 throw Error('Unexpected request');
};
(async()=>{
 assert.throws(()=>create({...config,key:'sb_secret_not_allowed'}),/configuration/);
 assert.throws(()=>validate({...blank(),records:{}}),/groups/);
 const a=create(config,mock,()=>clock);
 assert.equal(a.active(),false);
 await assert.rejects(a.save(blank()),/expired/);
 await a.send('student@example.invalid');
 assert.equal(requests[0].headers.Authorization,undefined);
 let r=await a.verify('student@example.invalid','123456');
 assert.equal(r.exists,false);assert.equal(a.active(),true);
 const s=blank();s.revision=1;s.records.task['0']={name:'Transcript'};s.events.push({sequence:1,time:'2026-12-10T00:00:00Z',kind:'task',id:'0',action:'completed'});
 assert.equal(await a.save(s),1);
 assert.equal((await a.read()).snapshot.records.task['0'].name,'Transcript');
 assert.equal(await a.save(s),2);
 assert.ok(requests.some(x=>x.path.includes('revision=eq.1')&&x.method==='PATCH'));
 conflict=true;await assert.rejects(a.save(s),/changed/);conflict=false;
 await a.remove();assert.equal(rows.length,0);
 await a.signOut();assert.equal(a.active(),false);
 await a.verify('student@example.invalid','123456');clock+=61000;await assert.rejects(a.save(s),/expired/);
 assert.throws(()=>validate({...s,records:{...s.records,ml:{'1':{name:'x',source:'javascript:alert(1)'}}}}),/source/);
 const pw=create({...config,mode:'email_password_pilot'},mock,()=>clock);
 await assert.rejects(pw.send('student@example.invalid'),/not enabled/);
 await assert.rejects(a.password('student@example.invalid','fake-test-password'),/not enabled/);
 await pw.password('student@example.invalid','fake-test-password');
 assert.equal(pw.active(),true);
 assert.ok(requests.some(x=>x.path==='/auth/v1/token?grant_type=password'&&!x.headers.Authorization));
 await pw.signOut();
 console.log('Account client tests passed: verification, authorization header, cloud save/read/delete, revision conflict, expiry and schema validation.');
})().catch(e=>{console.error(e);process.exitCode=1});
