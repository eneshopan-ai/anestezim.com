import type { Reference } from './types';

/*
 * Kaynakça
 * --------
 * Buradaki her künye, 26.10.2026 tarihinde PubMed, dergi (rapm.bmj.com,
 * Cochrane Library vb.) ya da yayınevi kayıtları üzerinden tek tek kontrol
 * edilmiştir. DOI ve PMID alanları yalnızca kayıtta görülerek teyit
 * edildiyse doldurulmuştur; teyit edilemeyen tanımlayıcılar bilerek boş
 * bırakılmış ve yerine PubMed başlık araması bağlantısı verilmiştir.
 *
 * Yeni kaynak eklerken aynı kuralı izleyin: teyit edilmeyen DOI/PMID yazmayın.
 */
export const references: Record<string, Reference> = {
  urmey1991: {
    id: 'urmey1991',
    kind: 'makale',
    citation:
      'Urmey WF, Talts KH, Sharrock NE. One hundred percent incidence of hemidiaphragmatic paresis associated with interscalene brachial plexus anesthesia as diagnosed by ultrasonography. Anesth Analg. 1991;72(4):498–503.',
    pmid: '2006740',
    doi: '10.1213/00000539-199104000-00014',
  },
  riazi2008: {
    id: 'riazi2008',
    kind: 'makale',
    citation:
      'Riazi S, Carmichael N, Awad I, Holtby RM, McCartney CJ. Effect of local anaesthetic volume (20 vs 5 ml) on the efficacy and respiratory consequences of ultrasound-guided interscalene brachial plexus block. Br J Anaesth. 2008;101:549–556.',
    doi: '10.1093/bja/aen229',
  },
  kim2019: {
    id: 'kim2019',
    kind: 'makale',
    citation:
      'Kim DH, et al. Superior trunk block: a phrenic-sparing alternative to the interscalene block. A randomized controlled trial. Anesthesiology. 2019;131(3):521–533.',
    pmid: '31283740',
    doi: '10.1097/ALN.0000000000002841',
  },
  chan2003: {
    id: 'chan2003',
    kind: 'makale',
    citation:
      'Chan VWS, Perlas A, Rawson R, Odukoya O. Ultrasound-guided supraclavicular brachial plexus block. Anesth Analg. 2003;97(5):1514–1517.',
  },
  perlas2009: {
    id: 'perlas2009',
    kind: 'makale',
    citation:
      'Perlas A, Lobo G, Lo N, Brull R, Chan VWS, Karkhanis R. Ultrasound-guided supraclavicular block: outcome of 510 consecutive cases. Reg Anesth Pain Med. 2009;34(2):171–176.',
    url: 'https://rapm.bmj.com/content/34/2/171-176',
  },
  sandhu2002: {
    id: 'sandhu2002',
    kind: 'makale',
    citation:
      'Sandhu NS, Capan LM. Ultrasound-guided infraclavicular brachial plexus block. Br J Anaesth. 2002;89(2):254–259.',
  },
  sandhu2006: {
    id: 'sandhu2006',
    kind: 'makale',
    citation:
      'Sandhu NS, Manne JS, Medabalmi PK, Capan LM. Sonographically guided infraclavicular brachial plexus block in adults: a retrospective analysis of 1146 cases. J Ultrasound Med. 2006;25:1555–1561.',
  },
  bernucci2012: {
    id: 'bernucci2012',
    kind: 'makale',
    citation:
      'Bernucci F, Gonzalez AA, Finlayson RJ, Tran DQH. A prospective, randomized comparison between perivascular and perineural ultrasound-guided axillary brachial plexus block. Reg Anesth Pain Med. 2012;37(5):473–477.',
    url: 'https://rapm.bmj.com/content/37/5/473',
  },
  pandit2007: {
    id: 'pandit2007',
    kind: 'sistematik-derleme',
    citation:
      'Pandit JJ, Satya-Krishna R, Gration P. Superficial or deep cervical plexus block for carotid endarterectomy: a systematic review of complications. Br J Anaesth. 2007;99(2):159–169.',
    doi: '10.1093/bja/aem160',
  },
  guay2020: {
    id: 'guay2020',
    kind: 'sistematik-derleme',
    citation:
      'Guay J, Kopp S. Peripheral nerve blocks for hip fractures in adults. Cochrane Database Syst Rev. 2020;11:CD001159.',
    doi: '10.1002/14651858.CD001159.pub3',
  },
  hebbard2011: {
    id: 'hebbard2011',
    kind: 'makale',
    citation:
      'Hebbard P, Ivanusic J, Sha S. Ultrasound-guided supra-inguinal fascia iliaca block: a cadaveric evaluation of a novel approach. Anaesthesia. 2011;66(4):300–305.',
    pmid: '21401544',
  },
  desmet2017: {
    id: 'desmet2017',
    kind: 'makale',
    citation:
      'Desmet M, et al. A longitudinal supra-inguinal fascia iliaca compartment block reduces morphine consumption after total hip arthroplasty. Reg Anesth Pain Med. 2017;42(3):327.',
    url: 'https://rapm.bmj.com/content/42/3/327',
  },
  giron2018: {
    id: 'giron2018',
    kind: 'makale',
    citation:
      'Girón-Arango L, Peng PWH, Chin KJ, Brull R, Perlas A. Pericapsular nerve group (PENG) block for hip fracture. Reg Anesth Pain Med. 2018;43(8):859–863.',
    doi: '10.1097/AAP.0000000000000847',
  },
  jaeger2013: {
    id: 'jaeger2013',
    kind: 'makale',
    citation:
      'Jæger P, Nielsen ZJ, Henningsen MH, Hilsted KL, Mathiesen O, Dahl JB. Adductor canal block versus femoral nerve block and quadriceps strength: a randomized, double-blind, placebo-controlled, crossover study in healthy volunteers. Anesthesiology. 2013;118(2):409–415.',
    pmid: '23241723',
  },
  kwofie2013: {
    id: 'kwofie2013',
    kind: 'makale',
    citation:
      'Kwofie MK, Shastri UD, Gadsden JC, et al. The effects of ultrasound-guided adductor canal block versus femoral nerve block on quadriceps strength and fall risk: a blinded, randomized trial of volunteers. Reg Anesth Pain Med. 2013;38(4):321–325.',
    pmid: '23788068',
    doi: '10.1097/AAP.0b013e318295df80',
  },
  perlas2008: {
    id: 'perlas2008',
    kind: 'makale',
    citation:
      'Perlas A, Brull R, Chan VWS, McCartney CJL, Nuica A, Abbas S. Ultrasound guidance improves the success of sciatic nerve block at the popliteal fossa. Reg Anesth Pain Med. 2008;33(3):259–265.',
    url: 'https://rapm.bmj.com/content/33/3/259',
  },
  forero2016: {
    id: 'forero2016',
    kind: 'makale',
    citation:
      'Forero M, Adhikary SD, Lopez H, Tsui C, Chin KJ. The erector spinae plane block: a novel analgesic technique in thoracic neuropathic pain. Reg Anesth Pain Med. 2016;41(5):621–627.',
    pmid: '27501016',
    doi: '10.1097/AAP.0000000000000451',
  },
  hebbard2007: {
    id: 'hebbard2007',
    kind: 'makale',
    citation:
      'Hebbard P, Fujiwara Y, Shibata Y, Royse C. Ultrasound-guided transversus abdominis plane (TAP) block. Anaesth Intensive Care. 2007;35:616–617.',
  },
  chin2017: {
    id: 'chin2017',
    kind: 'kılavuz',
    citation:
      'Chin KJ, McDonnell JG, Carvalho B, Sharkey A, Pawa A, Gadsden J. Essentials of our current understanding: abdominal wall blocks. Reg Anesth Pain Med. 2017;42(2):133–183.',
    doi: '10.1097/AAP.0000000000000545',
  },
  elboghdadly2021: {
    id: 'elboghdadly2021',
    kind: 'kılavuz',
    citation:
      'El-Boghdadly K, et al. Standardizing nomenclature in regional anesthesia: an ASRA-ESRA Delphi consensus study of abdominal wall, paraspinal, and chest wall blocks. Reg Anesth Pain Med. 2021;46(7):571–580.',
    doi: '10.1136/rapm-2020-102451',
  },
  blanco2011: {
    id: 'blanco2011',
    kind: 'makale',
    citation:
      "Blanco R. The 'pecs block': a novel technique for providing analgesia after breast surgery. Anaesthesia. 2011;66(9):847–848.",
    doi: '10.1111/j.1365-2044.2011.06838.x',
  },
  blanco2012: {
    id: 'blanco2012',
    kind: 'makale',
    citation:
      'Blanco R, Fajardo M, Parras Maldonado T. Ultrasound description of Pecs II (modified Pecs I): a novel approach to breast surgery. Rev Esp Anestesiol Reanim. 2012;59:470–475.',
    doi: '10.1016/j.redar.2012.07.003',
  },
  blanco2013: {
    id: 'blanco2013',
    kind: 'makale',
    citation:
      'Blanco R, Parras T, McDonnell JG, Prats-Galino A. Serratus plane block: a novel ultrasound-guided thoracic wall nerve block. Anaesthesia. 2013;68(11):1107–1113.',
    doi: '10.1111/anae.12344',
  },
  neal2018: {
    id: 'neal2018',
    kind: 'kılavuz',
    citation:
      'Neal JM, Barrington MJ, Fettiplace MR, et al. The Third American Society of Regional Anesthesia and Pain Medicine Practice Advisory on Local Anesthetic Systemic Toxicity: executive summary 2017. Reg Anesth Pain Med. 2018;43(2):113–123.',
    url: 'https://rapm.bmj.com/content/43/2/113',
  },
  neal2021: {
    id: 'neal2021',
    kind: 'kılavuz',
    citation:
      'Neal JM, Neal EJ, Weinberg GL. American Society of Regional Anesthesia and Pain Medicine Local Anesthetic Systemic Toxicity checklist: 2020 version. Reg Anesth Pain Med. 2021;46(1):81.',
    url: 'https://rapm.bmj.com/content/46/1/81',
  },
  neal2015: {
    id: 'neal2015',
    kind: 'kılavuz',
    citation:
      'Neal JM, Barrington MJ, Brull R, et al. The Second ASRA Practice Advisory on Neurologic Complications Associated With Regional Anesthesia and Pain Medicine: executive summary 2015. Reg Anesth Pain Med. 2015;40(5):401–430.',
    doi: '10.1097/AAP.0000000000000286',
  },
  horlocker2018: {
    id: 'horlocker2018',
    kind: 'kılavuz',
    citation:
      'Horlocker TT, Vandermeulen E, Kopp SL, Gogarten W, Leffert LR, Benzon HT. Regional anesthesia in the patient receiving antithrombotic or thrombolytic therapy: American Society of Regional Anesthesia and Pain Medicine evidence-based guidelines (fourth edition). Reg Anesth Pain Med. 2018;43(3):263–309.',
    doi: '10.1097/AAP.0000000000000763',
  },
  barrington2013: {
    id: 'barrington2013',
    kind: 'makale',
    citation:
      'Barrington MJ, Kluger R. Ultrasound guidance reduces the risk of local anesthetic systemic toxicity following peripheral nerve blockade. Reg Anesth Pain Med. 2013;38(4):289–299.',
    url: 'https://rapm.bmj.com/content/38/4/289',
  },
  rosenberg2004: {
    id: 'rosenberg2004',
    kind: 'makale',
    citation:
      'Rosenberg PH, Veering BT, Urmey WF. Maximum recommended doses of local anesthetics: a multifactorial concept. Reg Anesth Pain Med. 2004;29(6):564–575.',
    pmid: '15635516',
    doi: '10.1016/j.rapm.2004.08.003',
  },
  hadzic2017: {
    id: 'hadzic2017',
    kind: 'kitap',
    citation:
      "Hadzic A, ed. Hadzic's Textbook of Regional Anesthesia and Acute Pain Management. 2nd ed. New York: McGraw-Hill Education; 2017. ISBN 978-0-07-171759-5.",
  },
};

/** Künye için en güvenilir doğrulama bağlantısını döndürür. */
export function referenceHref(ref: Reference): string {
  if (ref.doi) return `https://doi.org/${ref.doi}`;
  if (ref.pmid) return `https://pubmed.ncbi.nlm.nih.gov/${ref.pmid}/`;
  if (ref.url) return ref.url;
  if (ref.kind === 'kitap') {
    return `https://search.worldcat.org/search?q=${encodeURIComponent('Hadzic Textbook of Regional Anesthesia Acute Pain Management 2nd')}`;
  }
  // Başlık araması: tanımlayıcı uydurmak yerine kullanıcıyı PubMed kaydına yönlendirir.
  const title = ref.citation.split('. ')[1] ?? ref.citation;
  return `https://pubmed.ncbi.nlm.nih.gov/?term=${encodeURIComponent(title)}`;
}
