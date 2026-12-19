import { quiz, type QuizQuestion } from '../data';

/** Yerel takvim gününü YYYY-MM-DD olarak döndürür. */
export function dayKey(d = new Date()): string {
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${d.getFullYear()}-${m}-${day}`;
}

function daysSinceEpoch(key: string): number {
  const [y, m, d] = key.split('-').map(Number);
  return Math.floor(Date.UTC(y, m - 1, d) / 86_400_000);
}

/**
 * Günün sorusu: gün numarasına göre deterministik seçim. Aynı gün herkes aynı
 * soruyu görür; ardışık günlerde soru sırası karışık olsun diye adım olarak
 * soru sayısıyla aralarında asal bir çarpan kullanılır.
 */
export function questionForDay(key: string, pool: QuizQuestion[] = quiz): QuizQuestion {
  const n = pool.length;
  let step = 7;
  while (gcd(step, n) !== 1) step++;
  const idx = (((daysSinceEpoch(key) * step) % n) + n) % n;
  return pool[idx];
}

function gcd(a: number, b: number): number {
  return b === 0 ? a : gcd(b, a % b);
}

export interface StreakState {
  /** Son yanıtlanan gün. */
  last?: string;
  count: number;
  best: number;
  /** Gün -> verilen yanıt indeksi. */
  answers: Record<string, number>;
}

export const emptyStreak: StreakState = { count: 0, best: 0, answers: {} };

/** Bugünün yanıtını kaydeder; dün de yanıtlandıysa seri devam eder. */
export function recordAnswer(state: StreakState, today: string, choice: number): StreakState {
  if (state.answers[today] !== undefined) return state;
  const continues = state.last !== undefined && daysSinceEpoch(today) - daysSinceEpoch(state.last) === 1;
  const count = continues ? state.count + 1 : 1;
  return {
    last: today,
    count,
    best: Math.max(state.best, count),
    answers: { ...state.answers, [today]: choice },
  };
}

/** Bugün ya da dün yanıt verilmediyse seri sıfırlanmış sayılır. */
export function currentStreak(state: StreakState, today: string): number {
  if (!state.last) return 0;
  const gap = daysSinceEpoch(today) - daysSinceEpoch(state.last);
  return gap <= 1 ? state.count : 0;
}
