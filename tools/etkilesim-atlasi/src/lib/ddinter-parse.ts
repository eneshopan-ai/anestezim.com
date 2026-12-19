// DDInter 2.0 etkileşim sayfası (https://ddinter2.scbdd.com/server/interact/<id>/)
// ayrıştırıcısı. Hem sunucu işlevi (netlify/functions/interaction.ts) hem testler
// kullanır; tarayıcı paketine girmez.
//
// Sayfa, her kayıt için üç metin alanı verir: Interaction (ne olur), Management
// (ne yapılmalı) ve References (dayanak literatür). Şiddeti "Unknown" olan
// (veri madenciliğinden gelen) kayıtlarda bu alanlar "None" ya da "-" yazar.

export interface InteractionDetail {
  id: number;
  /** sayfa başlığındaki iki ilaç adı: "Interaction between A and B" */
  a: string;
  b: string;
  level: string;
  mechanisms: string[];
  /** etkileşimde ne olduğu; kayıt vermiyorsa null */
  interaction: string | null;
  /** klinik yönetim önerisi; kayıt vermiyorsa null */
  management: string | null;
  /** "[1] Yazar … (yıl)" biçiminde dayanaklar; yoksa boş dizi */
  references: string[];
}

const NAMED: Record<string, string> = { quot: '"', amp: '&', lt: '<', gt: '>', apos: "'", nbsp: ' ' };

export function decodeEntities(s: string): string {
  return s.replace(/&(#x[0-9a-f]+|#\d+|[a-z]+);/gi, (m, e: string) => {
    if (e[0] === '#') {
      const code = e[1].toLowerCase() === 'x' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10);
      return Number.isFinite(code) && code > 0 && code < 0x110000 ? String.fromCodePoint(code) : m;
    }
    return NAMED[e.toLowerCase()] ?? m;
  });
}

/** Etiketleri atar, varlıkları çözer, boşlukları sadeleştirir. */
export function plainText(html: string): string {
  return decodeEntities(html.replace(/<[^>]*>/g, ' ')).replace(/\s+/g, ' ').trim();
}

const EMPTY = new Set(['', '-', 'none', 'n/a']);
const orNull = (s: string) => (EMPTY.has(s.toLowerCase()) ? null : s);

/** `<td class="key">Etiket</td><td …>içerik</td>` satırının içeriği. */
function row(html: string, key: string): string | null {
  const re = new RegExp(`<td[^>]*class="key"[^>]*>\\s*${key}\\s*</td>\\s*<td[^>]*>([\\s\\S]*?)</td>`, 'i');
  const m = re.exec(html);
  return m ? m[1] : null;
}

export function parseInteraction(html: string, id: number): InteractionDetail | null {
  const head = /Interaction between\s*<strong[^>]*>([\s\S]*?)<\/strong>\s*and\s*<strong[^>]*>([\s\S]*?)<\/strong>/i.exec(html);
  if (!head) return null;
  const a = plainText(head[1]);
  const b = plainText(head[2]);
  // Başlık bloğundaki rozetler: ilki şiddet, kalanlar mekanizma.
  const after = html.slice(head.index, head.index + 2500);
  const badges = [...after.matchAll(/<span class="badge[^"]*"[^>]*>([\s\S]*?)<\/span>/gi)].map((m) => plainText(m[1])).filter(Boolean);
  const [level = '', ...mechanisms] = badges;

  const interaction = row(html, 'Interaction');
  const management = row(html, 'Management');
  const refs = row(html, 'References');
  const references = refs
    ? [...refs.matchAll(/<span[^>]*class="d-block[^"]*"[^>]*>([\s\S]*?)<\/span>/gi)].map((m) => plainText(m[1])).filter(Boolean)
    : [];
  return {
    id,
    a,
    b,
    level,
    mechanisms,
    interaction: interaction ? orNull(plainText(interaction)) : null,
    management: management ? orNull(plainText(management)) : null,
    references,
  };
}
