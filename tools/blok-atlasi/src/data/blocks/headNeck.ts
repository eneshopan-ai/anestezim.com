import type { Block } from '../types';

export const headNeckBlocks: Block[] = [
  {
    id: 'yuzeyel-servikal-pleksus',
    region: 'bas-boyun',
    name: 'Yüzeyel servikal pleksus bloğu',
    shortName: 'Yüzeyel servikal pleksus',
    nameEn: 'Superficial cervical plexus block',
    aka: ['SCPB', 'cervical plexus', 'servikal', 'karotis endarterektomi', 'büyük aurikular'],
    level: 'Temel',
    summary:
      'Servikal pleksusun C2–C4 duyusal dallarını sternokleidomastoid kasın arka kenarı orta noktasında hedefleyen; boyun yüzeyel cerrahisi ve karotis endarterektomide kullanılan düşük riskli blok.',
    quick: [
      { label: 'Endikasyon', value: 'Karotis endarterektomi, yüzeyel boyun cerrahisi', src: 'nysora' },
      { label: 'Prob', value: 'Lineer; SKM arka kenarının orta noktası üzerinde transvers', src: 'nysora' },
      { label: 'Hedef', value: 'Yüzeyel servikal pleksus çevresi / SKM\'nin derini', src: 'nysora' },
      { label: 'Hacim', value: '5–15 mL', src: 'nysora' },
      { label: 'Yaklaşım', value: 'İn-plane, lateralden mediale', src: 'hadzic2017' },
    ],
    indications: [
      'Karotis endarterektomi (tek başına ya da kombine)',
      'Yüzeyel boyun cerrahisi (lenf nodu eksizyonu, cilt lezyonları)',
      'İnterskalen blok ile birlikte klavikula cerrahisi',
    ],
    contraindications: ['Hastanın reddi, lokal enfeksiyon'],
    anatomy: [
      'Servikal pleksusun duyusal dalları — küçük oksipital (C2), büyük aurikular (C2–C3), transvers servikal (C2–C3) ve supraklaviküler sinirler (C3–C4) — SKM\'nin arka kenarının yaklaşık orta noktasından (punctum nervosum) yüzeye çıkar. [[hadzic2017]]',
      'Bu dallar derin servikal fasyanın yüzeyel (investing) yaprağının altında, prevertebral fasyanın üzerinde seyreder; hedef bu plandır. [[hadzic2017]]',
      'Derin servikal pleksus bloğu vertebral arter içine veya intratekal enjeksiyon gibi ciddi komplikasyon riski taşıdığından, rutin uygulamada yüzeyel yaklaşım tercih edilir (NYSORA).',
    ],
    coverage: {
      sensory: ['Kulak kepçesi ve mastoid çevresi derisi', 'Boyun anterolateral derisi', 'Klavikula ve omuz üst kısmı derisi (supraklaviküler sinirler)'],
      motor: ['Anlamlı motor blok beklenmez'],
      notCovered: ['Derin boyun yapıları (karotis cerrahisinde cerrahi alana ek lokal infiltrasyon gerekebilir)'],
    },
    position: {
      patient: 'Sırtüstü veya yarı oturur; baş karşı tarafa hafifçe döndürülür.',
      probe: 'SKM\'nin arka kenarının orta noktasında (yaklaşık krikoid hizası) transvers.',
      view: 'SKM\'nin incelerek sonlandığı arka kenarın hemen derininde, prevertebral fasyanın üzerinde küçük hipoekoik nodüller.',
    },
    steps: [
      { title: 'SKM arka kenarını bul', text: 'Probu SKM üzerinde lateral kaydırarak kasın inceldiği arka kenarı görüntüle.' },
      { title: 'Planı tanımla', text: 'SKM\'nin derininde, prevertebral fasyanın üzerinde ve interskalen oluğun yüzeyelinde yüzeyel pleksus dallarını ara.' },
      { title: 'İğneyi ilerlet', text: 'İn-plane lateralden mediale; iğne ucunu SKM arka kenarının derinine, prevertebral fasyanın yüzeyeline yerleştir.' },
      { title: 'Enjeksiyon', text: 'Aspirasyon sonrası yayılımı izleyerek enjekte et; prevertebral fasyanın derinine geçmekten kaçın.' },
    ],
    localAnesthetic: ['NYSORA teknik sayfası 5–15 mL hacim önermektedir.', 'Bloğa özgü güvenli doz aralığı kullanılmalıdır. [[rosenberg2004]]'],
    pearls: [
      'Prevertebral fasyanın derinine yayılım frenik sinir tutulumuna yol açabilir; enjeksiyonu fasyanın yüzeyelinde tut.',
      'Ultrasonun landmark tekniğine üstünlüğü bugüne kadar net olarak gösterilmemiştir; ultrason daha çok güvenli planı doğrulamak için kullanılır (NYSORA).',
    ],
    complications: [
      { title: 'Derin yayılım', text: 'Frenik sinir bloğu ve ses kısıklığı nadiren görülebilir.' },
      { title: 'Vasküler ponksiyon', text: 'Eksternal juguler ven bu bölgede yüzeyeldir.' },
      { title: 'Derin bloğa özgü riskler', text: 'Pandit ve ark. sistematik derlemesi, derin veya kombine bloğun yüzeyel bloğa göre daha yüksek ciddi komplikasyon oranıyla ilişkili olduğunu bildirmiştir. [[pandit2007]]' },
    ],
    evidence: [
      'Karotis endarterektomide yüzeyel ve derin servikal pleksus bloklarının komplikasyonlarını karşılaştıran sistematik derleme yüzeyel yaklaşımı daha güvenli bulmuştur. [[pandit2007]]',
    ],
    sono: {
      probe: 'linear',
      left: 'Medial',
      right: 'Lateral',
      caption: 'Sağ boyun, SKM arka kenarı orta noktası, transvers kesit. SKM: sternokleidomastoid; YSP: yüzeyel servikal pleksus; ÖSK/OSK: ön/orta skalen; AKK: a. karotis kommunis; VJI: v. juguleris interna.',
      shapes: [
        { kind: 'muscle', d: 'M0,28 C100,26 200,36 266,60 C232,76 120,82 0,80 Z', label: 'SKM', lx: 110, ly: 56 },
        { kind: 'nerve', cx: 266, cy: 78, r: 5, style: 'root' },
        { kind: 'nerve', cx: 278, cy: 86, r: 5, style: 'root' },
        { kind: 'nerve', cx: 258, cy: 90, r: 4, style: 'root', label: 'YSP', lx: 300, ly: 70 },
        { kind: 'vein', cx: 44, cy: 110, rx: 26, ry: 14, label: 'VJI', lx: 44, ly: 114 },
        { kind: 'artery', cx: 34, cy: 148, r: 15, label: 'AKK', lx: 34, ly: 152 },
        { kind: 'muscle', d: 'M104,124 C142,114 170,124 176,152 C170,174 132,176 112,164 Z', label: 'ÖSK', lx: 140, ly: 150 },
        { kind: 'muscle', d: 'M222,124 C272,118 330,128 340,156 C330,176 262,178 232,166 Z', label: 'OSK', lx: 282, ly: 152 },
        { kind: 'fascia', d: 'M84,124 C140,104 260,100 400,108', label: 'Prevertebral fasya', lx: 334, ly: 124 },
        { kind: 'bone', d: 'M140,236 C180,226 240,226 280,238', shadow: true },
        { kind: 'target', d: 'M236,74 C252,98 290,104 318,94', label: 'Hedef', lx: 340, ly: 92 },
      ],
      needle: { x1: 400, y1: 66, x2: 268, y2: 88 },
    },
  },
];
