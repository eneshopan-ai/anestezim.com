import { EN, L } from '../lib/lang';
import { useEffect, useState } from 'react';
import type { Drug, Pair } from '../lib/data';
import { ddinterPairUrl, mechanismsOf } from '../lib/data';
import { DetailError, fetchDetail, type InteractionDetail } from '../lib/detail';
import { localize, type Memory } from '../lib/localize';
import { loadMemory } from '../lib/memory';
import { MECH } from '../lib/severity';
import { Icon } from './Icon';

type State = { status: 'loading' } | { status: 'ok'; detail: InteractionDetail } | { status: 'error'; message: string; kind: DetailError['kind'] };

function fullyTranslated(d: InteractionDetail, names: [string, string], memory: Memory) {
  return [d.interaction, d.management].every((t) => {
    if (!t) return true;
    const l = localize(t, names, memory);
    return l.translated === l.total;
  });
}

const googleUrl = (text: string) => {
  const url = `https://translate.google.com/?sl=en&tl=tr&op=translate&text=${encodeURIComponent(text)}`;
  return url.length <= 4000 ? url : null;
};

/** Bir metin alanı: çevrilebilen cümleler Türkçe, çevrilemeyenler özgün İngilizcesiyle. */
function Field({ title, text, names, memory }: { title: string; text: string; names: [string, string]; memory: Memory | null }) {
  const loc = memory ? localize(text, names, memory) : null;
  const partial = loc && loc.translated > 0 && loc.translated < loc.total;
  return (
    <section>
      <h4>{title}</h4>
      {!loc || loc.translated === 0 ? (
        <p lang="en">{text}</p>
      ) : (
        <>
          <p>
            {loc.segments.map((g, k) => (
              <span key={k} className={g.lang === 'en' ? 'seg-en' : undefined} lang={g.lang}>
                {g.text}{' '}
              </span>
            ))}
          </p>
          {partial && <p className="ev-note">{L('İngilizce bırakılan cümleler (eğik) henüz Türkçeleştirilmemiştir.', 'Sentences in italics have not been translated.')}</p>}
          <details className="orig">
            <summary>{L('Özgün İngilizce metin', 'Original English text')}</summary>
            <p lang="en">{text}</p>
          </details>
        </>
      )}
    </section>
  );
}

