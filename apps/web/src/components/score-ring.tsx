import { toFaDigits } from "@/lib/format";

export function ScoreRing({
  score,
  size = 96,
  label = "امتیاز موبوکال",
}: {
  score: number | null;
  size?: number;
  label?: string;
}) {
  const radius = (size - 10) / 2;
  const circumference = 2 * Math.PI * radius;
  const value = score ?? 0;
  const dash = (Math.max(0, Math.min(100, value)) / 100) * circumference;

  return (
    <div className="flex items-center gap-3">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} role="img" aria-label={`${label}: ${value}`}>
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="var(--line)"
          strokeWidth="8"
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="var(--brand-600)"
          strokeWidth="8"
          strokeLinecap="round"
          strokeDasharray={`${dash} ${circumference}`}
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
        />
        <text
          x="50%"
          y="50%"
          textAnchor="middle"
          dominantBaseline="central"
          className="num"
          style={{ fontSize: size * 0.26, fontWeight: 700, fill: "var(--ink-900)" }}
        >
          {score === null ? "—" : toFaDigits(value.toFixed(1))}
        </text>
      </svg>
      <div className="text-xs leading-5 text-ink-500">
        <div className="font-medium text-ink-900">{label}</div>
        <div>از ۱۰۰</div>
      </div>
    </div>
  );
}
