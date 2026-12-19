// Présentation d'avancement ReceiptVision — mise à jour du 12/12/2026 (v1).
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require("C:/Users/user/.claude/skills/synced/1918f937-9408-4dc4-b90c-b079d258396d_026b5610-bcf2-4d28-ac67-d2b7e57e2281/pptx/scripts/apply_theme.js");

const OUT = process.argv[2];
const IMG = __dirname;

const THEME = {
  name: "ReceiptVision",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2A30", lt1: "FFFFFF", dk2: "0E3B43", lt2: "EAF2EE",
    accent1: "2E9E5B", accent2: "F2A541", accent3: "5C7A89", accent4: "C8553D",
    accent5: "1A5560", accent6: "9FB8AD", hlink: "2E9E5B", folHlink: "5C7A89",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "ReceiptVision — avancement";
pres.author = "Groupe ReceiptVision";
const C = pres.SchemeColor;

const FOOTER = "ReceiptVision · Computer Vision · mise à jour du 12/12/2026";

// ---------- Layouts ----------
pres.defineSlideMaster({
  title: "Titre sombre",
  background: { color: HEX.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.95, w: 6.3, h: 0.85, fontSize: 44, bold: true, color: C.background1, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 1.8, w: 6.3, h: 0.8, fontSize: 20, color: C.background2, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "Contenu clair",
  background: { color: HEX.lt1 },
  margin: [0.3, 0.5, 0.45, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.65, fontSize: 36, bold: true, color: C.text2, valign: "middle", margin: 0 }, text: "" } },
    { text: { text: FOOTER, options: { x: 0.5, y: 5.2, w: 6.5, h: 0.3, fontSize: 10, color: C.accent3, margin: 0 } } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: HEX.accent3, align: "right" },
});
pres.defineSlideMaster({
  title: "Contenu sombre",
  background: { color: HEX.dk2 },
  margin: [0.3, 0.5, 0.45, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.3, w: 9.0, h: 0.65, fontSize: 36, bold: true, color: C.background1, valign: "middle", margin: 0 }, text: "" } },
    { text: { text: FOOTER, options: { x: 0.5, y: 5.2, w: 6.5, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: HEX.accent6, align: "right" },
});

// Motif : un cadre vert fin, comme une boîte de détection OCR.
const detectionBox = (slide, x, y, w, h, name, fill) =>
  slide.addShape(pres.shapes.RECTANGLE, { x, y, w, h, objectName: name, line: { color: C.accent1, width: 1.5 }, fill: fill ? { color: fill } : { type: "none" } });

// ---------- Diapo 1 : présentation du projet ----------
pres.addSection({ title: "1. Projet" });
let s = pres.addSlide({ masterName: "Titre sombre", sectionTitle: "1. Projet" });
s.addText("PROJET DE COMPUTER VISION · AVANCEMENT", { x: 0.6, y: 0.55, w: 6.3, h: 0.3, fontSize: 12, bold: true, color: C.accent1, charSpacing: 1, margin: 0, isTextBox: true, objectName: "Kicker" });
s.addText("ReceiptVision", { placeholder: "title" });
s.addText("OCR et extraction d'informations à partir de tickets de caisse", { placeholder: "body" });
const infoRows = [
  ["PROBLÈME DE VISION", "Détection + reconnaissance de texte (OCR) sur des tickets dégradés"],
  ["DOMAINE", "Numérisation des dépenses : comptabilité, notes de frais"],
  ["GROUPE", "[Prénom Nom 1] · [Prénom Nom 2] · [Prénom Nom 3]"],
];
infoRows.forEach(([label, value], i) => {
  s.addText(
    [
      { text: label, options: { fontSize: 11, bold: true, color: C.accent1, charSpacing: 1, breakLine: true } },
      { text: value, options: { fontSize: 15, color: C.background1 } },
    ],
    { x: 0.6, y: 2.8 + i * 0.72, w: 6.2, h: 0.66, valign: "top", margin: 0, paraSpaceAfter: 2, isTextBox: true, objectName: `Info ${label}` },
  );
});
const recH = 4.55, recW = (recH * 700) / 1489;
s.addImage({ path: path.join(IMG, "receipt_annotated.png"), x: 7.25, y: 0.35, w: recW, h: recH, objectName: "Ticket annoté", altText: "Ticket de caisse du dataset SROIE avec les lignes de texte détectées par Tesseract encadrées en vert" });
detectionBox(s, 7.2, 0.3, recW + 0.1, recH + 0.1, "Cadre ticket");
s.addText("Ticket SROIE (validation) : lignes détectées par Tesseract 5", { x: 6.55, y: 5.02, w: 3.0, h: 0.4, fontSize: 10, color: C.background2, align: "right", margin: 0, isTextBox: true, objectName: "Légende ticket" });
s.addNotes(
  "Orateur : [Membre 1] — 30 secondes.\n" +
  "Bonjour, nous sommes [noms]. Notre projet s'appelle ReceiptVision.\n" +
  "Le problème de vision est la lecture automatique de tickets de caisse : détecter les zones de texte, les reconnaître (OCR), puis en extraire les informations utiles.\n" +
  "L'application visée est la numérisation des dépenses : comptabilité, notes de frais.\n" +
  "À droite, un vrai ticket de notre jeu de validation : chaque cadre vert est une ligne détectée par notre pipeline actuel.",
);

