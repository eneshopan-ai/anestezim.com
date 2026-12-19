import { useCallback, useEffect, useState } from 'react';

// Tarayıcı depolaması gizli pencerede ya da engellenmiş site verisinde
// erişilemez olabilir; her okuma/yazma güvenli şekilde sarılır ve uygulama
// depolama olmadan da çalışır.

const PREFIX = 'blok-atlasi:';
const EVENT = 'blok-atlasi-storage';

export function readStore<T>(key: string, fallback: T): T {
  try {
    const raw = window.localStorage.getItem(PREFIX + key);
    return raw == null ? fallback : (JSON.parse(raw) as T);
  } catch {
    return fallback;
  }
}

export function writeStore<T>(key: string, value: T): void {
  try {
    window.localStorage.setItem(PREFIX + key, JSON.stringify(value));
  } catch {
    /* depolama yoksa yalnızca bellekte kalır */
  }
  window.dispatchEvent(new CustomEvent(EVENT, { detail: key }));
}

/** Kalıcı durum; aynı anahtarı kullanan tüm bileşenler senkron kalır. */
export function useStored<T>(key: string, fallback: T): [T, (next: T | ((prev: T) => T)) => void] {
  const [value, setValue] = useState<T>(() => readStore(key, fallback));

  useEffect(() => {
    const onChange = (e: Event) => {
      if ((e as CustomEvent).detail === key) setValue(readStore(key, fallback));
    };
    window.addEventListener(EVENT, onChange);
    return () => window.removeEventListener(EVENT, onChange);
    // fallback yalnızca ilk değer için kullanılır; bağımlılık değildir.
  }, [key]);

  const update = useCallback(
    (next: T | ((prev: T) => T)) => {
      const resolved =
        typeof next === 'function' ? (next as (p: T) => T)(readStore(key, fallback)) : next;
      setValue(resolved);
      writeStore(key, resolved);
    },
    [key],
  );

  return [value, update];
}

export function useSaved() {
  const [saved, setSaved] = useStored<string[]>('saved', []);
  const toggle = (id: string) =>
    setSaved((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [id, ...prev]));
  return { saved, isSaved: (id: string) => saved.includes(id), toggle };
}

export function useRecent() {
  const [recent, setRecent] = useStored<string[]>('recent', []);
  const push = useCallback(
    (id: string) => setRecent((prev) => [id, ...prev.filter((x) => x !== id)].slice(0, 8)),
    [setRecent],
  );
  return { recent, push };
}

export function useProgress() {
  const [progress, setProgress] = useStored<Record<string, string[]>>('progress', {});
  const markRead = useCallback(
    (blockId: string, section: string) =>
      setProgress((prev) => {
        const done = prev[blockId] ?? [];
        return done.includes(section) ? prev : { ...prev, [blockId]: [...done, section] };
      }),
    [setProgress],
  );
  return { progress, markRead };
}
