import { createClient } from "https://esm.sh/@supabase/supabase-js@2";
import { isOwner, verifyInitData } from "../_shared/telegram.ts";
import { parseMessage } from "../_shared/nlu.ts";
const cors={"Access-Control-Allow-Origin":"*","Access-Control-Allow-Headers":"authorization, apikey, content-type, x-client-info","Access-Control-Allow-Methods":"GET, POST, DELETE, OPTIONS"};
const json=(data:unknown,status=200)=>new Response(JSON.stringify(data),{status,headers:{...cors,"Content-Type":"application/json"}});
const dbClient=()=>createClient(Deno.env.get("SUPABASE_URL")!,Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!,{auth:{persistSession:false}});
function tashkentDate(){return new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());}
async function saveRecord(db:any,userId:string,r:any,source='miniapp',sourceRef?:string){
 const row={user_id:userId,kind:r.kind,title:String(r.title||'').slice(0,500),amount:r.amount??null,unit:r.unit??null,category:r.category??null,occurred_at:r.occurred_at||new Date().toISOString(),payload:r.payload||{},source,source_ref:sourceRef||null};
 const {data,error}=await db.from('activity_records').insert(row).select('*').single(); if(error)throw error;
 if(['income','expense'].includes(r.kind)&&r.amount>0){const {error:txErr}=await db.from('transactions').insert({user_id:userId,kind:r.kind,amount:r.amount,currency:'UZS',category:r.category||'other',description:r.title,occurred_on:(r.occurred_at||new Date().toISOString()).slice(0,10),source:source==='telegram'?'bot':'manual',raw_text:r.title,source_ref:sourceRef||null});if(txErr && txErr.code!=='23505')throw txErr;}
 if(['debt_lent','debt_borrowed'].includes(r.kind)&&r.amount>0){const person=String(r.payload?.person||'Noma’lum');const {error:de}=await db.from('debts').insert({user_id:userId,direction:r.kind==='debt_lent'?'lent':'borrowed',person,original_amount:r.amount,remaining_amount:r.amount,currency:'UZS',description:r.title,lent_or_borrowed_on:(r.occurred_at||new Date().toISOString()).slice(0,10)});if(de)throw de;}
 if(r.kind.startsWith('prayer')){const p=r.payload?.prayer;if(p){const status=r.kind==='prayer_qaza'?'qaza_completed':r.kind==='prayer_missed'?'missed':'completed';const {error:pe}=await db.from('prayer_logs').insert({user_id:userId,prayer:p,prayer_date:(r.occurred_at||new Date().toISOString()).slice(0,10),status,performed_at:status==='completed'||status==='qaza_completed'?new Date().toISOString():null,original_prayer_date:r.payload?.original_prayer_date||null,note:r.title});if(pe)throw pe;}}
 if(r.kind==='water'&&r.amount){const {error:we}=await db.from('water_entries').insert({user_id:userId,amount_ml:Math.round(r.amount),source});if(we)throw we;}
 if(r.kind==='food'){const {error:fe}=await db.from('food_entries').insert({user_id:userId,meal_type:'snack',food_name:r.title,quantity:r.amount||null,unit:r.unit||null,confidence:'provisional',source:'user_text',notes:'Nutrition qiymati tekshirilmagan; avtomatik taxmin sifatida ko‘rsatilmasin.'});if(fe)throw fe;}
 if(r.kind==='study'){const {error:se}=await db.from('study_sessions').insert({user_id:userId,subject:r.payload?.subject||'Boshqa',activity:'study',duration_minutes:r.unit==='hours'&&r.amount?Math.round(r.amount*60):r.amount||null,study_date:(r.occurred_at||new Date().toISOString()).slice(0,10),notes:r.title});if(se)throw se;}
 if(r.kind==='activity'){const {error:ae}=await db.from('activity_entries').insert({user_id:userId,activity_type:r.category||'general',steps:r.unit==='steps'?r.amount:null,distance_km:r.unit==='km'?r.amount:null,duration_minutes:r.unit==='minutes'?r.amount:null,quantity:r.amount||null,unit:r.unit||null,notes:r.title});if(ae)throw ae;}
 if(r.kind==='task'){const {error:te}=await db.from('tasks').insert({user_id:userId,title:r.title,status:'not_started',priority:'medium',category:'personal'});if(te)throw te;}
 return data;
}
Deno.serve(async(req)=>{
 if(req.method==='OPTIONS')return new Response('ok',{headers:cors});
 try{
  const auth=req.headers.get('authorization')||'';const token=auth.replace(/^tma\s+/,'');if(!token||token===auth)return json({error:'Telegram Mini App orqali oching'},401);
  const tg=await verifyInitData(token,Deno.env.get('BOT_TOKEN')||'',Number(Deno.env.get('INIT_DATA_MAX_AGE_SECONDS')||86400));if(!isOwner(tg.id))return json({error:'owner_only'},403);
  const db=dbClient();const {data:user,error:ue}=await db.from('users').upsert({telegram_id:tg.id,first_name:tg.first_name||'',username:tg.username||null,language:'uz',timezone:'Asia/Tashkent'},{onConflict:'telegram_id'}).select('id,telegram_id,first_name,language,timezone').single();if(ue||!user)throw ue||new Error('user unavailable');
  const url=new URL(req.url);const path=url.pathname.replace(/^\/functions\/v1\/api/,'').replace(/^\/api/,'')||'/';
  if(req.method==='GET'&&path==='/me')return json({id:user.telegram_id,first_name:user.first_name,language:user.language,timezone:user.timezone});
  if(req.method==='GET'&&path==='/entries'){const {data,error}=await db.from('activity_records').select('*').eq('user_id',user.id).order('occurred_at',{ascending:false}).limit(500);if(error)throw error;return json({entries:data||[]});}
  if(req.method==='POST'&&path==='/entries'){const body=await req.json();const records=Array.isArray(body.records)?body.records:[body];if(!records.length||records.length>20)return json({error:'records must contain 1-20 items'},400);const saved=[];for(const r of records){if(!r.kind||!r.title||String(r.title).length>500)return json({error:'invalid record'},400);saved.push(await saveRecord(db,user.id,r));}return json({records:saved},201);}
  const entryDel=path.match(/^\/entries\/([0-9a-f-]{36})$/i);if(req.method==='DELETE'&&entryDel){const {error}=await db.from('activity_records').delete().eq('id',entryDel[1]).eq('user_id',user.id);if(error)throw error;return new Response(null,{status:204,headers:cors});}
  if(req.method==='GET'&&path==='/prayer/today'){const city=url.searchParams.get('city')||'Toshkent';const safeCity=encodeURIComponent(city);const resp=await fetch(`https://islomapi.uz/api/present/day?region=${safeCity}`,{headers:{accept:'application/json'}});if(!resp.ok)throw new Error('Namoz vaqtlari manbasiga ulanib bo‘lmadi');const data=await resp.json();return json({source:'islom.uz calendar via islomapi.uz',city,data});}
  if(req.method==='POST'&&path==='/reminders'){const body=await req.json();const fireAt=new Date(body.fire_at);if(!body.title||!body.message||!Number.isFinite(fireAt.getTime())||fireAt.getTime()<Date.now()-60000)return json({error:'title, message and future fire_at required'},400);const {data,error}=await db.from('reminder_jobs').insert({user_id:user.id,title:String(body.title).slice(0,160),message:String(body.message).slice(0,1000),fire_at:fireAt.toISOString()}).select('*').single();if(error)throw error;return json(data,201);}
  if(req.method==='POST'&&path==='/finance/transactions'){
   const body=await req.json();
   const kind=body.kind;
   const amount=Number(String(body.amount??'').replace(/\s/g,'').replace(',','.'));
   const category=body.category?String(body.category):null;
   const description=String(body.description||'').slice(0,500);
   const allowedCategories=['food','transport','education','shopping','health','entertainment','family','other'];
   if(!['income','expense'].includes(kind)||!Number.isFinite(amount)||amount<=0||amount>9999999999999999|| (category&&!allowedCategories.includes(category)))return json({error:'invalid transaction'},400);
   const {data,error}=await db.from('transactions').insert({user_id:user.id,kind,amount,currency:'UZS',category:kind==='expense'?(category||'other'):null,description,occurred_on:tashkentDate(),source:'manual'}).select('id,kind,amount,category,description,occurred_on').single();
   if(error)throw error;
   return json(data,201);
  }
  const txDel=path.match(/^\/finance\/transactions\/([0-9a-f-]{36})$/i);
  if(req.method==='DELETE'&&txDel){
   const {error}=await db.from('transactions').update({deleted_at:new Date().toISOString()}).eq('id',txDel[1]).eq('user_id',user.id).is('deleted_at',null);
   if(error)throw error;
   return new Response(null,{status:204,headers:cors});
  }
  if(req.method==='GET'&&path==='/finance/month'){const month=url.searchParams.get('month')||tashkentDate().slice(0,7);if(!/^\d{4}-(0[1-9]|1[0-2])$/.test(month))return json({error:'invalid month'},400);const [y,m]=month.split('-').map(Number);const start=`${month}-01`,end=new Date(Date.UTC(y,m,1)).toISOString().slice(0,10);const {data,error}=await db.from('transactions').select('*').eq('user_id',user.id).is('deleted_at',null).gte('occurred_on',start).lt('occurred_on',end).order('occurred_on',{ascending:false});if(error)throw error;const txs=data||[];const income=txs.filter((x:any)=>x.kind==='income').reduce((a:number,x:any)=>a+Number(x.amount),0);const expense=txs.filter((x:any)=>x.kind==='expense').reduce((a:number,x:any)=>a+Number(x.amount),0);return json({month,income,expense,difference:income-expense,transactions:txs});}
  if(req.method==='POST'&&path==='/nlu/parse'){const body=await req.json();const records=parseMessage(String(body.text||''),Number(body.cup_size_ml)||250);return json({records,needs_clarification:records.length===0});}
  return json({error:'not found',path},404);
 }catch(e){console.error(e);return json({error:e instanceof Error?e.message:'internal error'},400);}
});
