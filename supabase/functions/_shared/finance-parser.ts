export type ParsedFinance = { kind: "income" | "expense"; amount: number; category: string | null; description: string; occurred_on: string };
export type ParseResult = { records: ParsedFinance[]; clarify?: string; debtDetected: boolean };
const categories: Record<string, string[]> = {
  food: ["ovqat", "non", "gosht", "go'sht", "market", "restoran", "kafe", "tushlik", "nonushta", "choy", "meva", "sabzavot", "osh", "lag'mon", "somsa", "bozor"],
  transport: ["transport", "taksi", "avtobus", "metro", "benzin", "yo'l", "yol"],
  education: ["kitob", "kurs", "oqish", "o'qish", "maktab", "universitet", "daftar", "repetitor", "dars"],
  shopping: ["kiyim", "poyabzal", "do'kon", "dokon"], health: ["dori", "shifokor", "apteka", "davolan", "kasalxona"],
  entertainment: ["kino", "oyin", "o'yin", "konsert", "teatr"], family: ["oila", "ota", "ona", "aka", "opa", "singil", "uka", "bola"],
};
const norm = (s: string) => s.toLowerCase().replace(/[ʻʼ‘’`´]/g, "'").replace(/\s+/g, " ").trim();
function categoryFor(text: string): string { for (const [key, words] of Object.entries(categories)) if (words.some(w => text.includes(w))) return key; return "other"; }
export function parseFinanceMessage(input: string, today: string): ParseResult {
  const text = norm(input);
  if (/\bqarz\b|qarzim|qarzga/.test(text)) return { records: [], debtDetected: true };
  const match = text.match(/(?<!\d)(\d{1,3}(?:[ \u00a0]\d{3})+|\d+(?:[.,]\d+)?)(?:\s*(mingta|ming|mln|million|millon|k|so'm|som|sum|uzs))?\b/);
  if (!match) return { records: [], clarify: /ishlatdim|sarfladim|to'ladim|xarajat/.test(text) ? "Qancha pul va nimaga ishlatdingiz?" : undefined, debtDetected: false };
  const after = text.slice((match.index || 0) + match[0].length).trim();
  if (/^(qadam|gramm|gr|g|kg|ml|litr|km|metr|daqiqa|minut|soat|bet|sahifa|ta|dona|stakan|kun|hafta|oy|yil|marta|savol|test)\b/.test(after)) return { records: [], debtDetected: false };
  const raw = match[1].replace(/[ \u00a0]/g, "").replace(",", ".");
  let amount = Number(raw);
  const unit = match[2] || "";
  if (["mingta", "ming", "k"].includes(unit)) amount *= 1000;
  if (["mln", "million", "millon"].includes(unit)) amount *= 1000000;
  if (!Number.isFinite(amount) || amount <= 0 || amount > 1e12) return { records: [], debtDetected: false };
  const income = /stipendiya|maosh|oylik|daromad|bonus|avans|pensiya|tushdi|topdim/.test(text);
  const expense = /ishlatdim|sarfladim|ketdi|to'ladim|xarajat|sotib|sarf/.test(text);
  const category = categoryFor(text);
  const buy = /oldim|olindi/.test(text);
  if (!unit && !income && !expense && !buy && !/pul|so'm/.test(text)) return { records: [], debtDetected: false };
  if (!income && !expense && category === "other" && !buy) return { records: [], clarify: "Bu pul tushumimi yoki xarajatmi?", debtDetected: false };
  const kind = income ? "income" : "expense";
  const day = /\bkecha\b/.test(text) ? new Date(new Date(`${today}T12:00:00+05:00`).getTime() - 86400000).toISOString().slice(0, 10) : today;
  return { records: [{ kind, amount, category: kind === "expense" ? category : null, description: input.trim().slice(0, 500), occurred_on: day }], debtDetected: false };
}
