"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, DocSummary } from "@/lib/api";

export default function ReviewQueuePage() {
  const [queue, setQueue] = useState<DocSummary[] | null>(null);

  useEffect(() => {
    api.queue().then(setQueue).catch(() => setQueue([]));
  }, []);

  if (!queue) return <p className="text-slate-500">Loading...</p>;

  return (
    <div>
      <h1 className="text-2xl font-bold">Review queue</h1>
      <p className="mt-1 text-slate-500">Documents the system was not sure about.</p>

      {queue.length === 0 ? (
        <p className="mt-8 rounded-2xl bg-emerald-50 p-6 text-center text-emerald-700">
          🎉 All clear. Nothing needs review.
        </p>
      ) : (
        <div className="mt-6 space-y-3">
          {queue.map((doc) => (
            <Link
              key={doc.id}
              href={`/review/${doc.id}`}
              className="flex items-center justify-between rounded-xl bg-white p-4 ring-1 ring-slate-200 transition hover:ring-indigo-400"
            >
              <span className="font-medium">{doc.name}</span>
              <span className="text-sm font-semibold text-indigo-600">Review →</span>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}