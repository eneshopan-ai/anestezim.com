import { useEffect, useState } from 'react';
import type { Drug } from './data';
import { fetchLabel, type Label } from './fda';

export type LabelState =
  | { status: 'loading' }
  | { status: 'ok'; label: Label }
  | { status: 'none' }
  | { status: 'error' };

/** Seçili ilaçların FDA prospektüslerini (en çok 3 eşzamanlı istekle) yükler. */
export function useLabels(drugs: Drug[], enabled: boolean): Map<number, LabelState> {
  const [states, setStates] = useState<Map<number, LabelState>>(new Map());
  const ids = drugs.map((d) => d.idx).join(',');

  useEffect(() => {
    if (!enabled) return;
    let alive = true;
    // Önceki çalıştırmada yarıda kalanlar da kuyruğa girer; fetchLabel aynı
    // ilaç için tek bir isteği paylaştırdığından tekrar ağ isteği oluşmaz.
    const queue = drugs.filter((d) => {
      const s = states.get(d.idx);
      return !s || s.status === 'loading' || s.status === 'error';
    });
    if (!queue.length) return;
    setStates((prev) => {
      const next = new Map(prev);
      for (const d of queue) next.set(d.idx, { status: 'loading' });
      return next;
    });
    const set = (idx: number, s: LabelState) =>
      alive &&
      setStates((prev) => {
        const next = new Map(prev);
        next.set(idx, s);
        return next;
      });
    let cursor = 0;
    const worker = async () => {
      while (alive && cursor < queue.length) {
        const d = queue[cursor++];
        try {
          const label = await fetchLabel(d);
          set(d.idx, label ? { status: 'ok', label } : { status: 'none' });
        } catch {
          set(d.idx, { status: 'error' });
        }
      }
    };
    void Promise.all([worker(), worker(), worker()]);
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ids, enabled]);

  return states;
}
