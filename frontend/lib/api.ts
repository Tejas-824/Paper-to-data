const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type DocSummary = {
  id: number;
  name: string;
  doc_type: string;
  pdf_kind: string;
  status: string;
  error: string | null;
  created_at: string;
  duplicate?: boolean;
};

export type LineItem = {
  description: string | null;
  hsn_code: string | null;
  quantity: number | null;
  rate: number | null;
  amount: number | null;
};

export type DocDetail = DocSummary & {
  extraction: null | {
    fields: Record<string, any>;
    confidence: Record<string, number>;
    issues: { fields: string[]; message: string }[];
    overall: number;
    model_used: string;
    cost: number;
  };
};

export type Summary = {
  total_documents: number;
  by_status: Record<string, number>;
  automation_rate: number;
  avg_cost: number;
  fallback_rate: number;
};

export type RunSummary = {
  run_id: string;
  version: string;
  doc_type: string;
  n_docs: number;
  field_accuracy: number;
  automation_rate: number;
  silent_error_rate: number;
  avg_cost: number;
  fallback_rate: number;
  avg_seconds: number;
  created_at: string;
};

export type RunRow = { pdf_kind: string; field: string; accuracy: number; n_docs: number };

export type SamplingStats = { sampled_reviewed: number; changed: number; error_rate: number };

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, { cache: "no-store", ...options });
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.detail ?? "Something went wrong");
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

export const api = {
  upload: (file: File, docType: string) => {
    const form = new FormData();
    form.append("file", file);
    form.append("doc_type", docType);
    return request<DocSummary>("/documents", { method: "POST", body: form });
  },
  documents: () => request<DocSummary[]>("/documents"),
  document: (id: number) => request<DocDetail>(`/documents/${id}`),
  remove: (id: number) => request<void>(`/documents/${id}`, { method: "DELETE" }),
  setType: (id: number, docType: string) =>
    request(`/documents/${id}/type`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ doc_type: docType }),
    }),
  queue: () => request<DocSummary[]>("/review/queue"),
  submitReview: (id: number, fields: Record<string, any>) =>
    request(`/review/${id}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ fields }),
    }),
  summary: () => request<Summary>("/evals/summary"),
  runs: () => request<RunSummary[]>("/evals/runs"),
  run: (runId: string) => request<RunRow[]>(`/evals/runs/${runId}`),
  sampling: () => request<SamplingStats>("/evals/sampling"),
};