export type Parsed = { kind:string; title:string; amount?:number; unit?:string; category?:string; occurred_at:string; payload:Record<string,unknown> };
const norm=(s:string)=>s.toLocaleLowerCase('uz-UZ').replace(/[’‘`]/g,"'").replace(/\s+/g,' ').trim();
const dateFor=(s:string)=>{const parts=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Tashkent',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date()).split('-');const d=new Date(Number(parts[0]),Number(parts[1])-1,Number(parts[2]));if(/\bkecha\b/.test(s))d.setDate(d.getDate()-1);return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}T12:00:00+05:00`;};
const amountOf=(s:string)=>{const m=s.match(/(\d+(?:[.,]\d+)?)\s*(million|mln|ming|тыс|k|so'm|sum|uzs)?/i); if(!m)return undefined; let n=Number(m[1].replace(',','.')); const u=(m[2]||'').toLowerCase(); if(['million','mln'].includes(u))n*=1_000_000; else if(['ming','тыс','k'].includes(u))n*=1_000; return n;};
export function parseMessage(raw:string,cupMl=250):Parsed[]{
 const s=norm(raw), at=dateFor(s), amount=amountOf(s), out:Parsed[]=[];
 const prayers:[RegExp,string][]=[[/bomdod|fajr/,'fajr'],[/peshin|zuhr/,'dhuhr'],[/asr/,'asr'],[/shom|mag'rib|maghrib/,'maghrib'],[/xufton|isha/,'isha']];
 const prayer=prayers.find(([r])=>r.test(s));
 if(prayer){const qaza=/qazo|qada/.test(s); const missed=/ulgurmadim|o'qimadim|oqimadim|qazo bo'ldi|qazo boldi/.test(s); out.push({kind:qaza?'prayer_qaza':missed?'prayer_missed':'prayer',title:`${prayer[1]} namozi`,occurred_at:at,category:'prayer',payload:{prayer:prayer[1],status:qaza?'qaza_completed':missed?'missed':'completed',original_text:raw}}); return out;}
 if(/qarz/.test(s)&&amount){const borrowed=/oldim|olgan|qarzdorman/.test(s);out.push({kind:borrowed?'debt_borrowed':'debt_lent',title:raw,amount,unit:'UZS',category:'debt',occurred_at:at,payload:{direction:borrowed?'borrowed':'lent'}});return out;}
 if(amount&&/(so'm|sum|uzs|ming|mln|million|pul|xarajat|sarfladim|ketdi|ishlatdim|oldim|stipendiya|maosh)/.test(s)) {const income=/(daromad|maosh|stipendiya|ish haqi|pul oldim|topdim)/.test(s);out.push({kind:income?'income':'expense',title:raw,amount,unit:'UZS',category:/ovqat|osh|non|taom/.test(s)?'food':/transport|taksi|yo'l/.test(s)?'transport':'other',occurred_at:at,payload:{currency:'UZS'}});return out;}
 if(/suv|stakan/.test(s)){const ml=/\d+\s*ml/.test(s)?Number(s.match(/\d+/)?.[0]):(Number(s.match(/\d+/)?.[0]||1)*cupMl);out.push({kind:'water',title:raw,amount:ml,unit:'ml',category:'water',occurred_at:at,payload:{estimated:!(/\d+\s*ml/.test(s))}});return out;}
 if(/yedim|ichdim|nonushta|tushlik|kechki ovqat/.test(s)){out.push({kind:'food',title:raw,amount,unit:'portion',category:'meal',occurred_at:at,payload:{nutrition_status:'provisional',calories_kcal:null,source:'needs_food_database'}});return out;}
 if(/qadam|yurdim|suzdim|mashq|yugurdim/.test(s)){out.push({kind:'activity',title:raw,amount,unit:/qadam/.test(s)?'steps':/km|kilometr/.test(s)?'km':'minutes',category:'activity',occurred_at:at,payload:{}});return out;}
 if(/biologiya|kimyo|arab|ingliz|rus tili|matematika|shug'ullandim|test ishladim|o'qidim/.test(s)){out.push({kind:'study',title:raw,amount,unit:/soat/.test(s)?'hours':'minutes',category:'study',occurred_at:at,payload:{subject:(s.match(/biologiya|kimyo|arab|ingliz|rus tili|matematika/)||['study'])[0]}});return out;}
 if(/uxladim|uyg'ondim|uygondim/.test(s)){out.push({kind:'sleep',title:raw,occurred_at:at,category:'sleep',payload:{}});return out;}
 if(/ertaga|soat \d|vazifa|eslat|dars bor/.test(s)){out.push({kind:'task',title:raw,occurred_at:at,category:'planner',payload:{reminder_requested:/eslat|eslatma|eslatib/.test(s)}});return out;}
 return out;
}
