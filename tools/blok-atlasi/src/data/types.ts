// İçerik modeli. Metin alanlarında [[kaynak-id]] işaretçisi kullanılır;
// arayüz bunları blok içinde ilk görünme sırasına göre numaralı atıflara çevirir.

export type RegionId = 'bas-boyun' | 'ust-ekstremite' | 'alt-ekstremite' | 'toraks-karin';

export interface Region {
  id: RegionId;
  name: string;
  short: string;
  description: string;
  /** Kart arka planı için iki renk (gradyan). */
  tint: [string, string];
}

export interface Reference {
  id: string;
  /** Vancouver/AMA biçiminde tam künye. */
  citation: string;
  /** Doğrulanmış DOI (yalnızca kaydı görülerek teyit edilenler). */
  doi?: string;
  /** Doğrulanmış PubMed kimliği. */
  pmid?: string;
  /** DOI/PMID yoksa doğrulanmış yayıncı sayfası. */
  url?: string;
  kind: 'makale' | 'kılavuz' | 'kitap' | 'sistematik-derleme';
}

export interface QuickFact {
  label: string;
  value: string;
  /** Değerin dayanağı: kaynak kimliği ya da bloğun NYSORA teknik sayfası. */
  src?: string | 'nysora';
}

export interface Step {
  title: string;
  text: string;
}

export interface Complication {
  title: string;
  text: string;
}

/* ---------- Şematik sono-anatomi ---------- */

export type SonoShape =
  | { kind: 'muscle'; d: string; label?: string; lx?: number; ly?: number }
  | { kind: 'fascia'; d: string; label?: string; lx?: number; ly?: number }
  | { kind: 'bone'; d: string; label?: string; lx?: number; ly?: number; shadow?: boolean }
  | { kind: 'pleura'; d: string; label?: string; lx?: number; ly?: number }
  | { kind: 'artery'; cx: number; cy: number; r: number; label?: string; lx?: number; ly?: number }
  | { kind: 'vein'; cx: number; cy: number; rx: number; ry: number; label?: string; lx?: number; ly?: number }
  | { kind: 'nerve'; cx: number; cy: number; r: number; label?: string; lx?: number; ly?: number; style?: 'root' | 'fascicular' }
  | { kind: 'organ'; d: string; label?: string; lx?: number; ly?: number }
  | { kind: 'target'; d: string; label?: string; lx?: number; ly?: number };

export interface SonoDiagram {
  probe: 'linear' | 'curvilinear';
  /** Ekranın solu/sağı için yön etiketi (ör. "Medial" / "Lateral"). */
  left: string;
  right: string;
  shapes: SonoShape[];
  /** İğne: başlangıç (cilt) ve uç koordinatları; viewBox 400×300. */
  needle?: { x1: number; y1: number; x2: number; y2: number };
  caption: string;
}

export interface Block {
  id: string;
  region: RegionId;
  name: string;
  shortName: string;
  nameEn: string;
  aka: string[];
  level: 'Temel' | 'Orta' | 'İleri';
  summary: string;
  quick: QuickFact[];
  indications: string[];
  contraindications: string[];
  anatomy: string[];
  coverage: {
    sensory: string[];
    motor: string[];
    notCovered: string[];
    note?: string;
  };
  position: {
    patient: string;
    probe: string;
    view: string;
  };
  steps: Step[];
  localAnesthetic: string[];
  pearls: string[];
  complications: Complication[];
  evidence: string[];
  sono: SonoDiagram;
}

export interface QuizQuestion {
  id: string;
  blockId: string;
  question: string;
  options: string[];
  answer: number;
  explanation: string;
}
