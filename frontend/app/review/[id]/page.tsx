"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api, DocDetail } from "@/lib/api";

const FIELDS = [
  ["invoice_number", "Invoice number"],
  ["invoice_date", "Date (YYYY-MM-DD)"],
  ["seller_name", "Seller"],
  ["seller_gstin", "Seller GSTIN"],
  ["buyer_name", "Buyer"],
  ["buyer_gstin", "Buyer GSTIN"],
  ["subtotal", "Subtotal"],
  ["cgst", "CGST"],
  ["sgst", "SGST"],
  ["igst", "IGST"],
  ["total_amount", "Total"],
];

const NUMBER_FIELDS = ["subtotal", "cgst", "sgst", "igst", "total_amount"];

export default function ReviewPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [doc, setDoc] = useState<DocDetail | null>(null);
  const [form, setForm] = useState<Record<string, any>>({});
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    api.document(Number(id)).then((data) => {
      setDoc(data);
      setForm(data.extraction?.fields ?? {});
    });
  }, [id]);

  async function handleSave() {
    setSaving(true);
    // empty box means null, number boxes become real numbers
    const cleaned: Record<string, any> = { ...form };
    for (const [key] of FIELDS) {
      const value = cleaned[key];
      if (value === "" || value === undefined) cleaned[key] = null;
      else if (NUMBER_FIELDS.includes(key)) cleaned[key] = Number(value);
    }
    await api.submitReview(Number(id), cleaned);
    router.push("/review");
  }

  if (!doc) return <p className="text-slate-500">Loading...</p>;

  const confidence = doc.extraction?.confidence ?? {};

  return (
    <div className="mx-auto max-w-2xl">
      <h1 className="text-2xl font-bold">Review: {doc.name}</h1>

      {doc.extraction?.issues.map((issue, i) => (
        <p key={i} className="mt-3 rounded-lg bg-amber-50 px-4 py-2 text-sm text-amber-800">
          ⚠ {issue.message}
        </p>
      ))}

      <div className="mt-6 grid gap-4 sm:grid-cols-2">
        {FIELDS.map(([key, label]) => {
          const unsure = (confidence[key] ?? 0) < 0.8;
          return (
            <label key={key} className="block">
              <span className="text-sm font-medium text-slate-600">
                {label} {unsure && <span className="text-amber-600">· check this</span>}
              </span>
              <input
                value={form[key] ?? ""}
                onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                className={`mt-1 w-full rounded-lg border px-3 py-2 outline-none focus:ring-2 focus:ring-indigo-400 ${
                  unsure ? "border-amber-400 bg-amber-50" : "border-slate-300 bg-white"
                }`}
              />
            </label>
          );
        })}
      </div>

      <button
        onClick={handleSave}
        disabled={saving}
        className="mt-8 w-full rounded-xl bg-indigo-600 py-3 font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
      >
        {saving ? "Saving..." : "Save and approve"}
      </button>
    </div>
  );
}