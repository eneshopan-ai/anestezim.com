import { useEffect } from 'react';
import { Link, useParams } from 'react-router-dom';
import { catalogById, citationOrder, noteById } from '../data';
import { TopBar } from '../components/Chrome';
import { sections } from '../components/sections';
import { useProgress } from '../lib/storage';
import { SaveButton } from './Block';
import { NotFound } from './NotFound';

export function SectionPage() {
  const { id = '', section = '' } = useParams();
  const block = noteById[id];
  const title = catalogById[id]?.name ?? block?.name;
  const idx = sections.findIndex((s) => s.key === section);
  const { markRead } = useProgress();

  useEffect(() => {
    if (block && idx >= 0) markRead(block.id, sections[idx].key);
    window.scrollTo({ top: 0 });
  }, [block, idx, markRead]);

  if (!block || idx < 0) return <NotFound />;
  const s = sections[idx];
  const prev = sections[idx - 1];
  const next = sections[idx + 1];
  const order = citationOrder(block);

  return (
    <article>
      <TopBar title={title} chip={s.title} right={<SaveButton id={block.id} />} />
      <div className="progress" role="progressbar" aria-valuemin={1} aria-valuemax={sections.length} aria-valuenow={idx + 1}>
        <span style={{ width: `${((idx + 1) / sections.length) * 100}%` }} />
      </div>

      <div className="prose">{s.render(block, order)}</div>

      <nav className="pager" aria-label="Bölüm gezinmesi">
        {prev ? (
          <Link to={`/blok/${block.id}/ozet/${prev.key}`} replace>
            <small>Önceki</small>
            <strong>{prev.title}</strong>
          </Link>
        ) : (
          <Link to={`/blok/${block.id}/ozet`} replace>
            <small>Geri</small>
            <strong>Özet bölümleri</strong>
          </Link>
        )}
        {next ? (
          <Link to={`/blok/${block.id}/ozet/${next.key}`} className="next" replace>
            <small>Sonraki</small>
            <strong>{next.title}</strong>
          </Link>
        ) : (
          <Link to={`/blok/${block.id}`} className="next" replace>
            <small>Bitti</small>
            <strong>NYSORA sayfasına dön</strong>
          </Link>
        )}
      </nav>
    </article>
  );
}
