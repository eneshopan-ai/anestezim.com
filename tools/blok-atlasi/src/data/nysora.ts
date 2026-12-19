import type { RegionId } from './types';

/*
 * NYSORA kataloğu
 * ---------------
 * Uygulamanın ana içeriği NYSORA'nın kendi sayfalarıdır. Burada yalnızca
 * Türkçe başlık, arama anahtar kelimeleri ve nysora.com bağlantıları tutulur;
 * NYSORA metni kopyalanmaz, sayfalar NYSORA'nın sunucusundan açılır.
 *
 * Her bağlantı 26.10.2026'da arama dizininde nysora.com sayfası olarak
 * görülerek doğrulanmıştır. Yeni bağlantı eklerken de yalnızca var olduğu
 * görülen NYSORA adreslerini kullanın.
 */

export type LinkKind = 'teknik' | 'landmark' | 'video' | 'ipucu' | 'guncel' | 'konu';

export interface NysoraLink {
  title: string;
  url: string;
  kind: LinkKind;
}

export interface NysoraBlock {
  id: string;
  region: RegionId;
  /** Türkçe gösterim adı. */
  name: string;
  /** NYSORA'daki İngilizce adı. */
  nameEn: string;
  aka: string[];
  /** İlk bağlantı bloğun ana NYSORA sayfasıdır. */
  links: NysoraLink[];
}

export const kindLabel: Record<LinkKind, string> = {
  teknik: 'Ultrason tekniği',
  landmark: 'Landmark / sinir stimülasyonu',
  video: 'Video',
  ipucu: 'İpuçları',
  guncel: 'Güncel çalışma',
  konu: 'Konu sayfası',
};

/** NYSORA'nın bölge düzeyindeki dizin sayfaları. */
export const regionIndex: Record<RegionId, NysoraLink[]> = {
  'bas-boyun': [
    { title: 'Head and Neck Blocks', url: 'https://nysora.com/regional-anesthesia/techniques/head-and-neck-blocks/', kind: 'konu' },
  ],
  'ust-ekstremite': [
    { title: 'Ultrasound-Guided Upper Extremity Blocks', url: 'https://nysora.com/pain-management/ultrasound-guided-upper-extremity-blocks/', kind: 'konu' },
    { title: 'Cutaneous blocks of the upper extremity', url: 'https://www.nysora.com/techniques/upper-extremity/distal-nerves/', kind: 'konu' },
  ],
  'alt-ekstremite': [
    { title: 'Lower Extremity Blocks', url: 'https://www.nysora.com/techniques/lower-extremity/', kind: 'konu' },
    { title: 'Ultrasound-Guided Nerve Blocks of the Lower Limb', url: 'https://nysora.com/pain-management/ultrasound-guided-nerve-blocks-of-the-lower-limb/', kind: 'konu' },
  ],
  'toraks-karin': [
    { title: 'Thoracic and Abdominal Wall Blocks', url: 'https://www.nysora.com/techniques/truncal-and-cutaneous-blocks/', kind: 'konu' },
  ],
};

