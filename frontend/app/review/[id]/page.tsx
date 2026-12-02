"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { api, DocDetail } from "@/lib/api";
import { FIELDS } from "@/lib/fields";

export default function ReviewPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [doc, setDoc] = useState<DocDetail | null>(null);
  const [form, setForm] = useState<Record<string, any>>({});
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    api.document(Number(id)).then((data) => {
      setDoc(data);
      const start: Record<string, any> = { ...(data.extraction?.fields ?? {}) };
      // lists become "a, b, c" so they can be typed in one box
      for (const f of FIELDS[data.doc_type] ?? []) {
        if (f.kind === "list") start[f.key] = (start[f.key] ?? []).join(", ");
      }
      setForm(start);
    });
  }, [id]);

  async function handleSave() {
    if (!doc) return;
    setSaving(true);
    const cleaned: Record<string, any> = { ...form };
    for (const f of FIELDS[doc.doc_type] ?? []) {
      const value = cleaned[f.key];
      if (f.kind === "list") {
        cleaned[f.key] = String(value ?? "").split(",").map((s) => s.trim()).filter(Boolean);
      } else if (value === "" || value === undefined || value === null) {
        cleaned[f.key] = null; // empty box means null
      } else if (f.kind === "number") {
        cleaned[f.key] = Number(value);
      }
    }
    await api.submitReview(Number(id), cleaned);
    router.push("/review");
  }

  if (!doc) return <p className="text-slate-500">Loading...</p>;

  // classifier was unsure, so there is nothing to review yet
  if (!doc.extraction) {
    return (
      <div className="mx-auto max-w-xl rounded-xl bg-amber-50 p-6 text-amber-800">
        <p>{doc.error ?? "This document has not been read yet."}</p>
        <Link href={`/documents/${doc.id}`} className="mt-3 inline-block font-semibold underline">
          Go to the document page
        </Link>
      </div>
    );
  }

  const confidence = doc.extraction.confidence;
  const fieldList = FIELDS[doc.doc_type] ?? [];

  return (
    <div className="mx-auto max-w-2xl">
      <h1 className="text-2xl font-bold">Review: {doc.name}</h1>

      {doc.extraction.issues.map((issue, i) => (
        <p key={i} className="mt-3 rounded-lg bg-amber-50 px-4 py-2 text-sm text-amber-800">
          ⚠ {issue.message}
        </p>
      ))}

      <div className="mt-6 grid gap-4 sm:grid-cols-2">
        {fieldList.map(({ key, label }) => {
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