// ---------- Diapo 2 : problématique et objectifs ----------
pres.addSection({ title: "2. Problématique" });
s = pres.addSlide({ masterName: "Contenu clair", sectionTitle: "2. Problématique" });
s.addText("Problématique et objectifs", { placeholder: "title" });
s.addText(
  [
    { text: "Besoin  ", options: { bold: true, color: C.accent1 } },
    { text: "Tickets photographiés ou scannés : flou, faible contraste, plis, impression thermique pâle → OCR et extraction peu fiables." },
  ],
  { x: 0.5, y: 1.1, w: 5.3, h: 0.6, fontSize: 14, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Besoin" },
);
detectionBox(s, 0.5, 1.88, 5.3, 1.32, "Cadre problématique");
s.addText(
  [
    { text: "PROBLÉMATIQUE", options: { fontSize: 11, bold: true, color: C.accent1, charSpacing: 1, breakLine: true } },
    { text: "Quel couple prétraitement + moteur OCR donne le meilleur compromis entre qualité de transcription, extraction des champs et temps de calcul ? Un CRNN adapté au domaine réduit-il les erreurs ?", options: { fontSize: 14, italic: true, color: C.text1 } },
  ],
  { x: 0.65, y: 1.95, w: 5.0, h: 1.18, valign: "top", margin: 0, paraSpaceAfter: 3, isTextBox: true, objectName: "Problématique" },
);
s.addText("Objectifs", { x: 0.5, y: 3.4, w: 5.3, h: 0.3, fontSize: 14, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Titre objectifs" });
const objectifs = [
  "Comparer 2 moteurs OCR × 3 prétraitements",
  "Extraire 4 champs : commerçant, date, adresse, total",
  "Entraîner un CRNN sur les lignes SROIE (extension)",
  "Démo Streamlit avec export JSON / CSV",
];
s.addText(
  objectifs.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < objectifs.length - 1 } })),
  { x: 0.5, y: 3.72, w: 5.3, h: 1.3, fontSize: 14, color: C.text1, valign: "top", margin: 0, paraSpaceAfter: 3, isTextBox: true, objectName: "Objectifs" },
);
s.addShape(pres.shapes.RECTANGLE, { x: 6.1, y: 1.1, w: 3.4, h: 3.97, fill: { color: C.background2 }, line: { type: "none" }, objectName: "Carte données" });
const dx = 6.3, dw = 3.0;
s.addText("Données : ICDAR 2019 SROIE", { x: dx, y: 1.22, w: dw, h: 0.32, fontSize: 14, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Titre données" });
s.addText(
  [
    { text: "973", options: { fontSize: 40, bold: true, color: C.accent1, breakLine: true } },
    { text: "tickets scannés et annotés", options: { fontSize: 12, color: C.text1 } },
  ],
  { x: dx, y: 1.58, w: dw, h: 0.95, valign: "top", margin: 0, isTextBox: true, objectName: "Stat tickets" },
);
s.addText(
  [
    { text: "626 train · 347 test", options: { fontSize: 16, bold: true, color: C.text2, breakLine: true } },
    { text: "Validation : 94 tickets tirés du train (15 %, graine 42) ; le test est réservé à l'évaluation finale", options: { fontSize: 12, color: C.text1, breakLine: true } },
    { text: "Version v2 : texte complet des lignes, doublons retirés", options: { fontSize: 12, color: C.text1, breakLine: true } },
    { text: "Annotations : lignes de texte + boîtes + 4 champs clés", options: { fontSize: 12, color: C.text1 } },
  ],
  { x: dx, y: 2.6, w: dw, h: 2.0, valign: "top", margin: 0, paraSpaceAfter: 5, isTextBox: true, objectName: "Détails données" },
);
s.addText("CC BY 4.0 · Huang et al., ICDAR 2019", { x: dx, y: 4.68, w: dw, h: 0.28, fontSize: 10, color: C.accent3, margin: 0, isTextBox: true, objectName: "Source données" });
s.addNotes(
  "Orateur : [Membre 1] — 1 minute.\n" +
  "Contexte : les tickets sont souvent photographiés avec du flou, peu de contraste, des plis ; l'impression thermique s'efface. L'OCR devient peu fiable, donc l'extraction aussi.\n" +
  "Notre problématique : quel couple prétraitement + moteur OCR donne le meilleur compromis entre la qualité de la transcription, l'extraction des champs et le temps de calcul ? Et est-ce qu'un reconnaisseur CRNN entraîné sur notre domaine fait mieux ?\n" +
  "Objectifs : comparer 2 moteurs et 3 prétraitements, extraire 4 champs, entraîner un CRNN en extension, et livrer une démo.\n" +
  "Données : ICDAR 2019 SROIE, 973 tickets scannés, 626 en entraînement et 347 en test. Nous utilisons la version v2, issue du téléchargement officiel : la première version que nous avions prise coupait le texte des lignes à la première virgule (nous y revenons dans l'avancement). Nous avons créé une validation de 94 tickets à partir du train, découpée par ticket, pour régler nos choix sans jamais regarder le test.",
);

// ---------- Diapo 3 : démarche et modèles ----------
pres.addSection({ title: "3. Méthode" });
s = pres.addSlide({ masterName: "Contenu clair", sectionTitle: "3. Méthode" });
s.addText("Démarche et modèles", { placeholder: "title" });
const steps = [
  ["Image", ["ticket JPG / PNG"]],
  ["Prétraitement", ["original, CLAHE", "ou seuillage"]],
  ["OCR", ["détection +", "reconnaissance"]],
  ["Extraction", ["règles + regex", "→ 4 champs"]],
  ["Évaluation", ["métriques +", "démo Streamlit"]],
];
const stepW = 1.6, gap = 0.25;
steps.forEach(([t, sub], i) => {
  const x = 0.5 + i * (stepW + gap);
  s.addShape(pres.shapes.RECTANGLE, { x, y: 1.12, w: stepW, h: 0.82, fill: { color: i === 2 ? C.text2 : C.background2 }, line: { type: "none" }, objectName: `Étape ${t}` });
  s.addText(
    [
      { text: t, options: { fontSize: 14, bold: true, color: i === 2 ? C.background1 : C.text2, breakLine: true } },
      ...sub.map((line, j) => ({ text: line, options: { fontSize: 11, color: i === 2 ? C.background2 : C.text1, breakLine: j < sub.length - 1 } })),
    ],
    { x: x + 0.08, y: 1.16, w: stepW - 0.16, h: 0.74, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `Texte étape ${t}` },
  );
  if (i < steps.length - 1) {
    s.addShape(pres.shapes.LINE, { x: x + stepW + 0.03, y: 1.53, w: gap - 0.06, h: 0, line: { color: C.accent1, width: 2, endArrowType: "triangle" }, objectName: `Flèche ${i + 1}` });
  }
});
const models = [
  ["Tesseract 5", "BASELINE · ÉVALUÉ", ["Analyse de mise en page + reconnaissance LSTM", "CPU, sans entraînement : notre référence"]],
  ["PaddleOCR PP-OCRv5", "PRÉ-ENTRAÎNÉ · BRANCHÉ", ["Détection DB (segmentation du texte) + reconnaissance SVTR", "Transfer learning, léger sur CPU"]],
  ["CRNN", "NOTRE CONTRIBUTION · À FAIRE", ["CNN + BiLSTM + perte CTC : pas besoin d'aligner les caractères", "Entraîné sur 28 709 lignes SROIE, augmentation légère"]],
];
const cardW = 2.85, cardGap = 0.225;
models.forEach(([name, tag, lines], i) => {
  const x = 0.5 + i * (cardW + cardGap);
  detectionBox(s, x, 2.15, cardW, 2.0, `Cadre ${name}`);
  s.addText(
    [
      { text: name, options: { fontSize: 16, bold: true, color: C.text2, breakLine: true } },
      { text: tag, options: { fontSize: 10, bold: true, color: C.accent1, charSpacing: 1, breakLine: true } },
      ...lines.map((l, j) => ({ text: l, options: { fontSize: 13, color: C.text1, bullet: { indent: 12 }, breakLine: j < lines.length - 1 } })),
    ],
    { x: x + 0.15, y: 2.25, w: cardW - 0.3, h: 1.82, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true, objectName: `Modèle ${name}` },
  );
});
const metrics = [
  ["TRANSCRIPTION", "CER · WER"],
  ["EXTRACTION", "Exact-match par champ"],
  ["VITESSE", "Temps par image"],
  ["DÉTECTION", "IoU des boîtes (option)"],
];
s.addShape(pres.shapes.RECTANGLE, { x: 0.5, y: 4.32, w: 9.0, h: 0.75, fill: { color: C.background2 }, line: { type: "none" }, objectName: "Bandeau métriques" });
metrics.forEach(([label, value], i) => {
  s.addText(
    [
      { text: label, options: { fontSize: 10, bold: true, color: C.accent1, charSpacing: 1, breakLine: true } },
      { text: value, options: { fontSize: 14, bold: true, color: C.text2 } },
    ],
    { x: 0.7 + i * 2.2, y: 4.38, w: 2.1, h: 0.64, valign: "middle", margin: 0, isTextBox: true, objectName: `Métrique ${label}` },
  );
});
s.addNotes(
  "Orateur : [Membre 2] — 1 minute 30.\n" +
  "Le pipeline : l'image du ticket, un prétraitement OpenCV (original, niveaux de gris + CLAHE, ou seuillage adaptatif), l'OCR qui détecte puis reconnaît le texte, l'extraction des 4 champs par règles et expressions régulières, puis l'évaluation et la démo.\n" +
  "Trois modèles, chacun avec une raison :\n" +
  "— Tesseract 5 est la baseline classique : analyse de mise en page et reconnaissance par LSTM, sur CPU, sans entraînement.\n" +
  "— PaddleOCR PP-OCRv5 est un pipeline deep learning pré-entraîné : un détecteur DB qui segmente les zones de texte, puis un reconnaisseur SVTR. C'est du transfer learning : on profite d'un modèle entraîné sur de gros volumes, et la version mobile reste rapide sur CPU.\n" +
  "— Le CRNN est notre contribution : un CNN extrait les caractéristiques visuelles, un BiLSTM lit la séquence, et la perte CTC permet d'apprendre sans savoir où se trouve chaque caractère. Nous l'entraînons sur les 28 709 lignes annotées du train, avec une augmentation légère (flou, rotation, bruit), pour l'adapter aux tickets en majuscules et à l'impression thermique.\n" +
  "Métriques : le CER, car une seule erreur de caractère suffit à fausser un montant ou une date ; le WER ; l'exact-match par champ, car c'est l'usage final ; et le temps par image pour la faisabilité.",
);

// ---------- Diapo 4 : avancement et challenges ----------
pres.addSection({ title: "4. Avancement" });
s = pres.addSlide({ masterName: "Contenu clair", sectionTitle: "4. Avancement" });
s.addText("Avancement et challenges", { placeholder: "title" });
s.addText("v1 : référence corrigée · extraction par règles · PaddleOCR branché · tableau de bord · 36 tests", { x: 0.5, y: 0.95, w: 9.0, h: 0.3, fontSize: 12, italic: true, color: C.accent3, margin: 0, isTextBox: true, objectName: "Réalisé" });
s.addChart(
  pres.charts.BAR,
  [{ name: "CER moyen", labels: ["Original", "Gris + CLAHE", "Seuillage adaptatif"], values: [0.138, 0.152, 0.215] }],
  {
    x: 0.5, y: 1.35, w: 4.4, h: 2.25, barDir: "col", objectName: "Graphique CER",
    chartColors: [HEX.accent1, HEX.accent3, HEX.accent4],
    showTitle: true, title: "CER moyen sur la validation (plus bas = mieux)", titleFontSize: 12, titleColor: HEX.dk1, titleFontFace: "+mn-lt",
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 12, dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt",
    catAxisLabelFontSize: 11, catAxisLabelColor: HEX.dk1, catAxisLabelFontFace: "+mn-lt", catGridLine: { style: "none" },
    valAxisHidden: true, valAxisMinVal: 0, valAxisMaxVal: 0.27, valGridLine: { style: "none" },
    showLegend: false, barGapWidthPct: 60,
  },
);
s.addText("Champs exacts · OCR Tesseract (sur texte de référence)", { x: 0.5, y: 3.68, w: 4.4, h: 0.28, fontSize: 11, color: C.accent3, margin: 0, isTextBox: true, objectName: "Titre champs" });
const fields = [["82 %", "Date", "98 %"], ["67 %", "Total", "93 %"], ["48 %", "Commerçant", "93 %"], ["37 %", "Adresse", "73 %"]];
fields.forEach(([v, l, ref], i) => {
  const x = 0.5 + i * 1.133;
  detectionBox(s, x, 4.0, 1.0, 0.95, `Cadre champ ${l}`);
  s.addText(
    [
      { text: v, options: { fontSize: 22, bold: true, color: C.text2, breakLine: true } },
      { text: l, options: { fontSize: 11, color: C.text1, breakLine: true } },
      { text: `(${ref})`, options: { fontSize: 10, color: C.accent3 } },
    ],
    { x, y: 4.03, w: 1.0, h: 0.89, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `Champ ${l}` },
  );
});
const stripH = 4.3 / (1608 / 254);
s.addImage({ path: path.join(IMG, "preprocessing_strip.png"), x: 5.2, y: 1.35, w: 4.3, h: stripH, objectName: "Prétraitements", altText: "Même en-tête de ticket en version originale, gris + CLAHE et seuillage adaptatif" });
s.addText("Même en-tête : original · gris + CLAHE · seuillage adaptatif", { x: 5.2, y: 1.35 + stripH + 0.04, w: 4.3, h: 0.26, fontSize: 10, color: C.accent3, margin: 0, isTextBox: true, objectName: "Légende prétraitements" });
s.addText("Challenges → pistes", { x: 5.2, y: 2.42, w: 4.3, h: 0.3, fontSize: 14, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Titre challenges" });
const challenges = [
  ["Référence tronquée, corrigée", "Source v0 : texte coupé à la 1re virgule (554/626 tickets) → SROIE v2 ; CER 0.263 → 0.138"],
  ["Prétraitement : pas de gain moyen", "CLAHE améliore 25 tickets mais en dégrade 36 → régler bloc et psm sur val"],
  ["L'OCR limite l'extraction", "Commerçant : 93 % sur la référence, 48 % après OCR → meilleur moteur, CRNN"],
];
challenges.forEach(([t, d], i) => {
  const y = 2.8 + i * 0.75;
  s.addShape(pres.shapes.OVAL, { x: 5.2, y: y + 0.02, w: 0.3, h: 0.3, fill: { color: C.accent1 }, line: { type: "none" }, objectName: `Pastille ${i + 1}` });
  s.addText(String(i + 1), { x: 5.2, y: y + 0.02, w: 0.3, h: 0.3, fontSize: 12, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `Numéro ${i + 1}` });
  s.addText(
    [
      { text: t, options: { fontSize: 14, bold: true, color: C.text2, breakLine: true } },
      { text: d, options: { fontSize: 12, color: C.text1 } },
    ],
    { x: 5.62, y, w: 3.88, h: 0.7, valign: "top", margin: 0, isTextBox: true, objectName: `Challenge ${i + 1}` },
  );
});
s.addNotes(
  "Orateur : [Membre 3] — 1 minute.\n" +
  "Ce qui est fait depuis la v0 : la référence de texte a été corrigée, l'extraction des quatre champs repose sur des règles réglées sur la validation, PaddleOCR est branché dans le pipeline et dans la démo, et un tableau de bord présente les statistiques. 36 tests automatisés.\n" +
  "Résultats sur les 94 tickets de validation : CER moyen de 0,138 sur l'image originale, 0,152 avec CLAHE et 0,215 avec le seuillage adaptatif. Après OCR, 82 % des dates, 67 % des totaux, 48 % des commerçants et 37 % des adresses sont exacts. Entre parenthèses, les mêmes règles appliquées au texte de référence, sans erreur d'OCR : 98, 93, 93 et 73 %.\n" +
  "Challenges :\n" +
  "1. Nous avons découvert que la version de SROIE prise au départ coupait chaque ligne à la première virgule : 554 tickets sur 626 perdaient une partie de leur adresse. Notre premier CER de 0,263 était donc surestimé. Nous sommes passés à la version v2, issue du téléchargement officiel, en gardant exactement la même validation : le CER tombe à 0,138.\n" +
  "2. Le prétraitement n'apporte rien en moyenne sur ces scans déjà propres. CLAHE améliore quand même 25 tickets et en dégrade 36. Piste : régler la taille de bloc et le mode de segmentation de Tesseract sur la validation.\n" +
  "3. L'OCR est maintenant le goulot de l'extraction : nos règles trouvent 93 % des commerçants sur le texte de référence, mais 48 % seulement après OCR. D'où la suite : PaddleOCR et le CRNN.",
);

// ---------- Diapo 5 : prochaines étapes et répartition ----------
pres.addSection({ title: "5. Suite" });
s = pres.addSlide({ masterName: "Contenu sombre", sectionTitle: "5. Suite" });
s.addText("Suite du projet et organisation", { placeholder: "title" });
const timeline = [
  ["13–20 déc", "PaddleOCR sur val + comparaison"],
  ["21 déc–3 jan", "Réglages psm / bloc, analyse d'erreurs"],
  ["4–10 jan", "CRNN : crops de lignes, entraînement CTC"],
  ["11–17 jan", "Gel, puis évaluation unique sur test"],
  ["18–24 jan", "CRNN vs Tesseract vs PaddleOCR"],
  ["25–31 jan", "Rapport final et démonstration"],
];
const tlX = 0.6, tlW = 8.8, colW = tlW / timeline.length, lineY = 1.62;
s.addShape(pres.shapes.LINE, { x: tlX, y: lineY, w: tlW, h: 0, line: { color: C.accent6, width: 2 }, objectName: "Ligne planning" });
timeline.forEach(([date, task], i) => {
  const cx = tlX + colW * (i + 0.5);
  s.addText(date, { x: cx - colW / 2 + 0.04, y: 1.15, w: colW - 0.08, h: 0.3, fontSize: 13, bold: true, color: C.accent1, align: "center", margin: 0, isTextBox: true, objectName: `Date ${i + 1}` });
  s.addShape(pres.shapes.OVAL, { x: cx - 0.11, y: lineY - 0.11, w: 0.22, h: 0.22, fill: { color: C.accent1 }, line: { color: C.text2, width: 2 }, objectName: `Jalon ${i + 1}` });
  s.addText(task, { x: cx - colW / 2 + 0.06, y: 1.85, w: colW - 0.12, h: 0.85, fontSize: 13, color: C.background1, align: "center", valign: "top", margin: 0, isTextBox: true, objectName: `Tâche ${i + 1}` });
});
const roles = [
  ["[Prénom Nom 1]", "Données & évaluation", "SROIE, métriques, analyse d'erreurs, test final"],
  ["[Prénom Nom 2]", "Vision & modèles", "Prétraitement, PaddleOCR, entraînement du CRNN"],
  ["[Prénom Nom 3]", "Extraction & application", "Règles des champs, Streamlit, intégration"],
];
roles.forEach(([who, role, detail], i) => {
  const x = 0.5 + i * (cardW + cardGap);
  detectionBox(s, x, 3.15, cardW, 1.5, `Cadre rôle ${i + 1}`, HEX.accent5);
  s.addText(
    [
      { text: who, options: { fontSize: 12, bold: true, color: C.accent1, breakLine: true } },
      { text: role, options: { fontSize: 16, bold: true, color: C.background1, breakLine: true } },
      { text: detail, options: { fontSize: 13, color: C.background2 } },
    ],
    { x: x + 0.18, y: 3.27, w: cardW - 0.36, h: 1.28, valign: "top", margin: 0, paraSpaceAfter: 4, isTextBox: true, objectName: `Rôle ${i + 1}` },
  );
});
s.addNotes(
  "Orateur : [Membre 3], ou chaque membre présente sa propre carte — 1 minute.\n" +
  "Planning jusqu'à fin janvier : PaddleOCR est déjà branché, il reste à l'exécuter sur la validation pour comparer les deux moteurs ; ensuite les réglages et l'analyse d'erreurs, l'entraînement du CRNN, le gel de la configuration avec une seule évaluation sur le test, la comparaison des trois reconnaisseurs, et enfin le rapport et la démo.\n" +
  "Répartition : [Membre 1] s'occupe des données et de l'évaluation, [Membre 2] de la vision et des modèles, [Membre 3] de l'extraction et de l'application.\n" +
  "À adapter : les dates supposent un rendu fin janvier, et pour un binôme, il faut fusionner deux cartes.",
);

(async () => {
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
