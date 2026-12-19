// Şiddet ve mekanizma sınıfları.
// Tanımlar DDInter 2.0 "Explanation" sayfasındaki ölçütlerin Türkçe çevirisidir
// (DDInter, DRUGDEX ve benzeri kaynakların önerdiği kategorileri kullanır).
// İngilizce özgün metinler Kaynaklar sayfasında verilir.

import type { Level, Mechanism } from './data';

export interface LevelInfo {
  level: Level;
  key: 'major' | 'moderate' | 'minor' | 'unknown';
  label: string;
  short: string;
  definition: string;
  original: string;
}

export const LEVELS: Record<Level, LevelInfo> = {
  3: {
    level: 3,
    key: 'major',
    label: 'Majör',
    short: 'Majör',
    definition:
      'Etkileşim yaşamı tehdit edebilir ve/veya ciddi advers etkileri en aza indirmek ya da önlemek için tıbbi tedavi veya müdahale gerektirir.',
    original:
      'The interactions are life-threatening and/or require medical treatment or intervention to minimize or prevent severe adverse effects.',
  },
  2: {
    level: 2,
    key: 'moderate',
    label: 'Orta',
    short: 'Orta',
    definition: 'Etkileşim hastanın hastalığında alevlenmeye ve/veya tedavide değişikliğe yol açabilir.',
    original: 'The interactions may result in exacerbation of the disease of the patient and/or change in therapy.',
  },
  1: {
    level: 1,
    key: 'minor',
    label: 'Minör',
    short: 'Minör',
    definition:
      'Etkileşimin klinik etkileri sınırlıdır. Advers etkilerin sıklığında veya şiddetinde artış görülebilir; ancak genellikle tedavide değişiklik gerektirmez.',
    original:
      'The interactions would limit the clinical effects. The manifestations may include an increase in frequency or severity of adverse effects, but usually they do not require changes in therapy.',
  },
  0: {
    level: 0,
    key: 'unknown',
    label: 'Sınıflandırılmamış',
    short: 'Sınıfsız',
    definition:
      'Kayıt, mekanizma açıklaması içermeyen veri madenciliği çalışmasından (Tatonetti ve ark., Sci Transl Med 2012) alınmıştır; bu nedenle şiddeti sınıflandırılmamıştır.',
    original:
      'The DDIs collected from the article published in Sci Transl Med were lack of mechanism descriptions, and thus the severity classifications of these DDIs were annotated with ‘Unknown’.',
  },
};

export const LEVEL_ORDER: Level[] = [3, 2, 1, 0];

export interface MechInfo {
  label: string;
  definition: string;
}

export const MECH: Record<Mechanism, MechInfo> = {
  absorption: {
    label: 'Emilim',
    definition:
      'Kalsiyum, demir gibi katyonlarla şelasyon, mide pH’ına bağımlı çözünürlük ya da bağırsak epitelindeki P-glikoprotein akış pompasının inhibisyonu/indüksiyonu yoluyla emilimin değişmesi.',
  },
  distribution: {
    label: 'Dağılım',
    definition:
      'Plazma proteinlerine bağlanma bölgeleri için yarışma, serbest ilaç fraksiyonunun değişmesi ya da doku ve organlara dağılımın etkilenmesi.',
  },
  metabolism: {
    label: 'Metabolizma',
    definition:
      'Çoğunlukla CYP450 izoenzimleri aracılığıyla: inhibitörler enzim etkinliğini azaltır, indükleyiciler artırır; substratın plazma düzeyi değişir.',
  },
  excretion: {
    label: 'Atılım',
    definition:
      'Renal kan akımının değişmesi, aktif tübüler sekresyonda yarışma ya da idrar pH’ının değişmesi yoluyla eliminasyonun artması veya azalması.',
  },
  synergy: {
    label: 'Sinerji',
    definition:
      'Kombinasyonun toplam etkisinin tek tek etkilerin toplamından büyük olması; tedavide yararlı olabileceği gibi toksisiteyi de artırabilir.',
  },
  antagonism: {
    label: 'Antagonizma',
    definition: 'Kombinasyonun toplam etkisinin aditif etkiden küçük olması; ilaçlardan birinin farmakolojik etkisi azalabilir.',
  },
  other: {
    label: 'Diğer',
    definition: 'Açıklaması belirli bir mekanizma kategorisine atanamayan kayıtlar.',
  },
};
