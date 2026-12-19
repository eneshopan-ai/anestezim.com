// Tek renkli çizgi ikonlar (currentColor).

const PATHS: Record<string, string> = {
  search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14Zm9 16-4.35-4.35',
  close: 'M6 6l12 12M18 6 6 18',
  plus: 'M12 5v14M5 12h14',
  external: 'M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5',
  chevron: 'm9 6 6 6-6 6',
  down: 'm6 9 6 6 6-6',
  sun: 'M12 4V2M12 22v-2M4.93 4.93 3.51 3.51M20.49 20.49l-1.42-1.42M4 12H2M22 12h-2M4.93 19.07l-1.42 1.42M20.49 3.51l-1.42 1.42M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10Z',
  moon: 'M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5Z',
  list: 'M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01',
  grid: 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z',
  print: 'M7 9V3h10v6M7 17H5a1 1 0 0 1-1-1v-5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v5a1 1 0 0 1-1 1h-2M7 14h10v7H7z',
  copy: 'M9 9h10v11H9zM5 15V4h10',
  share: 'M8.6 13.5l6.8 4M15.4 6.5l-6.8 4M18 3a3 3 0 1 1 0 6 3 3 0 0 1 0-6ZM6 9a3 3 0 1 1 0 6 3 3 0 0 1 0-6Zm12 6a3 3 0 1 1 0 6 3 3 0 0 1 0-6Z',
  paste: 'M9 4h6v3H9zM9 5H6a1 1 0 0 0-1 1v14a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V6a1 1 0 0 0-1-1h-3M9 12h6M9 16h4',
  info: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm0 8v5m0-8h.01',
  alert: 'M12 3 2 20h20L12 3Zm0 6v5m0 3h.01',
  book: 'M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5Zm0 14a2 2 0 0 1 2-2h13',
  doc: 'M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6',
  pill: 'M10.5 20.5a5 5 0 0 1-7-7l6-6a5 5 0 0 1 7 7l-6 6ZM8.5 8.5l7 7',
  trash: 'M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3',
  check: 'm5 12 5 5 9-10',
  flask: 'M9 3h6M10 3v6L4.5 18.5A1.7 1.7 0 0 0 6 21h12a1.7 1.7 0 0 0 1.5-2.5L14 9V3M7 15h10',
};

export function Icon({ name, size = 18, title }: { name: keyof typeof PATHS | string; size?: number; title?: string }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden={title ? undefined : true}
      role={title ? 'img' : undefined}
      className="icon"
    >
      {title && <title>{title}</title>}
      <path d={PATHS[name] ?? ''} />
    </svg>
  );
}

export function Logo({ size = 30 }: { size?: number }) {
  // public/icons/icon.svg'nin sadeleştirilmiş hâli: iki kapsül çarpı oluşturur (etkileşim).
  return (
    <svg width={size} height={size} viewBox="0 0 512 512" aria-hidden="true" className="logo">
      <defs>
        <linearGradient id="lg-bg" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#7C6CFF" />
          <stop offset="0.55" stopColor="#5140EA" />
          <stop offset="1" stopColor="#2E20B8" />
        </linearGradient>
        <linearGradient id="lg-coral" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FF8A5B" />
          <stop offset="1" stopColor="#FF3D6E" />
        </linearGradient>
        <linearGradient id="lg-aqua" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#2DF0C8" />
          <stop offset="1" stopColor="#12A8F0" />
        </linearGradient>
        <linearGradient id="lg-shell" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#DCE3FF" />
        </linearGradient>
        <clipPath id="lg-cap">
          <rect x="-170" y="-66" width="340" height="132" rx="66" />
        </clipPath>
      </defs>
      <rect width="512" height="512" rx="116" fill="url(#lg-bg)" />
      <g transform="translate(256 256) rotate(45) scale(1.12)">
        <g clipPath="url(#lg-cap)">
          <rect x="-170" y="-66" width="170" height="132" fill="url(#lg-coral)" />
          <rect x="0" y="-66" width="170" height="132" fill="url(#lg-shell)" />
        </g>
      </g>
      <g transform="translate(256 256) rotate(-45) scale(1.12)">
        <g clipPath="url(#lg-cap)">
          <rect x="-170" y="-66" width="170" height="132" fill="url(#lg-shell)" />
          <rect x="0" y="-66" width="170" height="132" fill="url(#lg-aqua)" />
        </g>
      </g>
    </svg>
  );
}
