import type { Region, RegionId } from '../data';
import { regionById } from '../data';

// Bölge kartları için çizgi illüstrasyonlar. Fotoğraf yerine özgün vektör
// çizim kullanılır; telifli görsel içermez.
const art: Record<RegionId, JSX.Element> = {
  'bas-boyun': (
    <g>
      <path d="M44 22c13-9 34-6 42 9 6 11 3 19 7 27l-6 3 2 9c1 6-4 9-11 8l-4 14H42l2-18C30 69 26 39 44 22z" />
      <path d="M48 102c-4 10-14 14-26 18M74 102c3 10 13 14 27 18" />
      <path d="M58 60c4 6 4 14 0 22" opacity="0.6" />
      <circle cx="78" cy="44" r="2.4" fill="currentColor" stroke="none" />
    </g>
  ),
  'ust-ekstremite': (
    <g>
      <path d="M24 26c16-6 34-4 44 6l10 30 14 34c2 5 0 9-4 11l-6 2c-4 1-8-1-9-5L62 74 52 52" />
      <path d="M24 26c-6 14-2 30 8 40l20 10" />
      <path d="M86 106l6 14M92 104l8 12M96 98l10 8" />
      <path d="M40 38c6 2 10 6 12 12" opacity="0.6" />
    </g>
  ),
  'alt-ekstremite': (
    <g>
      <path d="M42 14h30l-2 44 4 26-2 26 8 12H56l2-14-6-24-6-30z" />
      <path d="M48 58c6 4 14 4 22 0" opacity="0.6" />
      <circle cx="60" cy="86" r="5" opacity="0.7" />
    </g>
  ),
  'toraks-karin': (
    <g>
      <path d="M36 16h48c6 22 6 44 2 62l-6 40H40l-6-40c-4-18-4-40 2-62z" />
      <path d="M60 18v58" opacity="0.6" />
      <path d="M42 32c8 4 14 4 18 0 4 4 10 4 18 0M40 44c9 5 16 5 20 0 4 5 11 5 20 0M40 56c9 5 16 5 20 0 4 5 11 5 20 0" opacity="0.75" />
      <path d="M48 88h24M48 100h24" opacity="0.5" />
    </g>
  ),
};

export function RegionArt({ region }: { region: Region }) {
  const [a, b] = region.tint;
  return (
    <div className="region-art" style={{ background: `linear-gradient(140deg, ${a}, ${b})` }}>
      <svg viewBox="0 0 120 130" fill="none" stroke="#fff" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        {art[region.id]}
      </svg>
    </div>
  );
}

const KNOWN_ACRONYMS = /\b(ESP|TAP|PENG|PECS|QL|iPACK)\b/;

function initials(name: string): string {
  const acronym = name.match(KNOWN_ACRONYMS);
  if (acronym) return acronym[1];
  const words = name
    .replace(/\(.*?\)/g, '')
    .split(/[\s/]+/)
    .filter(Boolean);
  return words.length > 1 ? (words[0][0] + words[1][0]).toLocaleUpperCase('tr') : name.slice(0, 2).toLocaleUpperCase('tr');
}

export function BlockBadge({ region, name }: { region: RegionId; name: string }) {
  const [a, b] = regionById[region].tint;
  return (
    <div className="block-badge" style={{ background: `linear-gradient(140deg, ${a}, ${b})` }} aria-hidden="true">
      {initials(name)}
    </div>
  );
}
