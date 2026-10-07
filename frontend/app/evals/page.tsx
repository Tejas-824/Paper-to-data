"use client";

import { useEffect, useState } from "react";
import { api, Summary } from "@/lib/api";

export default function EvalsPage() {
  const [data, setData] = useState<Summary | null>(null);

  useEffect(() => {
    api.summary().then(setData);
  }, []);

  if (!data) return <p className="text-slate-500">Loading...</p>;

  const cards = [
    { label: "Documents", value: data.total_documents },
    { label: "Fully automated", value: `${data.automation_rate}%` },
    { label: "Backup AI used", value: `${data.fallback_rate}%` },
    { label: "Cost per document", value: `$${data.avg_cost}` },
  ];

  return (
    <div>
      <h1 className="text-2xl font-bold">Dashboard</h1>

      <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map((card) => (
          <div key={card.label} className="rounded-2xl bg-white p-5 ring-1 ring-slate-200">
            <p className="text-sm text-slate-500">{card.label}</p>
            <p className="mt-2 text-3xl font-bold text-indigo-600">{card.value}</p>
          </div>
        ))}
      </div>

      <h2 className="mt-8 text-lg font-semibold">By status</h2>
      <div className="mt-3 flex flex-wrap gap-2">
        {Object.entries(data.by_status).map(([status, count]) => (
          <span key={status} className="rounded-full bg-white px-4 py-2 text-sm ring-1 ring-slate-200">
            {status.replace("_", " ")}: <b>{count}</b>
          </span>
        ))}
      </div>

      <p className="mt-8 rounded-xl bg-indigo-50 p-4 text-sm text-indigo-700">
        Field-level accuracy by document type will appear here after the eval runner is added.
      </p>
    </div>
  );
}