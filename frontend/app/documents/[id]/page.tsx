"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { api, DocDetail, LineItem } from "@/lib/api";
import StatusBadge from "@/components/StatusBadge";
import { FIELDS, show } from "@/lib/fields";

export default function DocumentPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [doc, setDoc] = useState<DocDetail | null>(null);

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>;

    async function load() {
      const data = await api.document(Number(id));
      setDoc(data);
      // keep checking while the worker is still busy
      if (data.status === "queued" || data.status === "processing") {
        timer = setTimeout(load, 2000);
      }
    }
    load();
    return () => clearTimeout(timer);
  }, [id]);

  async function handleDelete() {
    if (!confirm("Delete this document?")) return;
    await api.remove(Number(id));
    router.push("/documents");
  }

  if (!doc) return <p className="text-slate-500">Loading...</p>;

  const result = doc.extraction;
  const items: LineItem[] = result?.fields.line_items ?? [];
  const fieldList = FIELDS[doc.doc_type] ?? [];
  const education: any[] = result?.fields.education ?? [];

  async function chooseType(type: string) {
    await api.setType(Number(id), type);
    window.location.reload(); // simplest way to restart the polling
  }

  return (
    <div>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">{doc.name}</h1>
          <p className="mt-1 text-sm text-slate-500">
            {doc.doc_type} · {doc.pdf_kind} file
          </p>
        </div>
        <StatusBadge status={doc.status} />
      </div>

      {(doc.status === "queued" || doc.status === "processing") && (
        <p className="mt-6 rounded-xl bg-blue-50 p-4 text-blue-700">
          Reading your document. This page updates by itself.
        </p>
      )}

      {doc.status === "failed" && (
        <p className="mt-6 rounded-xl bg-red-50 p-4 text-red-700">
          Could not process this file: {doc.error}
        </p>
      )}

      {doc.status === "needs_review" && (
        <div className="mt-6 flex items-center justify-between rounded-xl bg-amber-50 p-4 text-amber-800">
          <span>We are not fully sure about this one. Please check it.</span>
          <Link href={`/review/${doc.id}`} className="rounded-lg bg-amber-500 px-4 py-2 text-sm font-semibold text-white hover:bg-amber-600">
            Review now
          </Link>
        </div>
      )}

      {doc.doc_type === "auto" && doc.status === "needs_review" && (
        <div className="mt-6 rounded-xl bg-amber-50 p-4 text-amber-800">
          <p>{doc.error}</p>
          <div className="mt-3 flex gap-2">
            <button onClick={() => chooseType("invoice")} className="rounded-lg bg-amber-500 px-4 py-2 text-sm font-semibold text-white hover:bg-amber-600">
              It is an invoice
            </button>
            <button onClick={() => chooseType("resume")} className="rounded-lg bg-amber-500 px-4 py-2 text-sm font-semibold text-white hover:bg-amber-600">
              It is a resume
            </button>
          </div>
        </div>
      )}

      {result && (
        <>
          {result.issues.length > 0 && (
            <ul className="mt-6 space-y-2">
              {result.issues.map((issue, i) => (
                <li key={i} className="rounded-lg bg-amber-50 px-4 py-2 text-sm text-amber-800">
                  ⚠ {issue.message}
                </li>
              ))}
            </ul>
          )}

          <div className="mt-6 grid gap-3 sm:grid-cols-2">
            {fieldList.map(({ key, label, kind }) => {
              const score = result.confidence[key] ?? 0;
              return (
                <div key={key} className="rounded-xl bg-white p-4 ring-1 ring-slate-200">
                  <p className="text-xs uppercase tracking-wide text-slate-400">{label}</p>
                  <p className="mt-1 font-medium">{show(result.fields[key], kind)}</p>
                  <div className="mt-2 h-1.5 rounded-full bg-slate-100">
                    <div
                      className={`h-1.5 rounded-full ${score >= 0.8 ? "bg-emerald-500" : score >= 0.5 ? "bg-amber-400" : "bg-red-400"}`}
                      style={{ width: `${Math.max(score * 100, 4)}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>

          {items.length > 0 && (
            <div className="mt-6 overflow-x-auto rounded-2xl bg-white ring-1 ring-slate-200">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-4 py-3">Item</th>
                    <th className="px-4 py-3">HSN</th>
                    <th className="px-4 py-3">Qty</th>
                    <th className="px-4 py-3">Rate</th>
                    <th className="px-4 py-3">Amount</th>
                  </tr>
                </thead>
                <tbody>
                  {items.map((item, i) => (
                    <tr key={i} className="border-t border-slate-100">
                      <td className="px-4 py-3">{item.description ?? "-"}</td>
                      <td className="px-4 py-3">{item.hsn_code ?? "-"}</td>
                      <td className="px-4 py-3">{item.quantity ?? "-"}</td>
                      <td className="px-4 py-3">{item.rate ?? "-"}</td>
                      <td className="px-4 py-3">{item.amount ?? "-"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {education.length > 0 && (
            <div className="mt-6 overflow-x-auto rounded-2xl bg-white ring-1 ring-slate-200">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50 text-slate-500">
                  <tr>
                    <th className="px-4 py-3">Degree</th>
                    <th className="px-4 py-3">Institution</th>
                    <th className="px-4 py-3">Year</th>
                  </tr>
                </thead>
                <tbody>
                  {education.map((e, i) => (
                    <tr key={i} className="border-t border-slate-100">
                      <td className="px-4 py-3">{e.degree ?? "-"}</td>
                      <td className="px-4 py-3">{e.institution ?? "-"}</td>
                      <td className="px-4 py-3">{e.year ?? "-"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          <p className="mt-4 text-xs text-slate-400">
            Read by {result.model_used} · confidence {Math.round(result.overall * 100)}% · cost ${result.cost}
          </p>
        </>
      )}

      <button onClick={handleDelete} className="mt-8 text-sm text-red-500 hover:underline">
        Delete this document
      </button>
    </div>
  );
}