/* iCAPP pilot authentication: Supabase REST, memory-only sessions, explicit cloud save. */
(function(root){
'use strict';
const KINDS=['ml','program','task','demo','advisor'];
const copy=x=>JSON.parse(JSON.stringify(x));
const blank=()=>({schema:1,revision:0,records:Object.fromEntries(KINDS.map(k=>[k,{}])),events:[]});
const object=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
function validate(s){
 if(!object(s)||s.schema!==1||!Number.isSafeInteger(s.revision)||s.revision<0||!object(s.records)||!Array.isArray(s.events)||s.events.length>1000)throw Error('Workspace format invalid.');
 if(Object.keys(s.records).length!==KINDS.length||!KINDS.every(k=>Object.hasOwn(s.records,k)&&object(s.records[k])))throw Error('Workspace record groups invalid.');
 for(const k of KINDS)for(const [id,v] of Object.entries(s.records[k])){
  const patterns={ml:/^\d{1,12}$/,program:/^\d{1,12}:\d{6}:[A-Za-z0-9]{1,2}$/,task:/^[0-5]$/,demo:/^\d{1,2}$/,advisor:/^[a-f0-9-]{36}$/i};
  if(!patterns[k].test(id)||!object(v)||typeof v.name!=='string'||v.name.length>500)throw Error('Invalid workspace record.');
  if(v.source!==undefined&&(typeof v.source!=='string'||!v.source.startsWith('https://')))throw Error('Invalid evidence source.');
 }
 for(const e of s.events)if(!object(e)||!Number.isSafeInteger(e.sequence)||e.sequence<1||e.sequence>s.revision||!KINDS.includes(e.kind)||typeof e.action!=='string'||typeof e.time!=='string'||typeof e.id!=='string')throw Error('Invalid review history.');
 if(new TextEncoder().encode(JSON.stringify(s)).length>240000)throw Error('Workspace exceeds the cloud size limit. Export and reduce its history first.');
 return copy(s);
}
function create(config,fetcher=fetch,now=()=>Date.now()){
 if(!/^https:\/\/[a-z0-9]+\.supabase\.co$/.test(config.url)||!/^sb_publishable_[A-Za-z0-9_-]+$/.test(config.key))throw Error('Account configuration invalid.');
 let token=null,user=null,expires=0,remoteRevision=null;
 function active(){return !!(token&&user&&now()<expires)}
 function clear(){token=null;user=null;expires=0;remoteRevision=null}
 async function req(path,method='GET',body,auth=false,prefer){
  if(auth&&!active())throw Error('Session expired. Sign in again.');
  const headers={apikey:config.key,'Content-Type':'application/json'};
  if(auth)headers.Authorization='Bearer '+token;
  if(prefer)headers.Prefer=prefer;
  const r=await fetcher(config.url+path,{method,headers,body:body===undefined?undefined:JSON.stringify(body),credentials:'omit',cache:'no-store',redirect:'error',signal:AbortSignal.timeout(20000)});
  if(!r.ok){if(r.status===401&&auth)clear();if(r.status===409)throw Error('Cloud workspace changed on another device. Reload the cloud copy before saving.');if(r.status===429)throw Error('Too many requests. Try again later.');throw Error('Account service rejected the request. Check your email, code or connection.');}
  const t=await r.text();return t?JSON.parse(t):null;
 }
 async function read(){
  const rows=await req('/rest/v1/student_workspaces?select=revision,payload&user_id=eq.'+encodeURIComponent(user.id),'GET',undefined,true);
  if(!Array.isArray(rows)||rows.length>1)throw Error('Unexpected cloud response.');
  if(!rows.length){remoteRevision=null;return {snapshot:blank(),exists:false};}
  const s=validate(rows[0].payload);
  if(!Number.isSafeInteger(rows[0].revision)||rows[0].revision<1)throw Error('Invalid cloud revision.');
  remoteRevision=rows[0].revision;return {snapshot:s,exists:true};
 }
 async function establish(d){
  if(!d||typeof d.access_token!=='string'||!Number.isFinite(d.expires_in)||d.expires_in<=0)throw Error('No verified session returned.');
  token=d.access_token;expires=now()+Math.min(d.expires_in,3600)*1000;
  user={id:d.user?.id};
  try{
   const u=await req('/auth/v1/user','GET',undefined,true);
   if(!u||!/^([a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12})$/i.test(u.id)||!u.email_confirmed_at||u.is_anonymous)throw Error('Verified email account required.');
   user={id:u.id};return await read();
  }catch(e){clear();throw e}
 }
 return {active,blank,validate,
 async password(email,password){
  if(config.mode!=='email_password_pilot')throw Error('Password pilot is not enabled.');
  if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)||email.length>254||typeof password!=='string'||password.length<1||password.length>1024)throw Error('Enter your email and password.');
  const d=await req('/auth/v1/token?grant_type=password','POST',{email,password});
  return establish(d);
 },
 async send(email){if(config.mode!=='email_otp_pilot')throw Error('Code sign-in is not enabled.');if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)||email.length>254)throw Error('Enter a valid email address.');await req('/auth/v1/otp','POST',{email,create_user:true});},
 async verify(email,code){
  if(config.mode!=='email_otp_pilot')throw Error('Code sign-in is not enabled.');
  if(!/^\d{6,8}$/.test(code))throw Error('Enter the verification code from your email.');
  const d=await req('/auth/v1/verify','POST',{email,token:code,type:'email'});
  return establish(d);
 },
 read,
 async save(snapshot){
  const payload=validate(snapshot);if(!active())throw Error('Session expired. Sign in again.');
  const next=(remoteRevision??0)+1;
  const body={revision:next,payload,updated_at:new Date(now()).toISOString()};
  const rows=remoteRevision===null?await req('/rest/v1/student_workspaces','POST',{...body,user_id:user.id},true,'return=representation'):await req('/rest/v1/student_workspaces?user_id=eq.'+encodeURIComponent(user.id)+'&revision=eq.'+remoteRevision,'PATCH',body,true,'return=representation');
  if(!Array.isArray(rows)||rows.length!==1||rows[0].revision!==next)throw Error('Cloud workspace changed on another device. Reload before saving.');
  remoteRevision=next;return next;
 },
 async remove(){
  if(!active())throw Error('Session expired. Sign in again.');
  if(remoteRevision===null)return;
  const rows=await req('/rest/v1/student_workspaces?user_id=eq.'+encodeURIComponent(user.id)+'&revision=eq.'+remoteRevision,'DELETE',undefined,true,'return=representation');
  if(!Array.isArray(rows)||rows.length!==1)throw Error('Cloud workspace changed. Reload before deleting.');remoteRevision=null;
 },
 async signOut(){try{if(active())await req('/auth/v1/logout?scope=local','POST',undefined,true)}finally{clear()}}
 };
}
root.ICAPPAccount={create,validate,blank};
if(typeof module!=='undefined')module.exports=root.ICAPPAccount;
})(typeof window!=='undefined'?window:globalThis);
