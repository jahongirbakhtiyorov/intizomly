import { getInitData } from './telegram';
const SUPABASE_URL=import.meta.env.VITE_SUPABASE_URL?.replace(/\/$/,'');
const SUPABASE_ANON_KEY=import.meta.env.VITE_SUPABASE_ANON_KEY;
export type RemoteEntry={id:string;kind:string;title:string;amount:number|null;unit:string|null;category:string|null;occurred_at:string;payload:Record<string,unknown>;source:string};
async function request<T>(path:string,init:RequestInit={}):Promise<T>{if(!SUPABASE_URL||!SUPABASE_ANON_KEY)throw new Error('Supabase URL yoki anon key sozlanmagan');const initData=getInitData();if(!initData)throw new Error('Mini App’ni Telegram ichidan oching.');const res=await fetch(`${SUPABASE_URL}/functions/v1/api${path}`,{...init,headers:{'Content-Type':'application/json',apikey:SUPABASE_ANON_KEY,Authorization:`tma ${initData}`,...(init.headers||{})}});if(!res.ok){const body=await res.text().catch(()=> '');throw new Error(`${res.status}: ${body}`);}return res.status===204?undefined as T:res.json();}
export const getEntries=()=>request<{entries:RemoteEntry[]}>('/entries');
export const saveEntries=(records:unknown[])=>request<{records:RemoteEntry[]}>('/entries',{method:'POST',body:JSON.stringify({records})});
export const deleteEntry=(id:string)=>request<void>(`/entries/${id}`,{method:'DELETE'});
export const getPrayerTimes=(city='Toshkent')=>request<{source:string;city:string;data:Record<string,unknown>}>(`/prayer/today?city=${encodeURIComponent(city)}`);
export const createReminder=(title:string,message:string,fire_at:string)=>request('/reminders',{method:'POST',body:JSON.stringify({title,message,fire_at})});


export type FinanceTransaction = {
  id: string;
  kind: "income" | "expense";
  amount: number;
  category: string | null;
  description: string;
  occurred_on: string;
};

export type FinanceMonth = {
  month: string;
  income: number;
  expense: number;
  difference: number;
  transactions: FinanceTransaction[];
};

export type NewTransaction = {
  kind: "income" | "expense";
  amount: string;
  category?: string;
  description: string;
};

export const getMonth = () => request<FinanceMonth>("/finance/month");
export const addTx = (transaction: NewTransaction) =>
  request<FinanceTransaction>("/finance/transactions", {
    method: "POST",
    body: JSON.stringify(transaction),
  });
export const deleteTx = (id: string) =>
  request<void>(`/finance/transactions/${encodeURIComponent(id)}`, { method: "DELETE" });
