// Çeviri belleğini yalnızca bir etkileşim paneli açıldığında, bir kez yükler.
import type { Memory } from './localize';

let loading: Promise<Memory> | null = null;

export function loadMemory(): Promise<Memory> {
  loading ??= import('../data/tm.json').then((m) => (m.default as { sentences: Memory }).sentences);
  return loading;
}
