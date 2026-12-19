import { describe, expect, it } from 'vitest';
import { currentStreak, emptyStreak, questionForDay, recordAnswer } from '../src/lib/daily';
import { fold, highlight, search } from '../src/lib/search';
import { quiz } from '../src/data';
import { mgPerMl } from '../src/pages/Tools';

describe('günlük soru', () => {
  it('aynı gün için hep aynı soruyu seçer', () => {
    expect(questionForDay('2026-10-26').id).toBe(questionForDay('2026-10-26').id);
  });

  it('art arda günlerde farklı soru gelir ve soru havuzunun tamamı dolaşılır', () => {
    const seen = new Set<string>();
    const start = Date.UTC(2026, 0, 1);
    for (let i = 0; i < quiz.length; i++) {
      const d = new Date(start + i * 86_400_000);
      const key = d.toISOString().slice(0, 10);
      seen.add(questionForDay(key).id);
    }
    expect(seen.size).toBe(quiz.length);
  });

  it('ardışık günlerde seri artar, gün atlanınca sıfırdan başlar', () => {
    let s = recordAnswer(emptyStreak, '2026-10-24', 0);
    s = recordAnswer(s, '2026-10-25', 1);
    expect(s.count).toBe(2);
    expect(currentStreak(s, '2026-10-26')).toBe(2);
    expect(currentStreak(s, '2026-10-27')).toBe(0);
    s = recordAnswer(s, '2026-10-28', 0);
    expect(s.count).toBe(1);
    expect(s.best).toBe(2);
  });

  it('aynı gün ikinci yanıt kaydedilmez', () => {
    const s = recordAnswer(emptyStreak, '2026-10-26', 2);
    expect(recordAnswer(s, '2026-10-26', 0)).toBe(s);
  });

  it('ay ve yıl geçişlerinde seri devam eder', () => {
    let s = recordAnswer(emptyStreak, '2026-12-31', 0);
    s = recordAnswer(s, '2027-01-01', 0);
    expect(s.count).toBe(2);
  });
});

describe('arama', () => {
  it('Türkçe karakter ve büyük harf duyarsızdır', () => {
    expect(fold('KALÇA Kırığı')).toBe('kalca kirigi');
    expect(fold('İnterskalen')).toBe('interskalen');
  });

  it('blok adı eşleşmeleri üst sıradadır', () => {
    expect(search('aksiller')[0].block.id).toBe('aksiller');
    expect(search('PENG')[0].block.id).toBe('peng');
  });

  it('içerikte geçen terimlerle bulur', () => {
    const ids = search('frenik').map((h) => h.block.id);
    expect(ids).toContain('interskalen');
    expect(ids).toContain('supraklavikular');
  });

  it('tüm terimlerin eşleşmesini ister', () => {
    expect(search('aksiller zzzz')).toHaveLength(0);
  });

  it('vurgulama metni bozmadan parçalar', () => {
    const parts = highlight('Kalça kırığı analjezisi', 'kalca');
    expect(parts.map((p) => p.text).join('')).toBe('Kalça kırığı analjezisi');
    expect(parts[0]).toEqual({ text: 'Kalça', hit: true });
  });
});

describe('doz hesabı', () => {
  it('yüzde konsantrasyonu mg/mL\'ye çevirir (%1 = 10 mg/mL)', () => {
    expect(mgPerMl(1)).toBe(10);
    expect(mgPerMl(0.5)).toBe(5);
    expect(mgPerMl(0.375)).toBeCloseTo(3.75);
  });
});
