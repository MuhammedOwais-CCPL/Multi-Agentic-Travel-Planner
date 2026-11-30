import { cn } from "@/lib/utils";
import { siteConfig } from "@/config/site";

/**
 * Brand mark + wordmark.
 *
 * The glyph is a stylised compass needle (travel + direction) set on a gradient
 * tile. Rendered as inline SVG so it stays crisp and themable with no asset
 * dependency.
 */
export function Logo({
  className,
  showWordmark = true,
}: {
  className?: string;
  showWordmark?: boolean;
}) {
  return (
    <span className={cn("inline-flex items-center gap-2.5", className)}>
      <span className="from-teal via-brand to-violet shadow-brand/25 relative inline-grid size-8 place-items-center overflow-hidden rounded-[0.7rem] bg-gradient-to-br shadow-lg ring-1 ring-white/15">
        <svg viewBox="0 0 24 24" className="size-4 text-white" aria-hidden="true">
          <path
            d="M12 2.5 14.4 9.6 21.5 12 14.4 14.4 12 21.5 9.6 14.4 2.5 12 9.6 9.6 12 2.5Z"
            fill="currentColor"
            fillOpacity="0.95"
          />
        </svg>
      </span>
      {showWordmark && (
        <span className="text-[1.325rem] font-semibold tracking-tight text-white">
          {siteConfig.name}
        </span>
      )}
    </span>
  );
}
