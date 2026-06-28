"use client";

import { buildVignette, Shape } from "@/lib/vignette";

function renderShape(s: Shape, i: number) {
  const common = { opacity: s.opacity ?? 1 };
  switch (s.t) {
    case "circle":
      return <circle key={i} cx={s.cx} cy={s.cy} r={s.r} fill={s.fill} {...common} />;
    case "rect":
      return (
        <rect key={i} x={s.x} y={s.y} width={s.w} height={s.h} rx={s.rx}
          fill={s.fill} {...common} />
      );
    case "line":
      return (
        <line key={i} x1={s.x1} y1={s.y1} x2={s.x2} y2={s.y2}
          stroke={s.stroke} strokeWidth={s.sw} strokeLinecap="round" {...common} />
      );
    case "polyline":
      return (
        <polyline key={i} points={s.points} fill="none" stroke={s.stroke}
          strokeWidth={s.sw} strokeLinecap="round" strokeLinejoin="round" {...common} />
      );
  }
}

export function Vignette({
  entreprise,
  secteur,
  typePoste,
  size = 72,
}: {
  entreprise: string;
  secteur: string;
  typePoste: string;
  size?: number;
}) {
  const v = buildVignette(entreprise, secteur, typePoste);
  return (
    <svg
      width={size}
      height={size}
      viewBox={`0 0 ${v.size} ${v.size}`}
      role="img"
      aria-label={`Vignette ${entreprise}`}
      style={{ borderRadius: 12, flexShrink: 0 }}
    >
      <rect x={0} y={0} width={v.size} height={v.size} fill={v.bg} />
      {v.shapes.map(renderShape)}
      <text
        x={v.size / 2}
        y={v.size / 2}
        textAnchor="middle"
        dominantBaseline="central"
        fontSize={42}
        fontWeight={700}
        fill="#ffffff"
        opacity={0.92}
        style={{ fontFamily: "system-ui, sans-serif" }}
      >
        {v.initiale}
      </text>
    </svg>
  );
}
