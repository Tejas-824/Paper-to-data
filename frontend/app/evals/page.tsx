"use client";

import { useEffect, useState } from "react";
import { api, RunRow, RunSummary, SamplingStats, Summary } from "@/lib/api";

const KINDS = ["digital", "scanned", "photo"];

function cellColor(value: number | undefined) {
  if (value === undefined) return "bg-slate-50 text-slate-300";
  if (value >= 90) return "bg-emerald-100 text-emerald-800";
  if (value >= 70) return "bg-amber-100 text-amber-800";
  return "bg-red-100 text-red-800";
}

export default function EvalsPage() {
  const [live, setLive] = useState<Summary | null>(null);
  const [sampling, setSampling] = useState<SamplingStats | null>(null);
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [rows, setRows] = useState<RunRow[]>([]);

  async function pick(runId: string) {
    setSelected(runId);
    setRows(await api.run(runId));
  }

  useEffect(() => {
    api.summary().then(setLive);
    api.sampling().then(setSampling);
    api.runs().then((list) => {
      setRuns(list);
      if (list[0]) pick(list[0].run_id); // open the newest run by default
    });
  }, []);

  if (!live) return <p className="text-slate-500">Loading...</p>;

  const cards = [
    { label: "Documents", value: live.total_documents },
    { label: "Fully automated", value: `${live.automation_rate}%` },
    { label: "Backup AI used", value: `${live.fallback_rate}%` },
    { label: "Cost per document", value: `$${live.avg_cost}` },
  ];

  const fields = Array.from(new Set(rows.map((r) => r.field)));
  const lookup = new Map(rows.map((r) => [`${r.field}|${r.pdf_kind}`, r.accuracy]));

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

      {sampling && sampling.sampled_reviewed > 0 && (
        <p className="mt-4 rounded-xl bg-indigo-50 p-4 text-sm text-indigo-700">
          Random checks: a person looked at {sampling.sampled_reviewed} auto-approved documents and
          changed {sampling.changed} of them ({sampling.error_rate}%).
        </p>
      )}

      <h2 className="mt-10 text-lg font-semibold">Eval runs</h2>
      <p className="text-sm text-slate-500">Each run tests one prompt and model version on labelled documents. Click a row to see details.</p>

      {runs.length === 0 ? (
        <p className="mt-4 rounded-xl bg-slate-100 p-4 text-sm text-slate-600">
          No eval runs yet. Run <code>python ../evals/run_evals.py</code> from the backend folder.
        </p>
      ) : (
        <div className="mt-4 overflow-x-auto rounded-2xl bg-white ring-1 ring-slate-200">
          <table className="w-full text-left text-sm">
            <thead className="bg-slate-50 text-slate-500">
              <tr>
                <th className="px-4 py-3">Version</th>
                <th className="px-4 py-3">Type</th>
                <th className="px-4 py-3">Docs</th>
                <th className="px-4 py-3">Accuracy</th>
                <th className="px-4 py-3">Automated</th>
                <th className="px-4 py-3">Silent errors</th>
                <th className="px-4 py-3">Time</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((run) => (
                <tr
                  key={run.run_id}
                  onClick={() => pick(run.run_id)}
                  className={`cursor-pointer border-t border-slate-100 hover:bg-indigo-50/40 ${
                    selected === run.run_id ? "bg-indigo-50" : ""
                  }`}
                >
                  <td className="px-4 py-3 font-medium">{run.version}</td>
                  <td className="px-4 py-3">{run.doc_type}</td>
                  <td className="px-4 py-3">{run.n_docs}</td>
                  <td className="px-4 py-3 font-semibold text-indigo-600">{run.field_accuracy}%</td>
                  <td className="px-4 py-3">{run.automation_rate}%</td>
                  <td className="px-4 py-3">{run.silent_error_rate}%</td>
                  <td className="px-4 py-3">{run.avg_seconds}s</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {rows.length > 0 && (
        <>
          <h2 className="mt-10 text-lg font-semibold">Accuracy by field and file kind</h2>
          <div className="mt-4 overflow-x-auto rounded-2xl bg-white ring-1 ring-slate-200">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-slate-500">
                <tr>
                  <th className="px-4 py-3">Field</th>
                  {KINDS.map((k) => (
                    <th key={k} className="px-4 py-3">{k}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {fields.map((field) => (
                  <tr key={field} className="border-t border-slate-100">
                    <td className="px-4 py-2 font-medium">{field}</td>
                    {KINDS.map((kind) => {
                      const value = lookup.get(`${field}|${kind}`);
                      return (
                        <td key={kind} className="px-2 py-1">
                          <div className={`rounded-md px-3 py-1 text-center font-semibold ${cellColor(value)}`}>
                            {value === undefined ? "-" : `${value}%`}
                          </div>
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}