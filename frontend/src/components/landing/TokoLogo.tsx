interface TokoLogoProps {
  size?: "sm" | "md";
  theme?: "light" | "dark";
  showWordmark?: boolean;
}

/**
 * Monochrome Swiss geometric TokoAI emblem inspired by editorial motion studios:
 * crisp obsidian tile on light surfaces, pure white tile on dark surfaces,
 * punctuated by a single Bakong teal signal dot.
 */
export function TokoLogo({
  size = "md",
  theme = "light",
  showWordmark = true,
}: TokoLogoProps) {
  const iconDim = size === "sm" ? 24 : 28;
  const isDark = theme === "dark";

  return (
    <span className="inline-flex items-center gap-2.5 select-none">
      <svg
        width={iconDim}
        height={iconDim}
        viewBox="0 0 32 32"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
        className="shrink-0"
      >
        <rect
          x="1.5"
          y="1.5"
          width="29"
          height="29"
          rx="8"
          fill={isDark ? "#F5F5F7" : "#1D1D1F"}
        />
        <path
          d="M9.5 11.5H22.5M16 11.5V21.5"
          stroke={isDark ? "#1D1D1F" : "#FFFFFF"}
          strokeWidth="2.6"
          strokeLinecap="round"
        />
        <circle cx="21.5" cy="20.5" r="2.6" fill="#00A896" />
      </svg>
      {showWordmark && (
        <span
          className={`font-semibold tracking-[-0.03em] ${
            size === "sm" ? "text-[15px]" : "text-[17px]"
          } ${isDark ? "text-[#F5F5F7]" : "text-[#1D1D1F]"}`}
        >
          TokoAI
        </span>
      )}
    </span>
  );
}
