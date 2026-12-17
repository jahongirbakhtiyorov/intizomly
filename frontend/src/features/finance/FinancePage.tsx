import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowDownRight, ArrowUpRight, Plus, Trash2 } from "lucide-react";
import { useTranslation } from "react-i18next";
import { addTx, deleteTx, getMonth } from "../../lib/api";
import { formatDate, formatUZS } from "../../lib/format";

const CATEGORIES = ["food", "transport", "education", "shopping", "health", "entertainment", "family", "other"];

export default function FinancePage() {
  const { t } = useTranslation();
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const [kind, setKind] = useState<"expense" | "income">("expense");
  const [amount, setAmount] = useState("");
  const [category, setCategory] = useState("other");
  const [note, setNote] = useState("");
  const [formError, setFormError] = useState<string | null>(null);

  // Polling + refetch on focus keeps phone and desktop in step (realtime push comes later).
  const month = useQuery({ queryKey: ["month"], queryFn: () => getMonth(), refetchInterval: 5000, refetchOnWindowFocus: true });
  const refresh = () => qc.invalidateQueries({ queryKey: ["month"] });
  const add = useMutation({ mutationFn: addTx, onSuccess: () => { setAmount(""); setNote(""); setOpen(false); refresh(); } });
  const del = useMutation({ mutationFn: deleteTx, onSuccess: refresh });

  const submit = () => {
    const value = Number(amount.replace(/\s/g, "").replace(",", "."));
    if (!Number.isFinite(value) || value <= 0) return setFormError(t("finance.badAmount"));
    setFormError(null);
    add.mutate({ kind, amount: String(value), category: kind === "expense" ? category : undefined, description: note });
  };

  if (month.isLoading) return <div className="p-6 text-muted">{t("status.loading")}</div>;
  if (month.isError || !month.data) return <div className="p-6 text-danger">{t("finance.loadFailed")}</div>;
  const d = month.data;

  return (
    <div className="px-5 pt-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">{t("finance.title")}</h1>
        <button onClick={() => setOpen(!open)} className="flex h-10 items-center gap-1 rounded-full bg-accent px-4 text-sm font-medium text-white">
          <Plus size={18} /> {t("finance.add")}
        </button>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3">
        <div className="rounded-xl bg-surface p-4 shadow-card">
          <div className="text-sm text-muted">{t("finance.income")}</div>
          <div className="mt-1 text-lg font-semibold text-success">{formatUZS(d.income)}</div>
        </div>
        <div className="rounded-xl bg-surface p-4 shadow-card">
          <div className="text-sm text-muted">{t("finance.expense")}</div>
          <div className="mt-1 text-lg font-semibold">{formatUZS(d.expense)}</div>
        </div>
      </div>
      <div className="mt-3 rounded-xl bg-surface p-4 shadow-card">
        <div className="text-sm text-muted">{t("finance.difference")}</div>
        <div className="mt-1 text-lg font-semibold">{formatUZS(d.difference)}</div>
      </div>

      {open && (
        <div className="mt-4 rounded-xl bg-surface p-4 shadow-card">
          <div className="grid grid-cols-2 gap-2 rounded-md bg-surface-2 p-1 text-sm">
            {(["expense", "income"] as const).map((k) => (
              <button key={k} onClick={() => setKind(k)} className={`rounded-md py-2 ${kind === k ? "bg-surface font-medium shadow-card" : "text-muted"}`}>
                {t(`finance.${k}`)}
              </button>
            ))}
          </div>
          <input inputMode="decimal" value={amount} onChange={(e) => setAmount(e.target.value)} placeholder={t("finance.amount")}
            className="mt-3 w-full rounded-md border border-line bg-paper px-3 py-3 text-base outline-none focus:border-accent" />
          {kind === "expense" && (
            <select value={category} onChange={(e) => setCategory(e.target.value)} className="mt-3 w-full rounded-md border border-line bg-paper px-3 py-3 text-base">
              {CATEGORIES.map((c) => <option key={c} value={c}>{t(`finance.cat.${c}`)}</option>)}
            </select>
          )}
          <input value={note} onChange={(e) => setNote(e.target.value)} placeholder={t("finance.note")} maxLength={500}
            className="mt-3 w-full rounded-md border border-line bg-paper px-3 py-3 text-base outline-none focus:border-accent" />
          {formError && <p className="mt-2 text-sm text-danger">{formError}</p>}
          {add.isError && <p className="mt-2 text-sm text-danger">{t("finance.saveFailed")}</p>}
          <button onClick={submit} disabled={add.isPending} className="mt-3 w-full rounded-md bg-accent py-3 font-medium text-white disabled:opacity-60">
            {t("finance.save")}
          </button>
        </div>
      )}

      <h2 className="mb-2 mt-6 text-sm font-medium text-muted">{t("finance.transactions")}</h2>
      {d.transactions.length === 0 ? (
        <div className="rounded-xl bg-surface p-5 text-center text-muted shadow-card">{t("finance.empty")}</div>
      ) : (
        <ul className="divide-y divide-line rounded-xl bg-surface shadow-card">
          {d.transactions.map((tx) => (
            <li key={tx.id} className="flex items-center gap-3 px-4 py-3">
              <span className={`flex h-9 w-9 items-center justify-center rounded-full ${tx.kind === "income" ? "bg-success/15 text-success" : "bg-accent-soft text-accent"}`}>
                {tx.kind === "income" ? <ArrowUpRight size={18} /> : <ArrowDownRight size={18} />}
              </span>
              <div className="min-w-0 flex-1">
                <div className="truncate text-sm font-medium">{tx.description || (tx.category ? t(`finance.cat.${tx.category}`) : t("finance.income"))}</div>
                <div className="text-xs text-muted">{formatDate(tx.occurred_on)}{tx.category ? ` · ${t(`finance.cat.${tx.category}`)}` : ""}</div>
              </div>
              <div className={`text-sm font-semibold ${tx.kind === "income" ? "text-success" : ""}`}>
                {tx.kind === "income" ? "+" : "−"}{formatUZS(tx.amount)}
              </div>
              <button aria-label={t("finance.delete")} onClick={() => { if (window.confirm(t("finance.confirmDelete"))) del.mutate(tx.id); }}
                className="p-2 text-muted"><Trash2 size={16} /></button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
