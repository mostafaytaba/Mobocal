import { DATA_STATUS_LABELS } from "@/lib/format";

export function DataStatusBadge({ status }: { status: string }) {
  const label = DATA_STATUS_LABELS[status] ?? status;
  const tone =
    status === "verified"
      ? "bg-[var(--success-soft)] text-[var(--success)]"
      : "bg-[var(--warning-soft)] text-[var(--warning)]";

  return (
    <span className={`inline-flex items-center rounded-pill px-2.5 py-1 text-xs font-medium ${tone}`}>
      {label}
    </span>
  );
}

export function VersionBadge({ version }: { version: string | null }) {
  if (!version) return null;
  return (
    <span className="ltr inline-flex items-center rounded-pill border border-line px-2 py-0.5 text-[11px] font-medium text-ink-500">
      v{version}
    </span>
  );
}
