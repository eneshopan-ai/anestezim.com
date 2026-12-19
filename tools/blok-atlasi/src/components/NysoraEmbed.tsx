import { useEffect, useMemo, useState } from 'react';
import { embedUrl } from '../data';
import { Icon } from './Icon';

/*
 * NYSORA önizleme kartı.
 * nysora.com bir WordPress sitesidir; WordPress her yazı için yayıncının
 * gömülmesine izin verdiği bir "embed" kartı sunar (başlık, özet, görsel ve
 * bağlantı). Kart, wp-embed protokolüyle yüksekliğini postMessage ile
 * bildirir. Bu bildirim gelene kadar (ya da hiç gelmezse) yerine NYSORA'ya
 * bağlantı veren sade bir kart gösterilir; böylece boş bir çerçeve görünmez.
 */

const NYSORA_ORIGIN = /^https:\/\/(www\.)?nysora\.com$/;

export function NysoraEmbed({ url, title }: { url: string; title: string }) {
  const secret = useMemo(() => Math.random().toString(36).slice(2, 12), []);
  const [height, setHeight] = useState<number | null>(null);

  useEffect(() => {
    const onMessage = (e: MessageEvent) => {
      if (!NYSORA_ORIGIN.test(e.origin)) return;
      const d = e.data as { message?: string; value?: unknown; secret?: string };
      if (!d || d.secret !== secret) return;
      if (d.message === 'height' && typeof d.value === 'number') {
        setHeight(Math.min(Math.max(d.value, 120), 900));
      }
      if (d.message === 'link' && typeof d.value === 'string') {
        try {
          const target = new URL(d.value);
          if (NYSORA_ORIGIN.test(target.origin)) window.open(target.href, '_blank', 'noopener');
        } catch {
          /* geçersiz adres yok sayılır */
        }
      }
    };
    window.addEventListener('message', onMessage);
    return () => window.removeEventListener('message', onMessage);
  }, [secret]);

  return (
    <div className="embed-wrap">
      {height === null && (
        <a className="embed-fallback" href={url} target="_blank" rel="noreferrer">
          <span className="credit-mark" aria-hidden="true">
            N
          </span>
          <span style={{ minWidth: 0 }}>
            <strong>{title}</strong>
            <span>nysora.com</span>
          </span>
          <Icon name="external" size={18} />
        </a>
      )}
      <iframe
        className={`nysora-embed${height === null ? ' pending' : ''}`}
        title={`NYSORA önizlemesi: ${title}`}
        src={`${embedUrl(url)}#?secret=${secret}`}
        data-secret={secret}
        sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"
        style={height === null ? undefined : { height }}
      />
    </div>
  );
}
