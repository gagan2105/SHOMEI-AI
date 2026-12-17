import { useId } from "react"

export type BrandTone = "dark" | "light"

export interface ShomeiSymbolProps {
  /** Pixel height (width scales proportionally to 180:164) */
  size?: number
  tone?: BrandTone
  className?: string
  /** Optional accessible title; omit when paired with wordmark text */
  title?: string
}

/**
 * Scalable vector emblem for SHOMEI AI:
 * - Tapered Japanese Enso brush-circle
 * - Authentic kanji 証 (proof / evidence / certification)
 * - Subtle 5-petal sakura cherry blossom
 * - Two flowing teal/cyan waves
 */
export function ShomeiSymbol({
  size = 44,
  tone = "dark",
  className = "",
  title,
}: ShomeiSymbolProps) {
  const uid = useId().replace(/:/g, "")
  const waveUpperId = `${uid}-wu`
  const waveLowerId = `${uid}-wl`
  const petalId = `${uid}-pt`
  const strokePrimary = tone === "dark" ? "#F1F5F9" : "#080F20"
  const notchStroke = tone === "dark" ? "#080F20" : "#F8FAFC"
  const width = Math.round((size * 180) / 164)

  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 180 164"
      width={width}
      height={size}
      fill="none"
      className={`shrink-0 overflow-visible select-none ${className}`}
      role={title ? "img" : undefined}
      aria-label={title}
      aria-hidden={title ? undefined : true}
      data-brand-symbol=""
    >
      <defs>
        <linearGradient id={waveUpperId} x1="16" y1="126" x2="158" y2="112" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#0E7490" />
          <stop offset="32%" stopColor="#10BFA9" />
          <stop offset="76%" stopColor="#1CC8C8" />
          <stop offset="100%" stopColor="#22D3EE" />
        </linearGradient>
        <linearGradient id={waveLowerId} x1="42" y1="142" x2="152" y2="124" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#0D9488" />
          <stop offset="52%" stopColor="#0891B2" />
          <stop offset="100%" stopColor="#0EA5E9" />
        </linearGradient>
        <linearGradient id={petalId} x1="0" y1="-18" x2="0" y2="0" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor={tone === "dark" ? "#F9C0CD" : "#F2A1B4"} />
          <stop offset="100%" stopColor={tone === "dark" ? "#E589A0" : "#D66B86"} />
        </linearGradient>
      </defs>

      {/* Enso brush-stroke assembly */}
      <g data-enso-group="">
        {/* Stroke-animated calligraphic sweep (revealed cleanly in BrandIntro) */}
        <path
          data-enso-draw=""
          d="M108 26 C81 12, 43 22, 29 50 C17 74, 24 104, 48 119"
          stroke={strokePrimary}
          strokeWidth="6.5"
          strokeLinecap="round"
        />
        {/* Tapered filled Enso crescent body */}
        <path
          data-enso-body=""
          d="M110 26 C84 12, 46 21, 31 48 C18 72, 23 102, 45 117 C51 121, 56 123, 61 124 C45 115, 34 97, 36 74 C38 45, 62 24, 92 25 C99 25, 105 26, 110 26 Z"
          fill={strokePrimary}
        />
        {/* Outer dry-brush whisper */}
        <path
          data-enso-body=""
          d="M107 22 C79 8, 39 19, 25 49 C14 73, 19 101, 38 118"
          stroke={strokePrimary}
          strokeOpacity="0.52"
          strokeWidth="2.1"
          strokeLinecap="round"
        />
        {/* Inner fine dry-brush edge */}
        <path
          data-enso-body=""
          d="M44 108 C31 94, 29 70, 39 50 C49 31, 70 21, 95 22"
          stroke={strokePrimary}
          strokeOpacity="0.34"
          strokeWidth="1.25"
          strokeLinecap="round"
        />
      </g>

      {/* Authentic Japanese kanji 証 (proof / verification / evidence) */}
      <text
        data-kanji=""
        x="78"
        y="101"
        textAnchor="middle"
        fill={strokePrimary}
        fontFamily="'Noto Serif JP', 'Shippori Mincho', 'Yu Mincho', 'Hiragino Mincho ProN', 'MS PMincho', serif"
        fontSize="76"
        fontWeight="600"
      >
        証
      </text>

      {/* Minimal 5-petal sakura cherry blossom */}
      <g
        data-sakura=""
        transform="translate(123, 41) rotate(-8)"
        style={{ transformOrigin: "123px 41px" }}
      >
        {[0, 72, 144, 216, 288].map((angle) => (
          <g key={angle} transform={`rotate(${angle})`}>
            <path
              d="M0 -18 C-4.8 -17 -6.8 -9 -2.8 -2.8 L0 -5.2 L2.8 -2.8 C6.8 -9 4.8 -17 0 -18 Z"
              fill={`url(#${petalId})`}
            />
            <line
              x1="0"
              y1="-18"
              x2="0"
              y2="-13.5"
              stroke={notchStroke}
              strokeWidth="0.9"
              strokeOpacity="0.32"
              strokeLinecap="round"
            />
          </g>
        ))}
        <g stroke="#7A1D36" strokeWidth="0.85" strokeLinecap="round">
          {[0, 52, 115, 188, 246, 306].map((a) => (
            <line key={a} x1="0" y1="0" x2="0" y2="-6.5" transform={`rotate(${a})`} />
          ))}
        </g>
        <circle r="2.1" fill="#881337" />
        <circle cx="0" cy="-6.6" r="0.95" fill="#4C0519" />
        <circle cx="5.1" cy="-4.0" r="0.9" fill="#4C0519" />
        <circle cx="5.8" cy="2.7" r="0.9" fill="#4C0519" />
        <circle cx="-0.9" cy="6.4" r="0.9" fill="#4C0519" />
        <circle cx="-5.9" cy="2.7" r="0.9" fill="#4C0519" />
        <circle cx="-5.2" cy="-3.8" r="0.9" fill="#4C0519" />
      </g>

      {/* Two flowing teal/cyan waves */}
      <g data-wave-group="">
        <path
          data-wave-stroke=""
          d="M16 121 C40 138, 63 125, 88 113 C112 101, 136 101, 158 117"
          stroke={`url(#${waveUpperId})`}
          strokeWidth="4.2"
          strokeLinecap="round"
          strokeOpacity="0.85"
        />
        <path
          data-wave=""
          d="M16 121 C40 138, 63 125, 88 113 C112 101, 136 101, 158 117 C139 108, 117 109, 95 120 C70 132, 43 145, 16 121 Z"
          fill={`url(#${waveUpperId})`}
        />
        <path
          data-wave-stroke=""
          d="M42 138 C64 148, 86 135, 108 126 C126 119, 141 121, 154 131"
          stroke={`url(#${waveLowerId})`}
          strokeWidth="2.8"
          strokeLinecap="round"
          strokeOpacity="0.72"
        />
        <path
          data-wave=""
          d="M42 138 C64 148, 86 135, 108 126 C126 119, 141 121, 154 131 C139 125, 124 127, 107 134 C86 144, 62 154, 42 138 Z"
          fill={`url(#${waveLowerId})`}
        />
      </g>
    </svg>
  )
}
