import { Link } from 'react-router-dom';
import { catalogById } from '../data';
import { TopBar } from '../components/Chrome';
import { Icon } from '../components/Icon';
import { useStored } from '../lib/storage';
import { currentStreak, dayKey, emptyStreak, questionForDay, recordAnswer, type StreakState } from '../lib/daily';

export function DailyPage() {
  const today = dayKey();
  const q = questionForDay(today);
  const [streak, setStreak] = useStored<StreakState>('streak', emptyStreak);
  const chosen = streak.answers[today];
  const answered = chosen !== undefined;
  const block = catalogById[q.blockId];

  return (
    <div>
      <TopBar title="Günün sorusu" chip={new Date().toLocaleDateString('tr-TR', { day: 'numeric', month: 'long' })} />

      <div className="chip-row" style={{ marginBottom: 14 }}>
        <span className="chip warn">
          <Icon name="flame" size={16} filled /> {currentStreak(streak, today)} günlük seri
        </span>
        <span className="chip neutral">En iyi: {streak.best}</span>
        <span className="chip neutral">{block.name}</span>
      </div>

      <h2 style={{ fontSize: 22, lineHeight: 1.35, margin: '6px 0 18px' }}>{q.question}</h2>

      <div className="list" role="radiogroup" aria-label="Seçenekler">
        {q.options.map((opt, i) => {
          const state = !answered ? '' : i === q.answer ? 'correct' : i === chosen ? 'wrong' : '';
          return (
            <button
              key={i}
              className={`option ${state}`}
              disabled={answered}
              role="radio"
              aria-checked={chosen === i}
              onClick={() => setStreak((s) => recordAnswer(s, today, i))}
            >
              <span className="key">{String.fromCharCode(65 + i)}</span>
              <span>{opt}</span>
            </button>
          );
        })}
      </div>

      {answered && (
        <div className={`callout ${chosen === q.answer ? 'info' : 'warn'}`} aria-live="polite">
          <strong>{chosen === q.answer ? 'Doğru!' : 'Doğru yanıt: ' + String.fromCharCode(65 + q.answer)}</strong>
          {q.explanation}
          <div style={{ marginTop: 12 }}>
            <Link to={`/blok/${block.id}`} style={{ fontWeight: 700, textDecoration: 'underline' }}>
              {block.name} — NYSORA'da oku →
            </Link>
          </div>
        </div>
      )}

      {answered && (
        <p className="muted" style={{ textAlign: 'center', marginTop: 20, fontSize: 15 }}>
          Yeni soru yarın. Serini korumak için her gün bir soru yanıtla.
        </p>
      )}
    </div>
  );
}
