"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, DocSummary } from "@/lib/api";
import StatusBadge from "@/components/StatusBadge";

export default function DocumentsPage() {
  const [docs, setDocs] = useState<DocSummary[] | null>(null);

  useEffect(() => {
    const load = () => api.documents().then(setDocs).catch(() => setDocs([]));
    load();
    const timer = setInterval(load, 4000);
    return () => clearInterval(timer);
  }, []);

  if (!docs) return <p className="text-slate-500">Loading...</p>;

  return (
    <div>
      <h1 className="text-2xl font-bold">Documents</h1>

      {docs.length === 0 ? (
        <p className="mt-6 text-slate-500">
          Nothing here yet. <Link href="/" className="text-indigo-600 underline">Upload your first invoice</Link>.
        </p>
      ) : (
        <div className="mt-6 overflow-hidden rounded-2xl bg-white shadow-sm ring-1 ring-slate-200">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-500">
              <tr>
                <th className="px-4 py-3">File</th>
                <th className="px-4 py-3">Kind</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody>
              {docs.map((doc) => (
                <tr key={doc.id} className="border-t border-slate-100 hover:bg-indigo-50/40">
                  <td className="px-4 py-3">
                    <Link href={`/documents/${doc.id}`} className="font-medium text-indigo-600 hover:underline">
                      {doc.name}
                    </Link>
                  </td>
                  <td className="px-4 py-3 text-slate-500">{doc.pdf_kind}</td>
                  <td className="px-4 py-3"><StatusBadge status={doc.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}