// Arayüz dili. Aynı derleme iki adreste yayınlanır: /etkilesim-atlasi/ (<html lang="tr">) ve
// /en/etkilesim-atlasi/ (<html lang="en">). Dil sayfa açılırken <html lang> değerinden okunur.
// Veri (ilaç adları, düzeyler, mekanizmalar) iki dilde aynıdır; yalnızca arayüz metinleri değişir.

export const EN = typeof document !== 'undefined' && document.documentElement.lang === 'en';

/** Geçerli dildeki metin: L('Türkçe', 'English') */
export const L = <T>(tr: T, en: T): T => (EN ? en : tr);

const LOCALE = EN ? 'en-GB' : 'tr-TR';

export const num = (x: number) => x.toLocaleString(LOCALE);
export const shortDate = (d: Date) => d.toLocaleDateString(LOCALE, { day: '2-digit', month: '2-digit', year: 'numeric' });
/** 2026-11-23 → 23.11.2026 (tr) · 23/11/2026 (en) */
export const isoDate = (s: string) => s.split('-').reverse().join(EN ? '/' : '.');
