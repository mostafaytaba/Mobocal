import Image from "next/image";

type DeviceThumbProps = {
  src?: string | null;
  alt?: string;
  className?: string;
  sizes?: string;
  priority?: boolean;
};

export function DeviceThumb({
  src,
  alt = "",
  className = "",
  sizes = "200px",
  priority = false,
}: DeviceThumbProps) {
  if (src) {
    return (
      <div className={`relative flex items-center justify-center ${className}`}>
        <Image
          src={src}
          alt={alt}
          fill
          sizes={sizes}
          priority={priority}
          className="object-contain p-1"
        />
      </div>
    );
  }

  return (
    <div
      className={`flex items-center justify-center rounded-md bg-page text-ink-300 ${className}`}
      aria-hidden
    >
      <svg width="56" height="56" viewBox="0 0 24 24" fill="none">
        <rect x="7" y="2.5" width="10" height="19" rx="2.4" stroke="currentColor" strokeWidth="1.4" />
        <path d="M10.5 5.5h3" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" />
        <circle cx="12" cy="18.4" r="0.9" fill="currentColor" />
      </svg>
    </div>
  );
}
