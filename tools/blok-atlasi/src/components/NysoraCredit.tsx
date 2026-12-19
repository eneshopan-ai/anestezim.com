import { Icon } from './Icon';

/** İçeriğin NYSORA'ya ait olduğunu açıkça belirten kaynak etiketi. */
export function NysoraCredit({ compact = false }: { compact?: boolean }) {
  return (
    <a className={`credit${compact ? ' compact' : ''}`} href="https://www.nysora.com/" target="_blank" rel="noreferrer">
      <span className="credit-mark" aria-hidden="true">
        N
      </span>
      <span style={{ minWidth: 0 }}>
        <strong>İçerik kaynağı: NYSORA</strong>
        {!compact && <span>Metin, görsel ve videolar nysora.com'a aittir ve oradan açılır.</span>}
      </span>
      <Icon name="external" size={16} />
    </a>
  );
}
