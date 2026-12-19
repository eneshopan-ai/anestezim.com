import { useId, useState } from 'react';
import type { SonoDiagram, SonoShape } from '../data';

/*
 * Şematik sono-anatomi. Gerçek ultrason görüntüsü değildir; dokuların tipik
 * ekojenitesini taklit eden bir çizimdir: kas (striasyonlu, orta ekojen),
 * fasya ve kemik yüzeyi (hiperekoik), kemik altı akustik gölge, damar
 * (anekoik), sinir kökü (hipoekoik) ve periferik sinir (bal peteği).
 */

const W = 400;
const H = 300;

function endpoints(d: string) {
  const nums = (d.match(/-?\d+(?:\.\d+)?/g) ?? []).map(Number);
  return { x0: nums[0], y0: nums[1], x1: nums[nums.length - 2], y1: nums[nums.length - 1] };
}

function labelPos(s: SonoShape): { x: number; y: number } | null {
  if (!s.label) return null;
  if (s.lx !== undefined && s.ly !== undefined) return { x: s.lx, y: s.ly };
  if ('cx' in s) return { x: s.cx, y: s.cy + 4 };
  return null;
}

export function SonoView({ sono, compact = false }: { sono: SonoDiagram; compact?: boolean }) {
  const uid = useId().replace(/:/g, '');
  const [labels, setLabels] = useState(true);
  const [needle, setNeedle] = useState(true);
  const [target, setTarget] = useState(true);

  const fan =
    sono.probe === 'curvilinear'
      ? `M110,0 Q200,-14 290,0 L400,${H} L0,${H} Z`
      : `M0,0 L${W},0 L${W},${H} L0,${H} Z`;

  const shapes = sono.shapes;
  const n = sono.needle;

  return (
    <figure style={{ margin: 0 }}>
      <div className="sono">
        <svg viewBox={`0 0 ${W} ${H + 22}`} role="img" aria-label={sono.caption}>
          <defs>
            <filter id={`speckle-${uid}`} x="0" y="0" width="100%" height="100%">
              <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7" result="n" />
              <feColorMatrix
                in="n"
                type="matrix"
                values="0 0 0 0 0.85  0 0 0 0 0.85  0 0 0 0 0.85  0 0 0 0.55 -0.12"
              />
            </filter>
            <pattern id={`stria-${uid}`} width="14" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-8)">
              <rect width="14" height="6" fill="#565656" />
              <line x1="0" y1="1.5" x2="14" y2="1.5" stroke="#9a9a9a" strokeWidth="0.9" />
            </pattern>
            <pattern id={`fasc-${uid}`} width="6" height="6" patternUnits="userSpaceOnUse">
              <rect width="6" height="6" fill="#bdbdbd" />
              <circle cx="3" cy="3" r="1.6" fill="#2a2a2a" />
            </pattern>
            <linearGradient id={`shadow-${uid}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#000" stopOpacity="0.92" />
              <stop offset="1" stopColor="#000" stopOpacity="1" />
            </linearGradient>
            <linearGradient id={`depth-${uid}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#2c2c2c" />
              <stop offset="1" stopColor="#101010" />
            </linearGradient>
            <clipPath id={`fan-${uid}`}>
              <path d={fan} />
            </clipPath>
          </defs>

          <rect x="0" y="0" width={W} height={H + 22} fill="#04060a" />

          <g clipPath={`url(#fan-${uid})`}>
            <rect x="0" y="0" width={W} height={H} fill={`url(#depth-${uid})`} />
            <rect x="0" y="0" width={W} height="16" fill="#3a3a3a" />

            {shapes.map((s, i) => {
              switch (s.kind) {
                case 'muscle':
                  return <path key={i} d={s.d} fill={`url(#stria-${uid})`} opacity="0.8" />;
                case 'organ':
                  return <path key={i} d={s.d} fill="#4a4a4a" stroke="#8a8a8a" strokeWidth="1.2" opacity="0.85" />;
                case 'fascia':
                  return <path key={i} d={s.d} fill="none" stroke="#e9e9e9" strokeWidth="2.6" strokeLinecap="round" />;
                case 'pleura':
                  return (
                    <path key={i} d={s.d} fill="none" stroke="#f4f4f4" strokeWidth="2.4" strokeDasharray="3 3" className="sono-pleura" />
                  );
                case 'bone': {
                  const e = endpoints(s.d);
                  return (
                    <g key={i}>
                      {s.shadow !== false && (
                        <path d={`${s.d} L${e.x1},${H} L${e.x0},${H} Z`} fill={`url(#shadow-${uid})`} />
                      )}
                      <path d={s.d} fill="none" stroke="#ffffff" strokeWidth="4" strokeLinecap="round" />
                    </g>
                  );
                }
                case 'artery':
                  return (
                    <g key={i}>
                      <circle cx={s.cx} cy={s.cy} r={s.r + 1.5} fill="none" stroke="#9c9c9c" strokeWidth="1.6" />
                      <circle cx={s.cx} cy={s.cy} r={s.r} fill="#020202" className="sono-pulse" style={{ transformOrigin: `${s.cx}px ${s.cy}px` }} />
                    </g>
                  );
                case 'vein':
                  return <ellipse key={i} cx={s.cx} cy={s.cy} rx={s.rx} ry={s.ry} fill="#060606" stroke="#5c5c5c" strokeWidth="1" />;
                case 'nerve':
                  return s.style === 'root' ? (
                    <circle key={i} cx={s.cx} cy={s.cy} r={s.r} fill="#121212" stroke="#d6d6d6" strokeWidth="1.8" />
                  ) : (
                    <circle key={i} cx={s.cx} cy={s.cy} r={s.r} fill={`url(#fasc-${uid})`} stroke="#ededed" strokeWidth="1.6" />
                  );
                default:
                  return null;
              }
            })}

            <rect x="0" y="0" width={W} height={H} filter={`url(#speckle-${uid})`} opacity="0.55" style={{ mixBlendMode: 'screen' }} />

            {target &&
              shapes
                .filter((s): s is Extract<SonoShape, { kind: 'target' }> => s.kind === 'target')
                .map((s, i) => (
                  <path key={`t${i}`} d={s.d} fill="none" stroke="#38d6ff" strokeWidth="3.2" strokeDasharray="6 5" strokeLinecap="round" className="sono-target" />
                ))}

            {needle && n && (
              <g className="sono-needle">
                <line x1={n.x1} y1={n.y1} x2={n.x2} y2={n.y2} stroke="#fff6c2" strokeWidth="6" opacity="0.18" />
                <line x1={n.x1} y1={n.y1} x2={n.x2} y2={n.y2} stroke="#fffbe6" strokeWidth="2.4" strokeLinecap="round" pathLength={1} className="sono-needle-line" />
                <circle cx={n.x2} cy={n.y2} r="3.2" fill="#fff" />
              </g>
            )}
          </g>

          {labels &&
            shapes.map((s, i) => {
              const p = labelPos(s);
              if (!p || !s.label) return null;
              if (s.kind === 'target' && !target) return null;
              const isTarget = s.kind === 'target';
              return (
                <text
                  key={`l${i}`}
                  x={p.x}
                  y={p.y}
                  textAnchor="middle"
                  fontSize={compact ? 12 : 11}
                  fontWeight={700}
                  fill={isTarget ? '#7fe6ff' : '#ffffff'}
                  stroke="#000"
                  strokeWidth="3"
                  paintOrder="stroke"
                  fontFamily="-apple-system, system-ui, sans-serif"
                >
                  {s.label}
                </text>
              );
            })}

          <g fontFamily="-apple-system, system-ui, sans-serif" fontSize="10" fontWeight="700" fill="#9fb3ff">
            <text x="8" y={H + 15}>{sono.left}</text>
            <text x={W - 8} y={H + 15} textAnchor="end">{sono.right}</text>
            <text x={W / 2} y={H + 15} textAnchor="middle" fill="#7c7c7c">
              {sono.probe === 'linear' ? 'Lineer prob · şematik' : 'Konveks prob · şematik'}
            </text>
          </g>
        </svg>
      </div>

      {!compact && (
        <div className="sono-toolbar" role="group" aria-label="Şema katmanları">
          <button className="toggle" aria-pressed={labels} onClick={() => setLabels((v) => !v)}>
            Etiketler
          </button>
          {n && (
            <button className="toggle" aria-pressed={needle} onClick={() => setNeedle((v) => !v)}>
              İğne yolu
            </button>
          )}
          <button className="toggle" aria-pressed={target} onClick={() => setTarget((v) => !v)}>
            Hedef
          </button>
        </div>
      )}
      <figcaption className="caption">{sono.caption} Ölçekli değildir; eğitim amaçlı şematik çizimdir.</figcaption>
    </figure>
  );
}
