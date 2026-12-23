// Şiddet ve mekanizma sınıfları.
// Tanımlar DDInter 2.0 "Explanation" sayfasındaki ölçütlerin Türkçe çevirisidir
// (DDInter, DRUGDEX ve benzeri kaynakların önerdiği kategorileri kullanır).
// İngilizce özgün metinler Kaynaklar sayfasında verilir.

import { EN, L } from './lang';
import type { Level, Mechanism } from './data';

export interface LevelInfo {
  level: Level;
  key: 'major' | 'moderate' | 'minor' | 'unknown';
  label: string;
  short: string;
  definition: string;
  original: string;
}

const LEVELS_TR: Record<Level, LevelInfo> = {
  3: {
    level: 3,
    key: 'major',
    label: L('Majör', 'Major'),
    short: L('Majör', 'Major'),
    definition:
      'Etkileşim yaşamı tehdit edebilir ve/veya ciddi advers etkileri en aza indirmek ya da önlemek için tıbbi tedavi veya müdahale gerektirir.',
    original:
      'The interactions are life-threatening and/or require medical treatment or intervention to minimize or prevent severe adverse effects.',
  },
  2: {
    level: 2,
    key: 'moderate',
    label: L('Orta', 'Moderate'),
    short: L('Orta', 'Moderate'),
    definition: 'Etkileşim hastanın hastalığında alevlenmeye ve/veya tedavide değişikliğe yol açabilir.',
    original: 'The interactions may result in exacerbation of the disease of the patient and/or change in therapy.',
  },
  1: {
    level: 1,
    key: 'minor',
    label: L('Minör', 'Minor'),
    short: L('Minör', 'Minor'),
    definition:
      'Etkileşimin klinik etkileri sınırlıdır. Advers etkilerin sıklığında veya şiddetinde artış görülebilir; ancak genellikle tedavide değişiklik gerektirmez.',
    original:
      'The interactions would limit the clinical effects. The manifestations may include an increase in frequency or severity of adverse effects, but usually they do not require changes in therapy.',
  },
  0: {
    level: 0,
    key: 'unknown',
    label: L('Sınıflandırılmamış', 'Unclassified'),
    short: L('Sınıfsız', 'Unclass.'),
    definition:
      'Kayıt, mekanizma açıklaması içermeyen veri madenciliği çalışmasından (Tatonetti ve ark., Sci Transl Med 2012) alınmıştır; bu nedenle şiddeti sınıflandırılmamıştır.',
    original:
      'The DDIs collected from the article published in Sci Transl Med were lack of mechanism descriptions, and thus the severity classifications of these DDIs were annotated with ‘Unknown’.',
  },
};

/** İngilizce sürümde tanım, DDInter'in özgün İngilizce metnidir. */
export const LEVELS: Record<Level, LevelInfo> = EN
  ? (Object.fromEntries(Object.entries(LEVELS_TR).map(([k, v]) => [k, { ...v, definition: v.original }])) as Record<Level, LevelInfo>)
  : LEVELS_TR;

export const LEVEL_ORDER: Level[] = [3, 2, 1, 0];

export interface MechInfo {
  label: string;
  definition: string;
}

export const MECH: Record<Mechanism, MechInfo> = {
  absorption: {
    label: L('Emilim', 'Absorption'),
    definition: L(
      'Kalsiyum, demir gibi katyonlarla şelasyon, mide pH’ına bağımlı çözünürlük ya da bağırsak epitelindeki P-glikoprotein akış pompasının inhibisyonu/indüksiyonu yoluyla emilimin değişmesi.',
      'Change in absorption through chelation with cations such as calcium or iron, gastric pH-dependent solubility, or inhibition/induction of the P-glycoprotein efflux pump in the intestinal epithelium.',
    ),
  },
  distribution: {
    label: L('Dağılım', 'Distribution'),
    definition: L(
      'Plazma proteinlerine bağlanma bölgeleri için yarışma, serbest ilaç fraksiyonunun değişmesi ya da doku ve organlara dağılımın etkilenmesi.',
      'Competition for plasma protein binding sites, a change in the free drug fraction, or an effect on distribution to tissues and organs.',
    ),
  },
  metabolism: {
    label: L('Metabolizma', 'Metabolism'),
    definition: L(
      'Çoğunlukla CYP450 izoenzimleri aracılığıyla: inhibitörler enzim etkinliğini azaltır, indükleyiciler artırır; substratın plazma düzeyi değişir.',
      'Mostly through CYP450 isoenzymes: inhibitors decrease and inducers increase enzyme activity, changing the plasma level of the substrate.',
    ),
  },
  excretion: {
    label: L('Atılım', 'Excretion'),
    definition: L(
      'Renal kan akımının değişmesi, aktif tübüler sekresyonda yarışma ya da idrar pH’ının değişmesi yoluyla eliminasyonun artması veya azalması.',
      'Increased or decreased elimination through a change in renal blood flow, competition for active tubular secretion, or a change in urine pH.',
    ),
  },
  synergy: {
    label: L('Sinerji', 'Synergy'),
    definition: L(
      'Kombinasyonun toplam etkisinin tek tek etkilerin toplamından büyük olması; tedavide yararlı olabileceği gibi toksisiteyi de artırabilir.',
      'The total effect of the combination is greater than the sum of the individual effects; this may be useful in treatment but may also increase toxicity.',
    ),
  },
  antagonism: {
    label: L('Antagonizma', 'Antagonism'),
    definition: L(
      'Kombinasyonun toplam etkisinin aditif etkiden küçük olması; ilaçlardan birinin farmakolojik etkisi azalabilir.',
      'The total effect of the combination is smaller than the additive effect; the pharmacological effect of one of the drugs may be reduced.',
    ),
  },
  other: {
    label: L('Diğer', 'Other'),
    definition: L(
      'Açıklaması belirli bir mekanizma kategorisine atanamayan kayıtlar.',
      'Records whose description could not be assigned to a specific mechanism category.',
    ),
  },
};
