import type { Db } from '../lib/data';
import { LEVELS } from '../lib/severity';

const LETTER = { major: 'M', moderate: 'O', minor: 'm', unknown: '?' } as const;

export function Matrix({ db, list, onCell }: { db: Db; list: number[]; onCell: (i: number, j: number) => void }) {
  return (
    <div className="matrix-wrap" role="region" aria-label="Etkileşim matrisi" tabIndex={0}>
      <table className="matrix">
        <thead>
          <tr>
            <th aria-hidden="true" />
            {list.map((j) => (
              <th key={j} scope="col" className="mx-col">
                <span>{db.drugs[j].name}</span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {list.map((i, r) => (
            <tr key={i}>
              <th scope="row" className="mx-row">
                {db.drugs[i].name}
              </th>
              {list.map((j, c) => {
                if (r === c) return <td key={j} className="mx-self" aria-hidden="true" />;
                const p = db.pair(i, j);
                if (!p)
                  return (
                    <td key={j} className="mx-none" title={`${db.drugs[i].name} × ${db.drugs[j].name}: DDInter'de kayıt yok`}>
                      <span aria-label="kayıt yok">·</span>
                    </td>
                  );
                const info = LEVELS[p.level];
                return (
                  <td key={j} className={`mx-cell sev-${info.key}`}>
                    <button
                      onClick={() => onCell(i, j)}
                      title={`${db.drugs[i].name} × ${db.drugs[j].name}: ${info.label}`}
                      aria-label={`${db.drugs[i].name} ve ${db.drugs[j].name}: ${info.label}`}
                    >
                      {LETTER[info.key]}
                    </button>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