export const catalog: NysoraBlock[] = [
  /* ---------------- Baş & Boyun ---------------- */
  {
    id: 'yuzeyel-servikal-pleksus',
    region: 'bas-boyun',
    name: 'Servikal pleksus bloğu',
    nameEn: 'Ultrasound-Guided Cervical Plexus Block',
    aka: ['yüzeyel servikal', 'cervical plexus', 'karotis endarterektomi', 'SCPB'],
    links: [
      { title: 'Ultrasound-Guided Cervical Plexus Block', url: 'https://www.nysora.com/techniques/head-and-neck-blocks/cervical/ultrasound-guided-cervical-plexus-block/', kind: 'teknik' },
      { title: 'Cervical Plexus Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/techniques/head-and-neck-blocks/cervical/cervical-plexus-block/', kind: 'landmark' },
      { title: 'Understanding the cervical plexus: anatomy, blocks, and clinical relevance', url: 'https://nysora.com/education-news/tips-for-a-cervical-plexus-block-2/', kind: 'ipucu' },
      { title: 'Superficial cervical plexus blocks for post-craniotomy pain', url: 'https://nysora.com/education-news/ultrasound-guided-superficial-cervical-plexus-blocks-for-post-craniotomy-pain/', kind: 'guncel' },
    ],
  },
  {
    id: 'buyuk-oksipital',
    region: 'bas-boyun',
    name: 'Büyük oksipital sinir bloğu',
    nameEn: 'Ultrasound-Guided Greater Occipital Nerve Block',
    aka: ['GON', 'greater occipital', 'oksipital nevralji', 'migren', 'baş ağrısı'],
    links: [
      { title: 'Ultrasound-Guided Greater Occipital Nerve Block', url: 'https://nysora.com/pain-management/ultrasound-guided-greater-occipital-nerve-block/', kind: 'teknik' },
    ],
  },
  {
    id: 'yuz-bloklari',
    region: 'bas-boyun',
    name: 'Yüz sinir blokları',
    nameEn: 'Nerve Blocks of the Face',
    aka: ['trigeminal', 'supraorbital', 'infraorbital', 'mental', 'maksiller', 'mandibuler'],
    links: [
      { title: 'Nerve Blocks of the Face', url: 'https://www.nysora.com/techniques/head-and-neck-blocks/nerve-blocks-face/', kind: 'teknik' },
      { title: 'Oral and Maxillofacial Surgery', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/head-and-neck/maxillofacial/', kind: 'konu' },
    ],
  },
  {
    id: 'oftalmik',
    region: 'bas-boyun',
    name: 'Oftalmik bloklar',
    nameEn: 'Ophthalmic Blocks',
    aka: ['göz', 'retrobulber', 'peribulber', 'subtenon', 'ophthalmic'],
    links: [
      { title: 'Ophthalmic blocks', url: 'https://www.nysora.com/techniques/head-and-neck-blocks/ophthalmic-head-and-neck-blocks/', kind: 'teknik' },
    ],
  },
  {
    id: 'havayolu',
    region: 'bas-boyun',
    name: 'Uyanık entübasyon için havayolu blokları',
    nameEn: 'Regional and Topical Anesthesia for Awake Endotracheal Intubation',
    aka: ['süperior laringeal', 'glossofaringeal', 'transtrakeal', 'awake intubation', 'havayolu'],
    links: [
      { title: 'Regional and Topical Anesthesia for Awake Endotracheal Intubation', url: 'https://www.nysora.com/techniques/head-and-neck-blocks/airway/regional-topical-anesthesia-awake-endotracheal-intubation/', kind: 'teknik' },
    ],
  },
  {
    id: 'servikal-sempatik',
    region: 'bas-boyun',
    name: 'Servikal sempatik (stellat ganglion) bloğu',
    nameEn: 'Ultrasound-Guided Cervical Sympathetic Block',
    aka: ['stellat', 'stellate ganglion', 'KBAS', 'CRPS', 'sempatik'],
    links: [
      { title: 'Ultrasound-Guided Cervical Sympathetic Block', url: 'https://nysora.com/pain-management/ultrasound-guided-cervical-sympathetic-block/', kind: 'teknik' },
      { title: 'Case study: Upper limb complex regional pain syndrome (CRPS)', url: 'https://nysora.com/education-news/case-study-upper-limb-complex-regional-pain-syndrome-crps/', kind: 'guncel' },
    ],
  },

  /* ---------------- Üst Ekstremite ---------------- */
  {
    id: 'interskalen',
    region: 'ust-ekstremite',
    name: 'İnterskalen brakiyal pleksus bloğu',
    nameEn: 'Ultrasound-Guided Interscalene Brachial Plexus Block',
    aka: ['ISB', 'interscalene', 'omuz', 'C5 C6 C7', 'frenik'],
    links: [
      { title: 'Ultrasound-Guided Interscalene Brachial Plexus Block', url: 'https://www.nysora.com/techniques/upper-extremity/intescalene/ultrasound-guided-interscalene-brachial-plexus-block/', kind: 'teknik' },
      { title: 'Interscalene Brachial Plexus Block — 3D Anatomy Video', url: 'https://www.nysora.com/topics/educational-tools/videos/nterscalene-brachial-plexus-block-3d-anatomy-video/', kind: 'video' },
      { title: 'Interscalene Brachial Plexus Block — Landmarks and Nerve Stimulator Technique', url: 'https://nysora.com/regional-anesthesia/techniques/upper-extremity/intescalene/interscalene-brachial-plexus-block/', kind: 'landmark' },
    ],
  },
  {
    id: 'supraklavikular',
    region: 'ust-ekstremite',
    name: 'Supraklaviküler brakiyal pleksus bloğu',
    nameEn: 'Ultrasound-Guided Supraclavicular Brachial Plexus Block',
    aka: ['SCB', 'supraclavicular', 'kol', 'dirsek', 'önkol', 'el'],
    links: [
      { title: 'Ultrasound-Guided Supraclavicular Brachial Plexus Block', url: 'https://nysora.com/regional-anesthesia/topics/regional-anesthesia-for-specific-surgical-procedures/upper-extremity-regional-anesthesia-for-specific-surgical-procedures/anesthesia-and-analgesia-for-elbow-and-forearm-procedures/ultrasound-guided-supraclavicular-brachial-plexus-block/', kind: 'teknik' },
      { title: 'Tips for a Supraclavicular Brachial Plexus Block', url: 'https://nysora.com/education-news/tips-for-a-supraclavicular-brachial-plexus-block/', kind: 'ipucu' },
      { title: 'Supraclavicular Brachial Plexus Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/techniques/upper-extremity/supraclavicular-brachial-plexus-block/', kind: 'landmark' },
    ],
  },
  {
    id: 'infraklavikular',
    region: 'ust-ekstremite',
    name: 'İnfraklaviküler brakiyal pleksus bloğu',
    nameEn: 'Ultrasound-Guided Infraclavicular Brachial Plexus Block',
    aka: ['ICB', 'infraclavicular', 'kord', 'kateter'],
    links: [
      { title: 'Ultrasound-Guided Infraclavicular Brachial Plexus Block', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/upper-extremity-regional-anesthesia-for-specific-surgical-procedures/ultrasound-guided-infraclavicular-brachial-plexus-block/', kind: 'teknik' },
      { title: 'The Best Way to Learn or Teach: Infraclavicular Block', url: 'https://nysora.com/general/the-best-way-to-learn-or-teach-infraclavicular-block/', kind: 'ipucu' },
      { title: 'Infraclavicular Brachial Plexus Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/techniques/upper-extremity/infraclavicular-brachial-plexus-block-2/', kind: 'landmark' },
    ],
  },
  {
    id: 'aksiller',
    region: 'ust-ekstremite',
    name: 'Aksiller brakiyal pleksus bloğu',
    nameEn: 'Ultrasound-Guided Axillary Brachial Plexus Block',
    aka: ['AXB', 'axillary', 'median', 'ulnar', 'radial', 'muskulokutan', 'el cerrahisi'],
    links: [
      { title: 'Ultrasound-Guided Axillary Brachial Plexus Block', url: 'https://www.nysora.com/techniques/upper-extremity/axillary/ultrasound-guided-axillary-brachial-plexus-block/', kind: 'teknik' },
      { title: 'Axillary brachial plexus block vs. other regional anesthesia techniques', url: 'https://nysora.com/education-news/tips-for-an-axillary-brachial-plexus-block-2/', kind: 'guncel' },
      { title: 'Axillary Brachial Plexus Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/techniques/upper-extremity/axillary/axillary-brachial-plexus-block/', kind: 'landmark' },
    ],
  },
  {
    id: 'supraskapular',
    region: 'ust-ekstremite',
    name: 'Supraskapular sinir bloğu',
    nameEn: 'Suprascapular Nerve Block',
    aka: ['SSN', 'suprascapular', 'omuz', 'donuk omuz', 'frenik koruyucu'],
    links: [
      { title: 'Ultrasound Pain Block Tip of the Week: Suprascapular Nerve Block', url: 'https://nysora.com/education-news/ultrasound-pain-block-tip-of-the-week-suprascapular-nerve-block/', kind: 'ipucu' },
      { title: 'Ultrasound-Guided Peripheral Nerve Block in Chronic Pain Management', url: 'https://nysora.com/pain-management/ultrasound-guided-peripheral-nerve-block-in-chronic-pain-management/', kind: 'konu' },
    ],
  },
  {
    id: 'dirsek',
    region: 'ust-ekstremite',
    name: 'Dirsek düzeyinde bloklar',
    nameEn: 'Ultrasound-Guided Blocks at the Elbow',
    aka: ['radial', 'median', 'ulnar', 'elbow', 'kurtarma bloğu'],
    links: [
      { title: 'Ultrasound-Guided Blocks at the Elbow', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/upper-extremity-regional-anesthesia-for-specific-surgical-procedures/anesthesia-and-analgesia-for-hand-procedures/ultrasound-guided-blocks-elbow/', kind: 'teknik' },
      { title: 'Blocks at the elbow', url: 'https://nysora.com/regional-anesthesia/techniques/upper-extremity/elbow/', kind: 'landmark' },
    ],
  },
  {
    id: 'el-bilegi',
    region: 'ust-ekstremite',
    name: 'El bileği bloğu',
    nameEn: 'Ultrasound-Guided Wrist Block',
    aka: ['wrist', 'median', 'ulnar', 'radial', 'el', 'parmak', 'karpal tünel'],
    links: [
      { title: 'Ultrasound-Guided Wrist Block', url: 'https://www.nysora.com/techniques/upper-extremity/wrist/ultrasound-guided-wrist-block/', kind: 'teknik' },
      { title: 'Wrist Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/techniques/upper-extremity/wrist/wrist-block/', kind: 'landmark' },
      { title: 'Case study: Carpal Tunnel Release', url: 'https://nysora.com/education-news/case-study-carpal-tunnel-release/', kind: 'guncel' },
    ],
  },
  {
    id: 'kutanoz-ust',
    region: 'ust-ekstremite',
    name: 'Üst ekstremite kutanöz blokları',
    nameEn: 'Cutaneous Blocks for the Upper Extremity',
    aka: ['MAC', 'LAC', 'antebrakiyal kutanöz', 'interkostobrakiyal', 'AV fistül'],
    links: [
      { title: 'Cutaneous Blocks for the Upper Extremity', url: 'https://www.nysora.com/techniques/upper-extremity/distal-nerves/cutaneous-blocks-upper-extremity/', kind: 'landmark' },
    ],
  },

  /* ---------------- Alt Ekstremite ---------------- */
  {
    id: 'femoral',
    region: 'alt-ekstremite',
    name: 'Femoral sinir bloğu',
    nameEn: 'Ultrasound-Guided Femoral Nerve Block',
    aka: ['FNB', 'femoral', 'kalça kırığı', 'diz', 'femur'],
    links: [
      { title: 'Ultrasound-Guided Femoral Nerve Block', url: 'https://nysora.com/regional-anesthesia/techniques/lower-extremity/ultrasound-guided-femoral-nerve-block/', kind: 'teknik' },
      { title: 'Ultrasound-Guided Femoral Nerve Block — Video', url: 'https://www.nysora.com/techniques/lower-extremity/ultrasound-guided-femoral-nerve-block-video/', kind: 'video' },
      { title: 'Tips for a Femoral Nerve Block', url: 'https://nysora.com/education-news/tips-for-a-femoral-nerve-block-2/', kind: 'ipucu' },
      { title: 'Femoral Nerve Block — Landmarks and Nerve Stimulator Technique', url: 'https://nysora.com/regional-anesthesia/techniques/lower-extremity/femoral/femoral-nerve-block/', kind: 'landmark' },
    ],
  },
  {
    id: 'fasya-iliaka',
    region: 'alt-ekstremite',
    name: 'Fasya iliaka bloğu',
    nameEn: 'Ultrasound-Guided Fascia Iliaca Block',
    aka: ['FICB', 'SIFI', 'suprainguinal', 'kalça kırığı', 'kalça artroplastisi'],
    links: [
      { title: 'Ultrasound-Guided Fascia Iliaca Block', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/ultrasound-guided-fascia-iliaca-block/', kind: 'teknik' },
      { title: 'Suprainguinal fascia iliaca block for postoperative pain relief in hip surgery', url: 'https://nysora.com/education-news/effectiveness-of-an-ultrasound-guided-suprainguinal-fascia-iliaca-block/', kind: 'guncel' },
    ],
  },
  {
    id: 'peng',
    region: 'alt-ekstremite',
    name: 'PENG bloğu',
    nameEn: 'Pericapsular Nerve Group (PENG) Block',
    aka: ['PENG', 'pericapsular', 'perikapsüler', 'kalça kırığı', 'kalça kapsülü'],
    links: [
      { title: 'New Insights into PENG Block: 3D CT Scan Study on Injectate Spread', url: 'https://nysora.com/education-news/new-insights-into-peng-block/', kind: 'guncel' },
      { title: 'New anatomical study challenges the traditional mechanism of the PENG block', url: 'https://nysora.com/education-news/new-anatomical-study-challenges-the-traditional-mechanism-of-the-peng-block/', kind: 'guncel' },
      { title: 'PENG block or SIFICB? RCT compares dynamic pain relief in hip fracture patients', url: 'https://nysora.com/education-news/peng-block-or-sificb-rct-compares-dynamic-pain-relief-in-hip-fracture-patients/', kind: 'guncel' },
    ],
  },
  {
    id: 'lfkn',
    region: 'alt-ekstremite',
    name: 'Lateral femoral kutanöz sinir bloğu',
    nameEn: 'Ultrasound-Guided Lateral Femoral Cutaneous Nerve Block',
    aka: ['LFCN', 'LFKS', 'meraljia parestetika', 'kalça', 'uyluk lateral'],
    links: [
      { title: 'Ultrasound-Guided Lateral Femoral Cutaneous Nerve Block', url: 'https://nysora.com/regional-anesthesia/topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/anesthesia-and-analgesia-for-hip-procedures/ultrasound-guided-lateral-femoral-cutaneous-nerve-block/', kind: 'teknik' },
      { title: 'Tips for a Lateral Femoral Cutaneous Nerve Block', url: 'https://nysora.com/education-news/tips-for-a-lateral-femoral-cutaneous-nerve-block-2/', kind: 'ipucu' },
    ],
  },
  {
    id: 'obturator',
    region: 'alt-ekstremite',
    name: 'Obturator sinir bloğu',
    nameEn: 'Ultrasound-Guided Obturator Nerve Block',
    aka: ['obturator', 'adduktör spazmı', 'TUR-M', 'mesane'],
    links: [
      { title: 'Ultrasound-Guided Obturator Nerve Block', url: 'https://www.nysora.com/techniques/lower-extremity/obturator/ultrasound-guided-obturator-nerve-block/', kind: 'teknik' },
      { title: 'Obturator nerve block', url: 'https://www.nysora.com/techniques/lower-extremity/obturator/', kind: 'konu' },
    ],
  },
  {
    id: 'lumbal-pleksus',
    region: 'alt-ekstremite',
    name: 'Lumbal pleksus bloğu',
    nameEn: 'Ultrasound-Guided Lumbar Plexus Block',
    aka: ['psoas kompartman', 'LPB', 'lumbar plexus', 'kalça'],
    links: [
      { title: 'Sonography of the Lumbar Paravertebral Space and the Ultrasound-Guided Lumbar Plexus Block', url: 'https://www.nysora.com/techniques/lower-extremity/sonography-of-the-lumbar-paravertebral-space-and-considerations-for-the-ultrasound-guided-lumbar-plexus-block/', kind: 'teknik' },
      { title: 'Lumbar Plexus Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/lumbar-plexus-block/', kind: 'landmark' },
    ],
  },
  {
    id: 'adduktor-kanal',
    region: 'alt-ekstremite',
    name: 'Adduktor kanal (safen) bloğu',
    nameEn: 'Ultrasound-Guided Saphenous (Adductor Canal) Nerve Block',
    aka: ['ACB', 'adductor canal', 'safen', 'saphenous', 'diz artroplastisi'],
    links: [
      { title: 'Ultrasound-Guided Saphenous (Adductor Canal) Nerve Block', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/foot-and-anckle/ultrasound-guided-saphenous-subsartorius-adductor-canal-nerve-block/', kind: 'teknik' },
      { title: 'Knee Surgery — Regional Anesthesia', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/anesthesia-and-analgesia-for-knee-procedures/', kind: 'konu' },
    ],
  },
  {
    id: 'ipack',
    region: 'alt-ekstremite',
    name: 'iPACK bloğu',
    nameEn: 'IPACK Block',
    aka: ['iPACK', 'popliteal arter kapsül', 'diz arkası', 'diz artroplastisi'],
    links: [
      { title: 'The iPACK block in postoperative pain management for ACL Reconstruction', url: 'https://nysora.com/education-news/tips-for-the-ipack-block/', kind: 'ipucu' },
      { title: 'New Addition: IPACK Block', url: 'https://nysora.com/updates/new-addition-ipack-block/', kind: 'guncel' },
      { title: 'Anesthesia and pain control for total knee arthroplasty', url: 'https://nysora.com/education-news/anesthesia-and-pain-control-for-total-knee-arthroplasty/', kind: 'konu' },
    ],
  },
  {
    id: 'genikuler',
    region: 'alt-ekstremite',
    name: 'Genikuler sinir blokları',
    nameEn: 'Genicular Nerve Blocks',
    aka: ['genicular', 'diz', 'diz artroplastisi', 'kronik diz ağrısı'],
    links: [
      { title: 'Genicular Nerve Blocks', url: 'https://www.nysora.com/techniques/lower-extremity/nysora-com-genicular-nerve-blocks/', kind: 'teknik' },
      { title: 'Best Nerve Block for Total Knee Replacement Pain: Crash Course with Dr. Hadzic', url: 'https://www.nysora.com/techniques/crash-course-with-dr-hadzic-best-nerve-block-for-total-knee-replacement-pain/', kind: 'video' },
    ],
  },
  {
    id: 'siyatik',
    region: 'alt-ekstremite',
    name: 'Siyatik sinir bloğu (proksimal)',
    nameEn: 'Ultrasound-Guided Sciatic Nerve Block',
    aka: ['sciatic', 'subgluteal', 'transgluteal', 'anterior yaklaşım'],
    links: [
      { title: 'Ultrasound-Guided Sciatic Nerve Block', url: 'https://www.nysora.com/techniques/lower-extremity/ultrasound-guided-sciatic-nerve-block-2/', kind: 'teknik' },
      { title: 'Tips for a Proximal Sciatic Nerve Block: Subgluteal Approach', url: 'https://www.nysora.com/sciatic-nerve-block-anterior-transgluteal-subgluteal-approach', kind: 'ipucu' },
      { title: 'Sciatic Nerve Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/techniques/lower-extremity/sciatic-nerve-block/', kind: 'landmark' },
    ],
  },
  {
    id: 'popliteal-siyatik',
    region: 'alt-ekstremite',
    name: 'Popliteal siyatik sinir bloğu',
    nameEn: 'Ultrasound-Guided Popliteal Sciatic Block',
    aka: ['popliteal', 'tibial', 'peroneal', 'ayak bileği', 'aşil'],
    links: [
      { title: 'Ultrasound-Guided Popliteal Sciatic Nerve Block', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/lower-extremity-regional-anesthesia-for-specific-surgical-procedures/foot-and-anckle/ultrasound-guided-popliteal-sciatic-block/', kind: 'teknik' },
      { title: 'Popliteal Sciatic Nerve Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/techniques/lower-extremity/block-sciatic-nerve-popliteal-fossa/', kind: 'landmark' },
      { title: 'Single popliteal sciatic nerve block for calcaneal fractures', url: 'https://nysora.com/education-news/tips-for-the-popliteal-sciatic-nerve-block-3/', kind: 'guncel' },
    ],
  },
  {
    id: 'ayak-bilegi',
    region: 'alt-ekstremite',
    name: 'Ayak bileği bloğu',
    nameEn: 'Ultrasound-Guided Ankle Block',
    aka: ['ankle', 'tibial', 'derin peroneal', 'yüzeyel peroneal', 'sural', 'safen', 'ayak'],
    links: [
      { title: 'Ultrasound-Guided Ankle Block', url: 'https://nysora.com/regional-anesthesia/techniques/ultrasound-guided-ankle-block/', kind: 'teknik' },
      { title: 'Ultrasound-Guided Ankle Block: NYSORA Web App', url: 'https://nysora.com/education-news/the-ankle-block-nysora-web-app/', kind: 'ipucu' },
      { title: 'Ankle Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/techniques/ankle-block/', kind: 'landmark' },
    ],
  },
  {
    id: 'kutanoz-alt',
    region: 'alt-ekstremite',
    name: 'Alt ekstremite kutanöz blokları',
    nameEn: 'Cutaneous Nerve Blocks of the Lower Extremity',
    aka: ['safen', 'sural', 'yüzeyel peroneal', 'cutaneous'],
    links: [
      { title: 'Cutaneous Nerve Blocks of the Lower Extremity', url: 'https://www.nysora.com/techniques/lower-extremity/saphenous/cutaneous-nerve-blocks-lower-extremity/', kind: 'teknik' },
    ],
  },

  /* ---------------- Toraks & Karın Duvarı ---------------- */
  {
    id: 'esp',
    region: 'toraks-karin',
    name: 'Erektör spina plan (ESP) bloğu',
    nameEn: 'Erector Spinae Plane Block',
    aka: ['ESP', 'erector spinae', 'paraspinal', 'kosta kırığı', 'omurga cerrahisi'],
    links: [
      { title: 'Erector Spinae Plane Block', url: 'https://nysora.com/erector-spinae-plane-block/', kind: 'teknik' },
      { title: 'Continuous ESP block or thoracic epidural analgesia in VATS', url: 'https://nysora.com/education-news/continuous-erector-spinae-plane-block-or-thoracic-epidural-analgesia-in-vats/', kind: 'guncel' },
      { title: 'ESP block reduces postoperative nausea and pain in lumbar disc surgery', url: 'https://www.nysora.com/education-news/erector-spinae-plane-block-reduces-postoperative-nausea-and-pain-in-lumbar-disc-surgery-patients/', kind: 'guncel' },
      { title: 'Fascial plane blocks for rib fractures', url: 'https://nysora.com/education-news/fascial-plane-blocks-for-rib-fractures-a-new-era-in-trauma-analgesia/', kind: 'guncel' },
    ],
  },
  {
    id: 'paravertebral',
    region: 'toraks-karin',
    name: 'Torakal paravertebral blok',
    nameEn: 'Ultrasound-Guided Thoracic Paravertebral Block',
    aka: ['TPVB', 'paravertebral', 'torakotomi', 'meme cerrahisi'],
    links: [
      { title: 'Ultrasound-Guided Thoracic Paravertebral Block', url: 'https://nysora.com/pain-management/ultrasound-guided-thoracic-paravertebral-block/', kind: 'teknik' },
      { title: 'Tips for the Thoracic Paravertebral Block (Transverse Scan)', url: 'https://nysora.com/education-news/tips-for-the-thoracic-paravertebral-block-transverse-scan/', kind: 'ipucu' },
      { title: 'Thoracic and Lumbar Paravertebral Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/techniques/neuraxial-and-perineuraxial-techniques/thoracic-lumbar-paravertebral-block/', kind: 'landmark' },
    ],
  },
  {
    id: 'pecs',
    region: 'toraks-karin',
    name: 'Pektoral bloklar (PECS I / II)',
    nameEn: 'Pectoralis Plane Blocks',
    aka: ['PECS', 'PEC I', 'PEC II', 'interpektoral', 'pektoserratus', 'meme cerrahisi'],
    links: [
      { title: 'Pectoralis and Serratus Plane Blocks', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/thorax/pectoralis-serratus-plane-blocks/', kind: 'teknik' },
      { title: 'PEC I versus PEC II block?', url: 'https://nysora.com/education-news/pec-i-versus-pec-ii-block/', kind: 'ipucu' },
      { title: 'Tips for a PEC II Block', url: 'https://nysora.com/education-news/tips-for-a-pec-ii-block/', kind: 'ipucu' },
    ],
  },
  {
    id: 'serratus-anterior',
    region: 'toraks-karin',
    name: 'Serratus anterior plan bloğu',
    nameEn: 'Serratus Anterior Plane Block',
    aka: ['SAPB', 'serratus', 'VATS', 'kosta kırığı'],
    links: [
      { title: 'Pectoralis and Serratus Plane Blocks', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/thorax/pectoralis-serratus-plane-blocks/', kind: 'teknik' },
      { title: 'Serratus anterior plane block for pain management in thoracic surgery', url: 'https://nysora.com/education-news/serratus-anterior-plane-block-for-pain-management-in-thoracic-surgery/', kind: 'guncel' },
    ],
  },
  {
    id: 'interkostal',
    region: 'toraks-karin',
    name: 'İnterkostal sinir bloğu',
    nameEn: 'Intercostal Nerve Block',
    aka: ['intercostal', 'kosta kırığı', 'postherpetik nevralji'],
    links: [
      { title: 'Ultrasound Pain Block Tip of the Week: Intercostal Nerve Block', url: 'https://nysora.com/education-news/ultrasound-pain-block-tip-of-the-week-intercostal-nerve-block-2/', kind: 'ipucu' },
      { title: 'Intercostal Nerve Block — Landmarks and Nerve Stimulator Technique', url: 'https://www.nysora.com/topics/regional-anesthesia-for-specific-surgical-procedures/thorax/intercostal-nerve-block/', kind: 'landmark' },
      { title: 'Case study: Ultrasound-guided intercostal nerve block for post-herpetic neuralgia', url: 'https://www.nysora.com/case-study-ultrasound-guided-intercostal-nerve-block-for-post-herpetic-neuralgia/', kind: 'guncel' },
    ],
  },
  {
    id: 'parasternal',
    region: 'toraks-karin',
    name: 'Parasternal bloklar',
    nameEn: 'Parasternal Intercostal Plane Blocks',
    aka: ['parasternal', 'SPIP', 'sternotomi', 'kalp cerrahisi'],
    links: [
      { title: 'Better together: Parasternal and rectus sheath blocks improve post-sternotomy pain and breathing', url: 'https://nysora.com/education-news/better-together-parasternal-and-rectus-sheath-blocks-improve-post-sternotomy-pain-and-breathing/', kind: 'guncel' },
    ],
  },
  {
    id: 'tap',
    region: 'toraks-karin',
    name: 'Transversus abdominis plan (TAP) bloğu',
    nameEn: 'Ultrasound-Guided Transversus Abdominis Plane (TAP) Block',
    aka: ['TAP', 'karın duvarı', 'sezaryen', 'subkostal'],
    links: [
      { title: 'Ultrasound-Guided Transversus Abdominis Plane (TAP) Block', url: 'https://nysora.com/pain-management/ultrasound-guided-transversus-abdominis-plane-tap-block/', kind: 'teknik' },
      { title: 'Ultrasound-Guided TAP and Quadratus Lumborum Blocks', url: 'https://www.nysora.com/topics/abdomen/ultrasound-guided-transversus-abdominis-plane-quadratus-lumborum-blocks/', kind: 'teknik' },
      { title: 'Evaluating TAP blocks for minimally invasive colon surgery', url: 'https://nysora.com/education-news/evaluating-tap-blocks-for-minimally-invasive-colon-surgery-superiority-and-non-inferiority-insights/', kind: 'guncel' },
    ],
  },
  {
    id: 'quadratus-lumborum',
    region: 'toraks-karin',
    name: 'Kuadratus lumborum (QL) blokları',
    nameEn: 'Quadratus Lumborum Blocks',
    aka: ['QL', 'QLB', 'transmüsküler', 'shamrock', 'nefrektomi'],
    links: [
      { title: 'Ultrasound-Guided TAP and Quadratus Lumborum Blocks', url: 'https://www.nysora.com/topics/abdomen/ultrasound-guided-transversus-abdominis-plane-quadratus-lumborum-blocks/', kind: 'teknik' },
      { title: 'Comparing PENG and lateral QL blocks in total hip arthroplasty', url: 'https://nysora.com/education-news/comparing-pericapsular-nerve-group-and-lateral-quadratus-lumborum-blocks-for-opioid-reduction-and-pain-management-in-total-hip-arthroplasty/', kind: 'guncel' },
    ],
  },
  {
    id: 'rektus-kilif',
    region: 'toraks-karin',
    name: 'Rektus kılıf bloğu',
    nameEn: 'Rectus Sheath Block',
    aka: ['RSB', 'rectus sheath', 'umbilikal herni', 'orta hat'],
    links: [
      { title: 'Rectus Sheath Block in 4 Steps', url: 'https://nysora.com/general/rectus-sheath-block-in-4-steps/', kind: 'teknik' },
      { title: 'New addition: Rectus sheath block!', url: 'https://nysora.com/updates/new-addition-rectus-sheath-block/', kind: 'guncel' },
    ],
  },
  {
    id: 'ilioinguinal',
    region: 'toraks-karin',
    name: 'İlioinguinal / iliohipogastrik sinir bloğu',
    nameEn: 'Iliohypogastric and Ilioinguinal Nerve Block',
    aka: ['ilioinguinal', 'iliohypogastric', 'inguinal herni', 'kasık'],
    links: [
      { title: 'Truncal and Cutaneous Nerve Blocks', url: 'https://www.nysora.com/techniques/truncal-and-cutaneous-blocks/truncal-and-cutaneous-blocks/', kind: 'teknik' },
      { title: 'Ultrasound-Guided Blocks for Pelvic Pain', url: 'https://nysora.com/pain-management/ultrasound-guided-blocks-for-pelvic-pain/', kind: 'konu' },
    ],
  },
];

export const catalogById: Record<string, NysoraBlock> = Object.fromEntries(catalog.map((b) => [b.id, b]));

export function catalogInRegion(region: RegionId): NysoraBlock[] {
  return catalog.filter((b) => b.region === region);
}

/** WordPress'in yayıncı tarafından sağlanan gömme (oEmbed) kartı adresi. */
export function embedUrl(url: string): string {
  return url.replace(/\/?$/, '/') + 'embed/';
}
