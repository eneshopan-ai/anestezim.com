import type { BrandDb } from '../lib/brands';
import type { Db } from '../lib/data';
import { MECHANISMS } from '../lib/data';
import { isoDate, num } from '../lib/lang';
import { LEVELS, LEVEL_ORDER, MECH } from '../lib/severity';
import { ONC_RESULTS } from '../lib/validation';
import { Ref, ReferenceList } from './Sources';

// Kaynaklar sayfasının (Sources.tsx) İngilizcesi. Türkçe metin değişirse burası da güncellenmelidir.

/** ONC sınıf adları (Phansalkar 2012, Tablo 2); anahtar: sınıf numarası */
const ONC_EN: Record<string, string> = {
  '3': 'Amphetamine derivatives – MAO inhibitors',
  '4': 'Atazanavir – proton pump inhibitors',
  '6': 'Febuxostat – azathioprine/mercaptopurine',
  '8': 'SSRIs/SNRIs – MAO inhibitors',
  '11': 'Irinotecan – CYP3A4 inhibitors',
  '16': 'Narcotic analgesics – MAO inhibitors',
  '20': 'Tricyclic antidepressants – MAO inhibitors',
  '22': 'Ramelteon – CYP1A2 inhibitors',
  '23': 'Strong CYP3A4 inducers – protease inhibitors',
  '25': 'Simvastatin/lovastatin – CYP3A4 inhibitors',
  '27': 'CYP3A4 inhibitors – ergot alkaloids',
  '28': 'Tizanidine – CYP1A2 inhibitors',
  '30': 'Tranylcypromine – procarbazine',
  '31': 'Triptans – MAO inhibitors',
};

