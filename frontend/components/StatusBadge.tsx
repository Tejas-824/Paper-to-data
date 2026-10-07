const styles: Record<string, string> = {
  queued: "bg-slate-100 text-slate-600",
  processing: "bg-blue-100 text-blue-700",
  auto_approved: "bg-emerald-100 text-emerald-700",
  needs_review: "bg-amber-100 text-amber-700",
  reviewed: "bg-indigo-100 text-indigo-700",
  failed: "bg-red-100 text-red-700",
};

export default function StatusBadge({ status }: { status: string }) {
  return (
    <span
      className={`rounded-full px-2.5 py-1 text-xs font-semibold ${
        styles[status] ?? styles.queued
      }`}
    >
      {status.replace("_", " ")}
    </span>
  );
}