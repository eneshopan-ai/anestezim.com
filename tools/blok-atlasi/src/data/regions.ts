import type { Region } from './types';

export const regions: Region[] = [
  {
    id: 'bas-boyun',
    name: 'Baş & Boyun',
    short: 'Baş-Boyun',
    description: 'Servikal pleksus ve boyun cerrahisinde kullanılan bloklar.',
    tint: ['#2f6fed', '#7aa7ff'],
  },
  {
    id: 'ust-ekstremite',
    name: 'Üst Ekstremite',
    short: 'Üst Ekstremite',
    description: 'Brakiyal pleksusun interskalen düzeyden aksillaya kadar blokları.',
    tint: ['#0f9d8a', '#5fd3c0'],
  },
  {
    id: 'alt-ekstremite',
    name: 'Alt Ekstremite',
    short: 'Alt Ekstremite',
    description: 'Lumbal ve sakral pleksus dalları: kalça, diz, ayak bileği.',
    tint: ['#7b4dff', '#b39dff'],
  },
  {
    id: 'toraks-karin',
    name: 'Toraks & Karın Duvarı',
    short: 'Toraks-Karın',
    description: 'Fasyal plan blokları: göğüs duvarı, paraspinal ve karın duvarı.',
    tint: ['#e2622d', '#ffab7a'],
  },
];

export const regionById = Object.fromEntries(regions.map((r) => [r.id, r])) as Record<
  Region['id'],
  Region
>;