export function SourcesEn({ db, brands }: { db: Db; brands: BrandDb | null }) {
  const m = db.meta;
  return (
    <article className="prose card">
      <p className="eyebrow">Methods and sources</p>
      <h1>Where do the data come from?</h1>
      <p className="lead">
        Interaction Atlas does not generate new interaction information. Every result is passed on unchanged from the open
        data sources listed below, which are described in peer-reviewed publications, and links to its source.
      </p>

      <h2>1. Primary source: DDInter 2.0</h2>
      <p>
        DDInter is an open-access database dedicated to drug–drug interactions <Ref k={2} />. Version 2.0 expanded the data
        coverage and added drug–food and drug–disease interactions and therapeutic duplications <Ref k={1} />. Interaction data
        were compiled from the scientific literature, package inserts and product information; each record offers a mechanism
        description, risk level, management advice and references <Ref k={1} />.
      </p>
      <dl className="facts">
        <div>
          <dt>Drugs</dt>
          <dd>{num(m.counts.drugs)}</dd>
        </div>
        <div>
          <dt>Interacting pairs</dt>
          <dd>{num(m.counts.pairs)}</dd>
        </div>
        <div>
          <dt>Data retrieved</dt>
          <dd>{isoDate(m.source.retrieved)}</dd>
        </div>
        <div>
          <dt>Licence</dt>
          <dd>
            <a href={m.source.licenseUrl} target="_blank" rel="noreferrer">
              {m.source.license}
            </a>
          </dd>
        </div>
      </dl>
      <p>
        <strong>Retrieval.</strong> The eight CSV files on the DDInter download page cover only interactions that involve drugs
        in ATC groups A, B, D, H, L, P, R and V; interactions between two cardiovascular (C) or two nervous system (N) drugs,
        for example, are not in those files. The data were therefore retrieved drug by drug from the interaction list service
        that the DDInter 2.0 website uses on each drug page. The retrieved data were compared with the CSV files, and all
        222,383 CSV rows were confirmed to be present. DDInter keeps more than one record for some pairs; in that case the
        higher level and the union of the mechanisms are shown, and the link goes to the higher-level record. All 19 rows whose
        level differs from the CSV are such double records.
      </p>
      <p>
        <strong>Details.</strong> The “What happens? Description and management” button on each interaction card leads to the
        DDInter record of the pair, which describes what happens in the interaction, the clinical management advice and the
        supporting literature. The patient’s medication list is not sent to DDInter. DDInter gives no description for records
        whose severity is “Unclassified”.
      </p>

      <h2>2. Severity classification</h2>
      <p>
        DDInter uses the categories proposed by DRUGDEX and similar sources <Ref k={1} />. The definitions below are DDInter’s
        original wording.
      </p>
      <div className="table-wrap">
        <table className="def-table">
          <thead>
            <tr>
              <th>Level</th>
              <th>Definition</th>
              <th>Records</th>
            </tr>
          </thead>
          <tbody>
            {LEVEL_ORDER.map((l) => (
              <tr key={l}>
                <td>
                  <span className={`badge sev-${LEVELS[l].key}`}>{LEVELS[l].label}</span>
                </td>
                <td>{LEVELS[l].original}</td>
                <td className="num">{num(m.counts.levels[['Unknown', 'Minor', 'Moderate', 'Major'][l]] ?? 0)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p>
        “Unclassified” records (“Unknown” in DDInter) come from the study by Tatonetti et al. <Ref k={3} />, which derived them
        from adverse event reports by data mining; they contain no mechanism description, and their level of evidence differs
        from that of the other records.
      </p>

      <h2>3. Mechanism categories</h2>
      <ul className="mech-defs">
        {MECHANISMS.map((k) => (
          <li key={k}>
            <strong>{MECH[k].label}.</strong> {MECH[k].definition}
          </li>
        ))}
      </ul>

      <h2>4. Second layer: FDA labels</h2>
      <p>
        For each selected drug, the most recent label among the structured product labels (SPL) of the US Food and Drug
        Administration (FDA) is downloaded in the browser through the openFDA application programming interface <Ref k={4} />.
        The <em>Boxed warning, Contraindications, Warnings and precautions, Warnings, Precautions</em> and{' '}
        <em>Drug interactions</em> sections of both labels of a pair are searched for the name and known synonyms of the other
        drug; the sentence containing the name is shown with the section name and a DailyMed link. Pairs that have no DDInter
        record but are mentioned in a label are listed under a separate heading.
      </p>
      <p>
        Limitation: labels often describe interactions at the level of a drug class or enzyme (e.g. “nitrates”, “strong CYP3A4
        inhibitors”); name matching does not catch these expressions. By its own statement, openFDA data should be regarded as
        unvalidated.
      </p>

      <h2>5. External validation</h2>
      <p>
        The data were tested against the ONC list of 15 interactions that an expert panel of drug knowledge base vendors,
        academic centres and the FDA considered critical enough to be contraindicated for concurrent use <Ref k={5} />. Each
        interaction class was expanded into specific drug pairs using the member drugs in Table 2 of the paper. The WHO ATC
        group N06AA was used for tricyclic antidepressants, and the class of QT-prolonging drugs, whose members are not listed
        in the paper, was left out. Of the reference drugs, only moclobemide is missing from DDInter.
      </p>
      <dl className="facts">
        <div>
          <dt>Pairs tested</dt>
          <dd>409</dd>
        </div>
        <div>
          <dt>Recorded (sensitivity)</dt>
          <dd>397 · 97.1%</dd>
        </div>
        <div>
          <dt>As major</dt>
          <dd>361 · 88.3%</dd>
        </div>
        <div>
          <dt>As moderate</dt>
          <dd>36 · 8.8%</dd>
        </div>
      </dl>
      <div className="table-wrap">
        <table className="def-table">
          <thead>
            <tr>
              <th>#</th>
              <th>Interaction class</th>
              <th className="num">Pairs</th>
              <th className="num">Recorded</th>
              <th className="num">Major</th>
            </tr>
          </thead>
          <tbody>
            {ONC_RESULTS.map(([id, label, pairs, found, major]) => (
              <tr key={id}>
                <td>{id}</td>
                <td>{ONC_EN[id] ?? label}</td>
                <td className="num">{pairs}</td>
                <td className="num">{found}</td>
                <td className="num">{major}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p>
        All 12 unrecorded pairs involve lopinavir or tipranavir. Lopinavir is registered with the FDA only as a fixed
        combination with ritonavir; searching for “lopinavir-ritonavir” adds both, and the ritonavir pairs show the interactions
        of lopinavir’s 7 missing pairs as major. All 36 pairs that remain moderate belong to classes #23 (CYP3A4 inducers –
        protease inhibitors; 25), #11 (irinotecan; 8) and #22 (ramelteon; 3). In the paper, the commercial knowledge base First
        DataBank gave these three classes 5, 6 and 5 points respectively on a 9-point importance scale, the two lowest scores it
        gave to any class on the list <Ref k={5} />. This finding shows that severity grading varies from source to source.
      </p>

      <h2>6. Brand names</h2>
      <p>
        The search box recognises brand names as well as active ingredients. When a brand name is selected, all active
        ingredients of the product are added to the list, and the product name is shown on the chips and cards.
      </p>
      <ul>
        <li>
          <strong>Türkiye:</strong> the{' '}
          <a href="https://www.titck.gov.tr/dinamikmodul/85" target="_blank" rel="noreferrer">
            list of licensed medicinal products
          </a>{' '}
          published weekly by the Turkish Medicines and Medical Devices Agency (TİTCK)
          {brands && <> (list dated {isoDate(brands.meta.sources.tr.date ?? brands.meta.sources.tr.retrieved)})</>}. Products
          whose licence is suspended can also be found, with the label “licence suspended”.
        </li>
        <li>
          <strong>USA:</strong> brand names in RxNorm, the normalised drug name dataset of the US National Library of Medicine
          (NLM), retrieved through the RxNav application programming interface <Ref k={6} />. The NLM is not responsible for
          this application and does not endorse it.
        </li>
      </ul>
      <p>
        <strong>Matching.</strong> Turkish active ingredient names in the TİTCK list are matched to DDInter records by rules:
        combinations are split into their ingredients; salt, ester and hydrate words are dropped; the Turkish spelling is reduced
        to the same phonetic key as the English name (lamotrijin ≡ lamotrigine). Only matches with an identical key are accepted.
        As a last resort for spelling errors in the list, a match is accepted for single-ingredient products if the name differs
        by at most two letters <em>and</em> the ATC code is identical. The rule is stricter for combination products: the name
        may differ by at most one letter, there must be no other candidate within two letters, and the main ATC group must be the
        same. All matches made by these two rules were reviewed one by one. Eye, nose and skin forms are linked to their own
        DDInter record where one exists. Ingredients without a DDInter counterpart are not dropped; they are listed with a
        “cannot be checked” warning.
      </p>
      {brands && (
        <dl className="facts">
          <div>
            <dt>TİTCK products</dt>
            <dd>{num(brands.meta.counts['ürün'] ?? 0)}</dd>
          </div>
          <div>
            <dt>All ingredients matched</dt>
            <dd>{num(brands.meta.counts['tamamı eşlenen'] ?? 0)}</dd>
          </div>
          <div>
            <dt>Partly matched</dt>
            <dd>{num(brands.meta.counts['kısmen eşlenen'] ?? 0)}</dd>
          </div>
          <div>
            <dt>US brand names (RxNorm)</dt>
            <dd>{num(brands.meta.counts['ABD piyasa adı'] ?? 0)}</dd>
          </div>
          <div>
            <dt>Searchable brand names</dt>
            <dd>{num(brands.brands.length)}</dd>
          </div>
        </dl>
      )}
      <p>
        Most of the products that could not be matched at all are outside the scope of DDInter, such as infusion fluids,
        electrolytes, amino acids and vaccines. If the same active ingredient is in the list through more than one product, a
        duplication warning is shown. Records between ingredients of the same product are shown under a separate heading because
        they are deliberately formulated together.
      </p>

      <h2>7. Limitations</h2>
      <ul>
        <li>
          <strong>The absence of a record does not mean that a combination is safe.</strong> The DDInter team states clearly
          that the database is incomplete and may contain errors, and that the absence of an interaction does not mean that no
          interaction exists.
        </li>
        <li>
          The database mainly contains FDA-approved active ingredients. Some drugs often used in Türkiye (e.g. metamizole,
          dexketoprofen, tenoxicam, gliclazide, etamsylate) are not in DDInter 2.0. Products containing them can be found by
          brand name, but the ingredient is marked “cannot be checked” and its interactions are not shown.
        </li>
        <li>
          Marked differences in accuracy and comprehensiveness have been reported between interaction checking programs{' '}
          <Ref k={7} />; rather than relying on a single database, results should be weighed together with product labels and
          clinical pharmacology sources.
        </li>
        <li>Dose, route, duration, renal/hepatic function and pharmacogenetics are not taken into account.</li>
      </ul>

      <h2>References</h2>
      <ReferenceList />

      <h2>Licence and disclaimer</h2>
      <p>
        The interaction data belong to DDInter and are provided under the{' '}
        <a href={m.source.licenseUrl} target="_blank" rel="noreferrer">
          Creative Commons Attribution-NonCommercial-ShareAlike 4.0
        </a>{' '}
        licence; the derived data file in this application is subject to the same licence and may not be used commercially. The
        application code is MIT licensed. Interaction Atlas is for education and information; it does not replace a clinical
        decision support system, licensed product information, or the judgement of a physician or pharmacist. It is not
        affiliated with DDInter or the FDA.
      </p>
    </article>
  );
}
