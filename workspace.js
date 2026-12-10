/* Browser-only workspace. Not an immutable or authenticated audit trail. */
(function(root){
'use strict';
const KEY='icapp.workspace.v1',LIMIT=1000;
const empty=()=>({schema:1,revision:0,records:{ml:{},program:{},task:{},demo:{},advisor:{}},events:[]});
const copy=x=>JSON.parse(JSON.stringify(x));
function open(storage,notify=()=>{}){
 let state=empty(),mode='persistent',blocked=false;
 try{const raw=storage.getItem(KEY);if(raw){const data=JSON.parse(raw);if(data.schema!==1||!Number.isInteger(data.revision)||!Array.isArray(data.events)||!data.records||!Object.keys(state.records).every(k=>data.records[k]&&typeof data.records[k]==='object'&&!Array.isArray(data.records[k])))throw Error('Invalid workspace');state=data;}else{storage.setItem(KEY,JSON.stringify(state));}}
 catch(e){mode='memory';notify('Browser storage is unavailable or invalid. Changes are session-only. Existing stored records were not overwritten.');}
 function commit(next){if(blocked)throw Error('Workspace changed in another tab. Reload before editing.');if(mode==='persistent'){try{const current=JSON.parse(storage.getItem(KEY)||'null');if(!current||current.revision!==state.revision){blocked=true;throw Error('Workspace changed in another tab. Reload before editing.')}storage.setItem(KEY,JSON.stringify(next));}catch(e){notify('Workspace save failed. Export your history or reload before retrying.');throw e;}}state=next;}
 function record(kind,id,value,action,context={}){
   if(!Object.hasOwn(state.records,kind)||!(/^[A-Za-z0-9:_-]{1,100}$/).test(id))throw Error('Invalid record');
   if(state.events.length>=LIMIT)throw Error('History limit reached. Export then reset the workspace.');
   const next=copy(state),old=Object.hasOwn(next.records[kind],id)?next.records[kind][id]:null;
   if(value===null)delete next.records[kind][id];else next.records[kind][id]=copy(value);
   next.revision++;
   next.events.push({sequence:next.revision,time:new Date().toISOString(),kind,id,action,before:old,after:value===null?null:copy(value),context:copy(context)});
   commit(next);return copy(next);
 }
 return {snapshot:()=>copy(state),mode:()=>mode,record,
 reset(){if(blocked)throw Error('Reload before resetting.');const next=empty();next.revision=state.revision+1;commit(next);},
 changed(){blocked=true;notify('Workspace changed in another tab. Reload before editing.');}};
}
root.ICAPPWorkspace={open,KEY};
if(typeof module!=='undefined')module.exports={open,KEY};
})(typeof window!=='undefined'?window:globalThis);