/** Kart açıldığında DDInter kaydının metnini getirir: ne olur, ne yapılmalı, dayanak. */
export function Explain({ a, b, pair }: { a: Drug; b: Drug; pair: Pair }) {
  const [state, setState] = useState<State>({ status: 'loading' });
  const [attempt, setAttempt] = useState(0);
  const [memory, setMemory] = useState<Memory | null>(null);

  useEffect(() => {
    let alive = true;
    if (EN) return; // İngilizce sürümde DDInter'in özgün metni gösterilir
    loadMemory().then((m) => alive && setMemory(m), () => undefined); // yüklenemezse metin İngilizce kalır
    return () => {
      alive = false;
    };
  }, []);

  useEffect(() => {
    let alive = true;
    setState({ status: 'loading' });
    fetchDetail(pair.interactionId, a.name, b.name).then(
      (detail) => alive && setState({ status: 'ok', detail }),
      (e: unknown) =>
        alive &&
        setState({
          status: 'error',
          message: e instanceof Error ? e.message : L('Bilinmeyen hata', 'Unknown error'),
          kind: e instanceof DetailError ? e.kind : 'upstream',
        }),
    );
    return () => {
      alive = false;
    };
  }, [pair.interactionId, a.name, b.name, attempt]);

  const link = (
    <a href={ddinterPairUrl(pair)} target="_blank" rel="noreferrer">
      {L('DDInter’de aç', 'Open in DDInter')} <Icon name="external" size={12} />
    </a>
  );

  if (state.status === 'loading') {
    return (
      <div className="explain" role="status">
        <p className="ev-line muted">{L('DDInter kaydı getiriliyor…', 'Fetching the DDInter record…')}</p>
      </div>
    );
  }

  if (state.status === 'error' && state.kind === 'unavailable') {
    return (
      <div className="explain">
        <p className="ev-line">
          <strong>{L('Ne olur? Açıklama ve yönetim:', 'What happens? Description and management:')}</strong>{' '}
          {L('bu çiftin DDInter kaydında okuyun', 'read it in the DDInter record of this pair')} · {link}
        </p>
      </div>
    );
  }

  if (state.status === 'error') {
    return (
      <div className="explain">
        <p className="ev-line">
          <strong>{L('Açıklama getirilemedi:', 'The description could not be fetched:')}</strong> {state.message}.{' '}
          {state.kind !== 'mismatch' && (
            <button className="link-btn" onClick={() => setAttempt((n) => n + 1)}>
              {L('Tekrar dene', 'Try again')}
            </button>
          )}
          {' · '}
          {link}
        </p>
        {state.kind === 'offline' && <p className="ev-note">{L('Açıklamalar çevrimiçi getirilir; çevrimdışı modda yalnızca düzey ve mekanizma görünür.', 'Descriptions are fetched online; offline, only the level and the mechanism are shown.')}</p>}
      </div>
    );
  }

  const d = state.detail;
  const mech = mechanismsOf(pair.mech);
  const full = [d.interaction, d.management].filter(Boolean).join('\n\n');
  const google = full && memory && fullyTranslated(d, [a.name, b.name], memory) ? null : full ? googleUrl(full) : null;
  return (
    <div className="explain">
      {d.interaction ? (
        <Field title={L('Ne olur?', 'What happens?')} text={d.interaction} names={[a.name, b.name]} memory={memory} />
      ) : (
        <p className="ev-line">
          <strong>{L('DDInter bu kayıt için açıklama vermiyor.', 'DDInter gives no description for this record.')}</strong>{' '}
          {L(
            '“Sınıflandırılmamış” kayıtlar advers olay raporlarından veri madenciliğiyle türetilmiştir; mekanizması ve klinik anlamı doğrulanmamıştır.',
            '“Unclassified” records were derived from adverse event reports by data mining; their mechanism and clinical meaning have not been verified.',
          )}
        </p>
      )}
      {d.management && <Field title={L('Ne yapılmalı? (yönetim)', 'What to do? (management)')} text={d.management} names={[a.name, b.name]} memory={memory} />}
      {mech.length > 0 && d.interaction && (
        <section>
          <h4>{L('Mekanizma', 'Mechanism')}</h4>
          <ul className="mech-expl">
            {mech.map((m) => (
              <li key={m}>
                <strong>{MECH[m].label}.</strong> {MECH[m].definition}
              </li>
            ))}
          </ul>
        </section>
      )}
      {d.references.length > 0 && (
        <details className="refs-box">
          <summary>{L('Dayanak literatür', 'Supporting literature')} ({d.references.length})</summary>
          <ol lang="en">
            {d.references.map((r, k) => (
              <li key={k}>{r.replace(/^\[\d+\]\s*/, '')}</li>
            ))}
          </ol>
        </details>
      )}
      <p className="ev-note">
        {L(
          'Kaynak: DDInter 2.0 (CC BY-NC-SA 4.0). Türkçe cümleler, DDInter’in özgün metninden yapay zekâ ile hazırlanmış bir çeviri belleğiyle gösterilir; uzman tarafından gözden geçirilmemiştir, resmi çeviri değildir. Özgün metin her zaman verilir.',
          'Source: DDInter 2.0 (CC BY-NC-SA 4.0), original text.',
        )}{' '}
        {link}
        {!EN && google && (
          <>
            {' · '}
            <a href={google} target="_blank" rel="noreferrer">
              Tüm metni Google Çeviri’de aç <Icon name="external" size={12} />
            </a>{' '}
            <span className="muted">(tıklarsanız metin Google’a gönderilir)</span>
          </>
        )}
      </p>
    </div>
  );
}
