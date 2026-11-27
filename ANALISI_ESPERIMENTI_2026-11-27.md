# PruKen: analisi critica degli esperimenti e storia per l'orale (max 10 minuti)

Redatta il 27 novembre 2026. Sostituisce `ANALISI_ESPERIMENTI_2026-11-21.md`, che non comprendeva gli esperimenti 26–34.

**Etichette.** Ogni affermazione porta un'etichetta:
- **(P)**: viene dal paper, arXiv 2512.07580v2;
- **(R)**: viene dalla repository;
- **(D)**: è una mia deduzione.

**Numerazione.**
- E1–E34 seguono le righe di `EXPERIMENTS_SUMMARY.md`.
- **T400** è `experiments/textvqa400` e **WG** è `experiments/window_groups`.
- Nell'analisi del 21/11 questi due studi erano numerati E26 ed E27. Lì i numeri indicano altri esperimenti.

**Che cosa ho ricalcolato.**
- Gli intervalli appaiati della baseline E2, da `experiments/textvqa200/results/2026-11-15/*/per_example.json`.
- Il test di eterogeneità tra E29 ed E32, da `first_token_case/results/per_image.csv` e `criterion_depth/results/per_image.csv`.

Tutti gli altri numeri vengono da `RESULTS.md` e `summary.json`. Ho controllato a campione che coincidano con `EXPERIMENTS_SUMMARY.md`. Non ho rieseguito l'inferenza.

---

## 1. Sintesi in 5 righe

1. **(P)** Il paper misura l'informazione di un token visivo così: conserva solo quel token e guarda quanto sale la probabilità del *primo token* della risposta corretta. Su TextVQA questa informazione si annulla verso il layer 24 di LLaVA-1.5-7B, e da lì il pruning casuale è competitivo (§3.2, Eq. 6; §4.1, Fig. 8b).
2. **(R)** Lo stesso orizzonte compare anche sulla **risposta generata**. Togliere tutti i token visivi costa 17,65 pp di score a K3 e 0,72 pp [−0,77; 2,20] a K24. Dal K20 il pruning casuale a 72 patch vale quanto non avere immagine (E32).
3. **(R)** La misura sul primo token è però un indicatore fragile dell'utilità. Su quattro coorti nuove un selettore basato sulla risposta (sequenza con maiuscola ed EOS) produce risposte migliori:
   - +5,85 pp (E11);
   - +5,60 pp (E26);
   - +6,19 pp a K3/72, cioè al budget del paper (E27);
   - +1,82 pp su VQAv2 (E33).

   Gran parte del guadagno viene dalla tokenizzazione (maiuscole, marcatore `▁`, cifre). Oltre la grafia, il vantaggio della sequenza non si replica: +4,14 pp in E29 contro +0,40 pp in E32 (eterogeneità p ≈ 0,01, mio calcolo).
4. **(R)** Esistono gruppi di finestre che correggono risposte che nessuna finestra singola corregge: 14/200 immagini, con 8 finestre (E18). In media però i gruppi sono **subadditivi**: eccesso −3,91 pp [−6,77; −1,44]. Gli effetti di gruppo crollano già dopo il blocco 0, e un orizzonte delle interazioni distinto da quello dei singoli non è identificato.
5. **(D)** La storia difendibile ha tre punti:
   - l'orizzonte del paper regge anche sulla generazione;
   - la misura additiva sul singolo token ne è un'approssimazione ragionevole, perché le interazioni sono rare, precoci e subadditive;
   - il punto debole è la lettura sul primo token, che dipende dal formato della risposta più che dall'evidenza visiva.

   Tutti i selettori «migliori» usano le annotazioni e superano persino il modello completo: sono **oracoli diagnostici**, non metodi di pruning.

---

## 2. Premesse e domande di ricerca

### 2.1 Che cosa afferma il paper (P)

**Definizione dell'informazione** (§3.2, Eq. 2–6)
- Formula: I_i(V_k) = p(y | solo V_k dopo il layer i) − p(y | H_v^i = 0).
- y è il *primo token* della risposta di riferimento.
- La misura è presa nel prefill.
- L'unità è il singolo token.
- Il controllo vuoto azzera gli stati visivi al layer i, ma conserva gli stati testuali. Quindi il testo ha già letto l'immagine nei layer 1..i.

**Information horizon**: è il layer in cui l'informazione media di tutti i token va a ~0 (§4.1, Fig. 8).

| Modello | Task | Orizzonte | Fonte |
|---|---|---|---|
| LLaVA-1.5-7B | MME | layer 16 | §4.1 |
| LLaVA-1.5-7B | TextVQA | layer 24 | §4.1, Fig. 8b |
| Qwen2.5-VL-7B | TextVQA, OCRBench | layer 27 | §4.2, Fig. 9a |
| InternVL3.5-8B | TextVQA, OCRBench | layer 34 | §14, Fig. 16 |

**Random contro i metodi esistenti**: nei layer profondi nessun metodo di pruning batte il pruning casuale («16th to 20th», §1, Fig. 1).

**Metodo proposto e numeri su TextVQA** (Tab. 2, 192 token)
- Il metodo è DivPrune nei layer bassi più pruning casuale al layer 20. Lo schedule per 192 token è 0/0,49 → 20/0,07 (Tab. 5).
- Modello completo: 58,3.
- DivPrune: 56,6.
- DivPrune+Random: 55,9.
- A 64 token: DivPrune 55,0 e DivPrune+Random 54,5.

**Metriche alternative** (§12, Fig. 13–14)
- La metrica standalone eguaglia o batte quella marginale.
- Una metrica di sequenza (probabilità media dei token di riferimento lungo la sequenza) dà risultati di pruning **peggiori** del primo token (Fig. 14 sinistra), ma conserva l'orizzonte (Fig. 14 destra).

**Interazioni e incertezza**
- Il paper non analizza quantitativamente le interazioni tra token.
- Non riporta seed, varianza né intervalli di confidenza.

### 2.2 Discrepanza tra testo e codice ufficiale (R)

- Lo script `third_party/information-horizon/scripts/v1_5/cal_info/textvqa.sh` usa `size=2`, cioè finestre 2×2: 144 unità invece di 576 token. Fonte: `experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md`.
- **(D)** Quindi la finestra 2×2 usata da E18 in poi è l'unità effettiva del codice ufficiale, non una scelta arbitraria del progetto.

### 2.3 Problema affrontato dal progetto (R)

La fonte è `RESEARCH_PLAN.md`. La misura del paper ha tre limiti:
1. è *additiva e standalone*, quindi non vede insiemi di token utili solo insieme (complementarietà);
2. legge solo il *primo token*;
3. a K>0 il vuoto non è un modello senza immagine, perché il testo ha già letto l'immagine nei primi blocchi.

### 2.4 Ipotesi e domande di ricerca (D, ricostruite dagli esperimenti)

| | Ipotesi | Domanda |
|---|---|---|
| **H0 / DR0** | La pipeline riproduce l'impostazione del paper | Lo score del modello completo e il costo di DivPrune+Random sono coerenti con la Tab. 2? |
| **H1 / DR1** | L'orizzonte del paper vale anche sulla risposta generata, non solo sulla probabilità del primo token | Lo scarto completo − vuoto e quello random − vuoto vanno a ~0 al K24? |
| **H2 / DR2** | La probabilità del primo token canonico è un indicatore valido dell'utilità visiva. Il paper (§12) implica che sia almeno pari a una metrica di sequenza | Un criterio basato sulla risposta intera sceglie patch che producono risposte migliori? Da quale componente viene il vantaggio? Regge al budget del paper e su un altro dataset? |
| **H3 / DR3** | La misura standalone non vede la complementarietà: alcuni gruppi sono utili solo insieme | Questi gruppi esistono nella risposta generata? Quanto sono frequenti? L'effetto medio è superadditivo? |
| **H4 / DR4** | Il beneficio dei gruppi svanisce prima dell'utilità dei singoli (un «orizzonte delle interazioni») | A quale layer l'interazione positiva scende sotto una soglia pratica, rispetto ai singoli? |
| **H5 / DR5** | Dopo il blocco 0 l'evidenza visiva viaggia anche nel testo, perché il prompt ha già letto l'immagine | Bloccare la lettura visiva del prompt nel blocco 0 costa più che bloccare quella della risposta? Spiega la perdita di complementarietà a K1? |

---

## 3. Tabella degli esperimenti

**Condizioni comuni a tutte le righe**
- Modello LLaVA-1.5-7B, TextVQA val con OCR nel prompt, FP16, decoding greedy fino a EOS o 128 token, score TextVQA ufficiale, salvo indicazione diversa.
- Una domanda per immagine.
- Bootstrap appaiato per immagine con 10.000 estrazioni.
- **Una sola realizzazione per esperimento**: un solo seed e una sola estrazione dei candidati. Le uniche eccezioni sono i 3 seed di Random in E2 ed E27.

**Abbreviazioni**
- **P1**: probabilità del primo token canonico.
- **M**: massa pesata delle varianti annotate, con EOS.
- **S**: score generato.
- **A**: primo token canonico.
- **B**: primi token delle due grafie (canonica e con iniziale maiuscola).
- **C**: sequenza delle due grafie con EOS.

**Categorie**
- **ESS**: essenziale;
- **SUP**: di supporto;
- **RIM**: rimovibile;
- **PRB**: problematico.

| ID | Obiettivo | Setup chiave | Metrica | Risultato (fonte) | Cat. | Motivazione |
|---|---|---|---|---|---|---|
| E1 | Smoke test della pipeline | Prime 20 domande in ordine; completo vs D+R, 3 seed | S | 41,0% vs 51,5 / 46,5 / 46,5% (`textvqa20/RESULTS.md`) | RIM | Campione ordinato e minuscolo. L'ordine dei metodi è opposto a quello di E2. Serve solo come verifica tecnica |
| **E2** | Riprodurre la baseline del paper | 200 domande, seed 20261114. Completo 576; DivPrune 284; D+R 284→38 al layer 20 (media 191,75 token), 3 seed | S, latenza | Completo 56,10, DivPrune 53,25, D+R 51,42 (range 50,60–52,40). **Ricalcolo (R):** completo − D+R = +4,68 [0,95; 8,58]; DivPrune − D+R = +1,83 [0,00; 4,03]. Nessun guadagno di latenza (`textvqa200/RESULTS.md`, righe 44–50 e 70–71) | **ESS** | Unico aggancio quantitativo alla Tab. 2 (C0) |
| T400 | Ripetibilità della baseline | 400 domande, superinsieme di E2 | S | 57,08%; 200/200 risposte condivise identiche a E2 (`textvqa400/results/2026-11-18/README.md`) | SUP | Rafforza C0. Ripetibilità deterministica, non una replica indipendente |
| E3 | Coppie deboli da sole e forti insieme | 16 coppie per domanda, K0/8/16/24/28, stesse 200 immagini di E2 | P1 | 0/16.000 eventi (`token_interactions/RESULTS.md`) | RIM | Superato da E18: immagini nuove, misura migliore, generazione |
| E4 | Quartetti senza OCR | 8 quartetti per domanda, tutti i 16 sottoinsiemi | P1 | 0 eventi a soglia (`group_interactions/RESULTS.md`) | RIM | Ridondante con E5 ed E18 |
| E5 | Taglia del gruppo vs additività (rianalisi di E4) | Taglie 1–4 negli stessi quartetti | P1 | K0: +0,44 / 0,83 / 1,22 / 1,57 pp; eccesso del quartetto −0,18 [−0,43; +0,03] (`group_interactions/analysis/README.md`) | SUP | Replica a livello di patch la subadditività di E18 |
| E6 | Criteri di selezione senza OCR | Casuale, locale, simile, diverso | P1 | K0: diversi +4,63 vs casuali +1,58; Δ +3,05; eccesso dei diversi −1,55 (`representation_groups/RESULTS.md`) | SUP | Più utilità non significa più complementarietà |
| E7 | Stesso confronto di E6 con OCR | Stessi ID di E6 | P1 | Diversi +4,29, casuali +1,38; eccesso −1,38 (`representation_groups_ocr/RESULTS.md`) | SUP | Risponde a «e con o senza OCR?», ma solo su P1 |
| E8 | Attenzione della domanda e stessa parola OCR | 3 criteri; per la stessa parola 89 immagini | P1 | Attenzione +5,79 pp; stessa parola +1,64 vs +1,54; 2 eventi su una sola immagine, entrambi sul token `▁` (`semantic_groups/RESULTS.md`) | **PRB**, escludere | Gli «eventi» misurano un artefatto di tokenizzazione su patch di padding. Utile solo come motivazione di E9 |
| E9 | Audit di tokenizzazione e padding | CPU, 200 riferimenti | Conteggi | 41/200 riferimenti iniziano con `▁`; 50,4% dei centri scelti per attenzione nel padding vs 24,5% (`semantic_groups/RESULTS.md`) | SUP | Mostra concretamente perché P1 è fragile (C2) |
| E10 | Calibrazione di P1 contro S | 40 immagini già esplorate, stratificate su `▁` | P1, S | Strato `▁`, attenzione: +28,46 pp su P1, 0,00 pp su S (`measurement_validity/RESULTS.md`) | SUP | Ottimo esempio didattico. La stratificazione è artificiale, quindi non dà frequenze |
| **E11** | Quale misura sceglie il quartetto migliore | 200 immagini nuove, protocollo congelato, 6 quartetti, K0 | S del quartetto scelto | P1 41,10 vs M 46,95: **+5,85 [2,85; 9,30]**; 13 / 187 / 0. Vuoto 31,45; oracolo 47,60; completo 64,05. Su 153/200 immagini i 6 candidati hanno lo stesso S (`measurement_confirmation/RESULTS.md`) | **ESS** | Primo test confermativo su DR2: prespecificato, coorte disgiunta, esito generato |
| E12 | Ablation delle componenti di M (post hoc su E11) | Stessi output | S | 41,10 → sequenza 43,95 → +EOS 44,95 → +maiuscola 46,80 → completo 46,95 (`measurement_confirmation/ABLATIONS.md`) | SUP | Mostra che i pesi dello scorer contano poco, il formato molto |
| E13 | Robustezza numerica di E11 | 20 casi casuali + 13 migliorati; FP16 flash/eager, FP32 | S | Casuali: differenza 0 in tutti i profili; 12/13 miglioramenti persistono in FP32 (`measurement_confirmation/STUDY_SUMMARY.md`) | SUP | Esclude un artefatto FP16 |
| E14 | Complementarietà nella generazione (pilot) | 20 immagini di E11, 6 quartetti, tutti i sottoinsiemi, 5 layer | S | 8/120 quartetti su 4 immagini, tutti a K0. Job con exit 1, export recuperato (`joint_coding/STATUS.md`) | SUP | Superato da E18 |
| E15 | Sottoinsiemi minimi dei casi di E14 | Rianalisi FP16 | Cardinalità | 6 casi bastano con una coppia, 2 serve una tripla (`joint_coding/case_followup/ORIGINAL_FINDINGS.md`) | RIM | Superato da E16 ed E19 |
| E16 | Controllo FP32 dei casi di E14 | 4 immagini | S | 8/8 persistono in FP16 eager, 7/8 in FP32 (`joint_coding/case_followup/STATUS.md`) | SUP | Robustezza numerica di casi selezionati |
| E17 | Rimozione di quartetti da contesti DivPrune | 20 immagini riusate, contesti 72/144, K0/K20, V100 | S | K20/144: 60,50 = 60,50 vs 59,33; solo 1/20 immagini ha S diversi tra i candidati (`contextual_removal/RESULTS.md`) | **PRB**, escludere | Potenza nulla: lo score quasi non varia |
| **E18** | Complementarietà, taglia e profondità con finestre 2×2 | 200 immagini nuove; 2 gruppi casuali annidati di 2/4/8 finestre; K0/1/2/4/8/16/20; 42.404 condizioni | max(J,0) su M, eccesso, S, eventi | Interazione positiva delle coppie 0,540 → 0,107 pp (K0 → K1). Con 8 finestre a K0: M +11,13, eccesso **−3,91 [−6,77; −1,44]**, S +8,80; eventi su 3 / 8 / 14 immagini su 200. Orizzonte irrisolto (`window_interactions/RESULTS.md`, `results/curves.csv`, `results/simultaneous_band.csv`) | **ESS** | Unica coorte non selezionata sull'esito per DR3 e DR4 |
| E19 | Quante finestre bastano | 15 gruppi positivi, 256 sottoinsiemi, FP16/FP32 | S | 7 immagini richiedono ≥3 finestre: minimo 3 in 4 casi, 4 in 2, 5 in 1 (`window_interactions/minimal_subsets/results/RESULTS.md`) | SUP | Risponde a «basta sempre una coppia?» |
| E20 | Minimi ai due lati del primo blocco | 22 combinazioni, 7 immagini, K0/K1 | Minimalità | 22 minime a K0, 0 a K1 (`window_interactions/first_block/results/RESULTS.md`) | SUP | Motiva DR5 |
| E21 | Maschera sulle sole finestre bersaglio | Bersaglio vs controllo traslato | M | 0/22 minimi; Δ −0,057 pp (`window_interactions/prompt_read/results/RESULTS.md`) | RIM | Nullo, superato da E22 ed E23 |
| E22 | Accesso del prompt vs della risposta (pilot) | 7 casi selezionati | S, M | Prompt bloccato: S da 42,86 a 8,57%; risposta bloccata: 7/7 sequenze invariate (`window_interactions/visual_access/results/RESULTS.md`) | SUP | Effetto gonfiato dalla selezione, come mostra E23 |
| **E23** | Replica dei percorsi di accesso | 100 immagini nuove, 5 bracci, FP32 coprimario, IC 97,5% | Perdita da prompt − perdita da risposta | M **+8,54 [4,58; 13,01]**; S +2,80 [−5,70; 11,60]. Criterio congiunto non soddisfatto. Senza le 7 immagini condivise con T400: S +0,97 [−7,63; 9,35] (`visual_access_confirmation/results/RESULTS.md`) | **ESS** | Unico test prospettico su DR5 |
| E24 | Ripristino della minimalità (pilot) | 22 gruppi, 7 immagini | Minimalità | 5/22 su 2/7 immagini, 4 sulla stessa immagine (`window_interactions/minimality_restoration/results/RESULTS.md`) | RIM | Superato da E25 |
| E25 | Replica prospettica del ripristino | 100 immagini nuove, 2 gruppi di 8 finestre | Immagini con ripristino | 1/100 [0,18%; 5,45%] (Wilson) (`window_interactions/restoration_replica/results/RESULTS.md`) | SUP | Limita C5: il meccanismo spiega raramente la perdita di complementarietà |
| E26 | Replica di E11 con il criterio semplice | 336 immagini nuove, K0, stessi 6 quartetti, run 564268 | S | C 45,71 vs A 40,12: **+5,60 [2,92; 8,42]**; 23 / 310 / 3. Completo pesato − C = +1,04 [−0,36; 2,56] (`simple_criterion/RESULTS.md`) | SUP (replica forte) | Replica confermativa di E11 senza pesi né alias |
| **E27** | Trasferimento al budget di pruning del paper | 336 immagini nuove; ranking delle 144 finestre; K0/K3 × 4/72/144 patch; 3 Random; run 566918 | S | K3/72: C 69,61 vs A 63,42: **+6,19 [3,04; 9,46]**. Random 48,66, completo 60,45, vuoto K3 42,29. Positivo in tutte e 6 le celle (`criterion_budget/results/RESULTS.md`, `summary.json`) | **ESS** | Porta C2 dal regime a 4 patch al regime del paper (72 patch a K3) e confronta con Random |
| E28 | Componenti a K0 (post hoc su E26) | Stessi output | S | Primo token con due grafie 45,30 vs C 45,71: +0,42 [−1,43; 2,26]; sequenza senza grafie 41,64 (`simple_criterion/components/summary.json`) | SUP | A K0 quasi tutto il guadagno viene dalla grafia, non dalla sequenza |
| E29 | Grafia del primo token a K3/72 | 384 immagini nuove; A, B, C; run 568363 | S | **Primario B − A = +1,12 [−1,43; 3,78], non confermato.** Secondario C − B = +4,14 [2,14; 6,30] (`first_token_case/results/RESULTS.md`) | SUP, da leggere con E32 | A K3 la grafia da sola non basta. Il secondario non si replica in E32 |
| E30 | OCR e vantaggio della sequenza | Stesse 384 immagini di E29, senza riga OCR; run 568420 | S | Interazione −1,04 [−4,19; +2,03]; C − B senza OCR +3,10 [0,78; 5,52] (`criterion_ocr/results/RESULTS.md`) | RIM (riserva) | Inconclusivo, e poggia sul contrasto C − B che non si replica |
| E31 | Predire il danno da pruning | CPU, retrospettivo, 216 / 120 immagini | S | −0,46 [−2,49; +2,22] (`pruning_risk/summary.json`) | RIM | Esplorativo, nullo, scollegato dalle conclusioni |
| **E32** | Profondità del vantaggio della sequenza e orizzonte nella generazione | 400 immagini nuove; K3/12/20/24; B, C, Random ×3, vuoto, completo; 24 controlli storici superati; run 642347 | S | Primario (C−B)K24 − (C−B)K3 = −0,20 [−2,23; 1,80]. **C − B a K3 = +0,40 [−1,57; 2,45].** Completo − vuoto: 17,65 / 9,20 / 3,28 / **0,72 [−0,77; 2,20]**. Random − vuoto: +5,91 / 2,63 / 0,51 / −0,53 (`criterion_depth/results/RESULTS.md`, `summary.json`) | **ESS** | Unica misura dell'orizzonte sullo score generato (C1). Smentisce la stima di E29 (C2b) |
| E33 | Trasferimento a VQAv2 | 50 immagini pilota + 400 di conferma, K3/72, senza OCR; run 643284 | Accuratezza VQAv2 | C − B = **+1,82 [0,47; 3,30]**; 11 / 387 / 2. B 79,75, C 81,58, Random 65,38, completo 77,67 (`vqav2/results/main/RESULTS.md`) | SUP | Generalizza C2 fuori da TextVQA |
| E34 | Cifra ed EOS su VQAv2 (post hoc) | 36 risposte a una cifra di E33; run 658620 | Accuratezza | Solo `▁` 57,78 → `▁` + cifra 71,94 (+14,17 [1,11; 27,50]) → +EOS 71,94 (0,00) (`vqav2/digit_prefix/results/RESULTS.md`) | SUP | Spiega il vantaggio di E33: il primo token è il marcatore `▁`, non l'informazione |
| WG | Criteri di gruppo per finestre | 204 esempi con S = 1 in T400; K0–8; avvio da finestre ad alto guadagno P1 | P1, log-probabilità | K0, taglia 8: eccesso ≈ −0,53, IC sotto 0; con contesto top-4, eccesso ≈ 0 (`window_groups/results/2026-11-20/README.md`) | **PRB**, correggere | Coorte condizionata al successo del modello completo, lettura su P1 con effetto tetto, `group_metrics.csv` non tracciato |

---

## 4. Collegamento tra conclusioni e prove

| Conclusione | Esperimenti (ess. / supp.) | Forza | Perché |
|---|---|---|---|
| **C0.** La pipeline riproduce l'impostazione TextVQA del paper entro l'errore campionario. Non riproduce con precisione il costo di D+R né l'efficienza | **E2** / T400, E1 | **Moderata** | Vedi la tabella sotto |
| **C1.** L'orizzonte vale anche sulla risposta generata. Verso K20–K24 togliere tutti i token visivi, o tenerne 72 a caso, costa ~0 pp | **E32** / E18, E11 | Profilo **forte**; soglia prespecificata **non raggiunta di poco** | **(R)** Completo − vuoto: 17,65 → 9,20 → 3,28 → 0,72 pp (K3 → K24), con IC che a K24 include 0. Random − vuoto a K20: +0,51 [−0,68; 1,69]; a K24: −0,53. Questo è coerente con l'orizzonte ~L24 (P, Fig. 8b) e con la competitività di Random in profondità (P, §1). **Ma** il margine fissato prima («estremo superiore < 2 pp») fallisce di 0,20 pp (estremo 2,20). **(D)** L'intervento è diverso da quello del paper (score generato vs P1), quindi la coerenza è qualitativa |
| **C2a.** P1 canonico (il readout del paper) è un indicatore fragile dell'utilità. Selettori basati sulla risposta scelgono patch che producono risposte migliori, anche al budget del paper | **E11, E27** / E26, E33, E9, E10, E12, E13 | **Forte** (come confronto tra oracoli) | Quattro confronti prespecificati su coorti disgiunte, tutti con limite inferiore > 0: +5,85 (E11), +5,60 (E26), +6,19 a K3/72 (E27), +1,82 su VQAv2 (E33). Il vantaggio è positivo in tutte e 6 le celle budget × layer di E27. **(P vs R)** Il paper (§12, Fig. 14 sinistra) trova il primo token *migliore* di una metrica di sequenza. Le definizioni però differiscono: il paper usa la probabilità media lungo la sequenza generata e il token singolo; noi la massa congiunta del riferimento con EOS e le finestre 2×2. **Non è una contraddizione diretta, ma la direzione è opposta** |
| **C2b.** Il vantaggio viene soprattutto dalla tokenizzazione (grafia, marcatore `▁`, cifra), non dal modellare l'intera sequenza | E28, E29, **E32**, E34 / E12 | **Moderata** sul ruolo della grafia a K0; **debole e contestata** sul contributo della sequenza oltre la grafia | A K0, la grafia sul solo primo token dà 45,30 vs 45,71 della sequenza (E28, post hoc). A K3/72 la grafia da sola dà +1,12, non confermato (E29). Il passo successivo, C − B, vale **+4,14 [2,14; 6,30] in E29 e +0,40 [−1,57; 2,45] in E32**: stesso codice (24 controlli di identità superati), coorti disgiunte. **Ricalcolo (R):** differenza 3,74 pp, z = 2,52, p = 0,012; stima combinata a effetti fissi +2,24 ± 1,45 pp. Su VQAv2 il guadagno sta tutto nel passare da `▁` a `▁` + cifra; EOS non cambia nulla (E34, n = 36, post hoc) |
| **C3.** Nella generazione la complementarietà esiste, ma è rara e precoce. In media i gruppi sono subadditivi | **E18** / E5, E6, E7, E19, E14, E16, WG | Subadditività **forte**; esistenza **moderata**; frequenza **debole** | Subadditività coerente su unità, metriche e coorti: patch su P1 (E5, −0,18), finestre su M (E18, −3,91 con IC sotto 0), criteri (E6 ed E7, eccesso negativo). Esistenza: 14/200 immagini con 8 finestre (E18), robuste in FP32 (E19, E16). Il caso 37329, «AirPort» → «AirPort Extreme», è in `window_interactions/RESULTS.md`. La frequenza dipende da quanti gruppi si cercano: solo 2 gruppi casuali per immagine |
| **C4.** Utilità ed effetti di gruppo crollano dopo il blocco 0. Un orizzonte delle interazioni distinto non è identificato | **E18** / E3–E7, E14 | Declino **forte**; orizzonte distinto **non testabile con questo disegno** | Interazione positiva 0,540 → 0,107 pp (K0 → K1), ≈0,04 a K16–K20. Guadagno dei singoli 2,14 → 0,77 → 0,06. **(D)** La regola richiedeva un limite inferiore > 1 pp, ma la media massima osservata è 0,54 pp: il test non poteva riuscire (vedi §5) |
| **C5.** Nel blocco 0 il prompt «copia» evidenza visiva. Sulla massa l'effetto è solido, sullo score incerto, e spiega raramente la perdita di complementarietà | **E23** / E20, E22, E25 | **Moderata** sulla massa; **debole** sullo score e sul meccanismo | M +8,54 con IC 97,5% sopra 0; S +2,80 con IC che include 0 (criterio fallito). Il pilot E22 (42,86 → 8,57) era gonfiato dalla selezione. Ripristino della minimalità in 1/100 immagini (E25). **(D)** Questo spiega perché a K≥1 il «vuoto» del paper (Eq. 5) contiene già informazione visiva |
| C6. Togliere la riga OCR non cambia in modo misurabile il vantaggio della sequenza | E30 | **Debole** | Interazione −1,04 [−4,19; 2,03]: inconclusiva. Poggia sul contrasto C − B di E29, che non si replica |
| C7. Né un predittore del danno né la latenza danno un beneficio pratico | E31, E2 | **Debole**, nullo | Esplorativo e retrospettivo (E31). Latenza misurata su un solo run breve (E2) |

### Confronto quantitativo paper / repository (C0 e altre discrepanze)

| Grandezza | Paper | Repository | Scarto e giudizio |
|---|---|---|---|
| Modello completo, TextVQA | 58,3 (Tab. 2, val completa) | 56,10 (E2, n = 200); 57,08 (T400, n = 400); 64,05 (E11, n = 200); 60,45 (E27, n = 336); 62,00 (E32, n = 400) | Tra −2,2 e +5,8 pp. **(D)** Le coorti hanno criteri di campionamento diversi (riferimento canonico non vuoto, domanda con ID minimo). La dispersione tra coorti (~8 pp) è maggiore di quella attesa: ±5–7 pp al 95% per n = 200–400 |
| D+R a ~192 token | 55,9 (schedule 0/0,49 → 20/0,07, Tab. 5) | 51,42 (284 → 38, media 191,75) | −4,48 pp |
| Perdita di D+R rispetto al completo | 2,4 pp | 4,68 [0,95; 8,58] (mio ricalcolo) | Il valore del paper cade nell'IC: compatibile ma impreciso |
| DivPrune da solo | 56,6 a 192 token (0/0,33) | 53,25 a **284** token | **Non confrontabili**: il braccio della repository è solo il primo stadio di D+R |
| Latenza | 272,4 → 183,6 ms per DART+Random a 192 (Tab. 3, A6000) | Nessun guadagno; D+R da −0,1% a +1,1% (`textvqa200/RESULTS.md`, righe 70–71) | Non riprodotto. Metodo (DART vs DivPrune) e hardware diversi: confronto non equo |
| Orizzonte TextVQA | ~L24 (§4.1, Fig. 8b) | Completo − vuoto 0,72 pp a K24 (E32) | **Concorde** qualitativamente |
| Primo token vs sequenza | Primo token migliore (§12, Fig. 14) | Sequenza ≥ primo token: +6,19 vs A a K3/72 (E27); +0,40 o +4,14 vs B (E32, E29) | **Discordante in direzione**, con definizioni diverse |
| Unità di misura | Token singolo (Eq. 2) | Il codice ufficiale usa finestre 2×2 (`UPSTREAM_METRIC_AUDIT.md`) | Discrepanza interna al paper |

---

## 5. Difendibilità

### 5.1 Equità dei confronti (sugli esperimenti essenziali)

- **E11, E26, E27, E32, E33.** I due selettori sono appaiati su immagine, prompt, candidati, budget, posizioni, scorer e decoding.
  - **Non sono appaiati sul costo.** C richiede passaggi teacher-forced per ogni finestra e ogni grafia (E11 registra 46.760 passaggi sulle varianti, `measurement_confirmation/RESULTS.md`). B usa un solo prefill.
  - **Entrambi usano la risposta annotata.**
- **Il punto più delicato: gli oracoli superano il modello completo.** **(R)**
  - E27 a K3/72: C 69,61 e A 63,42 contro un completo di 60,45.
  - E32 a K3: B 65,92 contro 62,00.
  - VQAv2: C 81,58 contro 77,67.
  - **(D)** Scegliere le patch sapendo la risposta inietta informazione sulla risposta: è leakage voluto. I numeri sono limiti superiori di un *diagnostico*, non le prestazioni di un metodo. Bisogna dirlo per primi.
- **E2.** I budget del braccio DivPrune non coincidono con la Tab. 2. Il confronto D+R contro completo è equo; quello DivPrune contro D+R no, perché i budget sono diversi.
- **E18.** Le taglie sono annidate: un gruppo più grande ha anche più budget. Il confronto valido è l'eccesso rispetto ai singoli, a taglia fissa.
- **E23.** I bracci condividono immagini e ID. Il controllo di coerenza «entrambi bloccati = rimozione fisica» è riuscito in 100/100 casi in FP32.

### 5.2 Varianza e significatività

- **Una sola realizzazione per esperimento.** I bootstrap per immagine non coprono la variabilità dovuta ad altri candidati, altri seed o un altro checkpoint. FP16 contro FP32 è un controllo numerico, non una replica.
- **Gli effetti nascono da poche immagini.**
  - E11: 13 immagini migliorano, 0 peggiorano; su 153/200 i 6 candidati hanno lo stesso S.
  - E27: 33 / 293 / 10.
  - E33: 11 / 387 / 2.
  - **(D)** Lo score TextVQA è discreto, quindi l'effetto è concentrato, non diffuso. Conviene mostrare sempre i conteggi.
- **Eterogeneità tra coorti.** C − B a K3/72 vale +4,14 in E29 e +0,40 in E32 (p ≈ 0,012, mio calcolo). Il primo valore era secondario e descrittivo. **(D)** È plausibile una sovrastima da *winner's curse*. La stima combinata (+2,2 ± 1,5 pp) è quella da citare.
- **Confronti multipli.** Prima dei dati sono stati fissati solo i contrasti primari: E11, E23 (con correzione di Bonferroni), E26, E27, E29, E30, E32, E33. Tutti gli altri IC sono puntuali ed esplorativi. E3–E10 riusano in modo adattivo le stesse 200 domande di E2.

### 5.3 Adeguatezza delle metriche

- **Lo score generato** è il criterio giusto per «utilità», ma è discreto: 0, 0,3, 0,6, 0,9, 1.
- **Massa M e P1** sono continue ma dipendono dalla scala. Eccesso e interazioni cambiano segno passando da probabilità a log-probabilità (`joint_coding/case_followup/ORIGINAL_FINDINGS.md`). Non si può parlare di «sinergia informativa» in senso PID.
- **Per l'orizzonte**, «completo − vuoto» sullo score è il diretto corrispettivo comportamentale della definizione del paper (§4.1: «remove all visual tokens without affecting performance»).

### 5.4 Leakage e overfitting sul test set

- **Coorti disgiunte e documentate.**
  - E26 esclude 980 immagini pregresse.
  - E29 ne esclude 1.652.
  - E32 ne esclude 2.036.
  - Sovrapposizioni residue già note: T400 condivide 9, 11 e 7 immagini con le coorti di E11, E18 ed E23; il controllo post hoc di E23 è sulle 93 restanti.
- **Il rischio vero è la selezione adattiva delle domande.** E28, E29, E30, E33 ed E34 sono stati progettati dopo aver visto i risultati precedenti. Quelli prospettici (E29, E30, E33) usano però coorti nuove o protocolli congelati prima del braccio nuovo.
- **E34 è post hoc su un sottogruppo scelto dopo E33.** Va presentato come spiegazione, non come prova.

### 5.5 Ablation mancanti e limiti di generalizzazione

- **Un solo modello (LLaVA-1.5-7B).** Il paper mostra orizzonti diversi per Qwen2.5-VL e InternVL (§4.2, §14).
- **Un solo decoding** (greedy) e OCR nel prompt (salvo E30 ed E33).
- **Manca un selettore senza annotazioni.** Senza di esso nessuna conclusione si traduce in un metodo di pruning.
- **Manca la metrica di sequenza esatta del paper (Fig. 14).** Per questo la discordanza con il §12 resta indiretta.
- **Manca la val TextVQA completa** per chiudere C0.
- **La rilevanza pratica della complementarietà non è dimostrata.** In regime realistico, E17 non ha potenza e in WG l'eccesso con il contesto top-4 è ≈0.

### 5.6 Punti deboli da dichiarare prima della commissione

1. **Il test dell'orizzonte delle interazioni (E18) non poteva riuscire. (D, verificabile)**
   - La regola chiedeva un limite inferiore dell'interazione positiva sopra 1 pp.
   - La media massima osservata è 0,540 pp (K0) e la semiampiezza della banda è ~0,56 pp (`results/simultaneous_band.csv`).
   - Quindi «irrisolto» significa «sotto il margine pratico a ogni layer», non «potenza insufficiente».
2. **Gli oracoli usano le risposte e battono il modello completo** (5.1).
3. **Il vantaggio della sequenza oltre la grafia non si replica** (5.2).
4. **L'orizzonte di E32 manca il margine prespecificato di 0,20 pp.**

### 5.7 Domande previste e risposte

| Domanda | Risposta (con fonte) |
|---|---|
| «Avete riprodotto il paper?» | L'impostazione sì: offset 35, schedule 576 → 284 → 38 al layer 20, unità 2×2 del codice ufficiale. Il modello completo è a −2,2 pp su 200 domande, compatibile. La perdita di D+R è 4,68 [0,95; 8,58] contro 2,4: compatibile ma imprecisa. La latenza non è riprodotta (E2, T400) |
| «L'orizzonte del paper regge?» | Sì, anche sullo score generato. Completo − vuoto a K24 vale 0,72 pp, e Random equivale al vuoto da K20 (E32). L'estremo superiore (2,20) supera di poco il margine di 2 pp |
| «Il +6 pp non è circolare, se il selettore conosce la risposta?» | Sì, è voluto: confrontiamo due oracoli che conoscono la stessa risposta e cambiano solo il modo di leggerla. Lo dimostra il fatto che entrambi battono il modello completo (E27). La conclusione riguarda la misura del paper, non un metodo |
| «Allora è meglio la sequenza o il primo token?» | Dipende dal regime. A K0 basta il primo token con le due grafie (E28). A K3/72 la grafia da sola non basta (E29). Il guadagno della sequenza oltre la grafia è +4,14 o +0,40 nelle due coorti, combinato ~+2 pp: incerto. Il nucleo robusto è che il primo token *canonico* è fragile per ragioni di tokenizzazione (E9, E10, E34) |
| «Il paper dice il contrario (Fig. 14).» | Le metriche sono diverse: la loro è la probabilità media lungo la sequenza generata, la nostra la massa del riferimento con EOS. Diverse anche l'unità e il budget. Non abbiamo replicato la loro metrica: è un limite dichiarato |
| «Sono solo 13 o 33 immagini.» | Sì: lo score è discreto e i candidati spesso pareggiano. I confronti sono appaiati, i peggioramenti rari (0, 3, 10) e 12/13 casi reggono in FP32 (E13) |
| «La complementarietà non è un artefatto FP16?» | No: 7/8 casi reggono in FP32 (E16) e i minimi di E19 sono concordi tra FP16 e FP32 |
| «Perché dite subadditivo, se i gruppi migliorano la risposta?» | Sono due grandezze diverse. La massa media cresce meno della somma dei singoli (−3,91 pp). La risposta però cambia a soglia, e a volte la soglia si supera solo combinando più evidenze (14/200 immagini) |
| «Perché presentare E23, se il criterio è fallito?» | Era un criterio congiunto. Sulla massa l'effetto è solido, sullo score no. Serve anche a mostrare quanto il pilot selezionato (E22) sovrastimasse l'effetto |

---

## 6. Esperimenti proposti

Ordinati per rapporto impatto/costo.

| # | Ipotesi | Setup minimo | Metrica | Esito atteso | Effetto sulle conclusioni | Costo |
|---|---|---|---|---|---|---|
| 1 | Il vantaggio C − B a K3/72 è ~2 pp, non 4 | Terza coorte disgiunta, solo K3/72, B e C, protocollo congelato; n ≈ 800 (semiampiezza ~1,5 pp con SD 0,21) | S appaiato | IC che esclude o include 0 in modo netto | Risolve l'eterogeneità di C2b | Basso: un solo layer, nessun Random |
| 2 | Lo scarto rispetto alla Tab. 2 è campionario | Val TextVQA completa (5.000 domande): completo, DivPrune a 192 (0/0,33), D+R 0/0,49 → 20/0,07 con 3 seed | S, differenze appaiate | Completo ≈ 58,3; perdita di D+R ≈ 2,4 | C0 da moderata a forte | Basso: ~65 min stimati in `textvqa200/RESULTS.md` |
| 3 | Un selettore **senza annotazioni** conserva parte del vantaggio | Come E27, ma il riferimento è la risposta greedy del modello completo (self-reference); bracci A, C, Random, DivPrune; latenza inclusa la selezione | S, ms/risposta | Sopra Random e sotto gli oracoli | Prima evidenza applicativa; elimina l'obiezione del leakage | Medio |
| 4 | La discordanza con il §12 dipende dalla definizione | Implementare la metrica di sequenza della Fig. 14 (media sulla sequenza generata) accanto ad A e C, a K3/72, stessa coorte | S appaiato | Ordinamento A vs metrica del paper vs C | Trasforma la discordanza indiretta in un confronto diretto | Medio |
| 5 | Esiste un orizzonte delle interazioni con un margine tarato | Rianalisi CPU di E18 con margine relativo (frazione dell'effetto a K0), dichiarata esplorativa; poi conferma su una coorte nuova | Interazione e guadagno per layer | Transizione K0 → K1 per entrambe le curve | Rende C4 testabile | Basso, poi medio |
| 6 | Il profilo dipende dal modello | Nucleo di E27 + E32 su Qwen2.5-VL-7B, con profondità normalizzata | S per layer | Orizzonte più tardivo (cfr. P, §4.2: L27) | Generalizza C1 e C2 | Alto |

---

## 7. Narrazione: tre percorsi da 3–4 esperimenti

Ogni percorso va da un'ipotesi (§2.4) a una conclusione (§4) e usa solo esperimenti ESS o SUP solidi. I tempi indicativi totalizzano ~9 minuti, più 1 minuto di introduzione al paper.

### Percorso A: «Il primo token non è la risposta»

**Ipotesi di partenza**: H2. Il readout del paper (P1 canonico) misura l'utilità visiva, e il paper (§12) lo considera almeno pari alla sequenza.

| Passo | Esperimento | Messaggio |
|---|---|---|
| 1 | **E10** (+ E9 in una riga) | Caso motivante: +28,46 pp su P1 e 0,00 pp di score; 41/200 riferimenti iniziano con `▁`. Il primo token può essere un marcatore vuoto |
| 2 | **E11** (replica E26 in una riga) | Test prespecificato: +5,85 [2,85; 9,30], replicato con +5,60 [2,92; 8,42] su 336 immagini nuove |
| 3 | **E27** | Al budget del paper (K3/72) il vantaggio resta (+6,19) e tutti i selettori battono Random di ~15–21 pp. *Ma battono anche il modello completo* → oracoli |
| 4 | **E29 + E32** | Scomposizione onesta: la grafia da sola non basta a K3 (+1,12, n.s.). Il passo sequenza + EOS vale +4,14 in una coorte e +0,40 nell'altra |

**Discussione**: C2a forte, C2b debole. Il readout del paper è fragile per ragioni di tokenizzazione. Il messaggio da portare a casa è «misurate l'informazione sulla risposta normalizzata», non «usate la sequenza». Su VQAv2, E33 ed E34 vanno in riserva: lì il guadagno è il passaggio `▁` → cifra.
**Punto di forza**: è il percorso con più test prespecificati su coorti nuove.
**Rischio**: la domanda sulla circolarità degli oracoli.

### Percorso B: «L'orizzonte, verificato sulla risposta generata» (consigliato come asse dell'orale)

**Ipotesi di partenza**: H0 → H1 → H5, cioè il claim centrale del paper.

| Passo | Esperimento | Messaggio |
|---|---|---|
| 1 | **E2** (+ T400) | Riproduzione: completo 56,10 vs 58,3; perdita di D+R 4,68 [0,95; 8,58] vs 2,4; latenza non riprodotta |
| 2 | **E32** | Orizzonte sullo score: completo − vuoto 17,65 → 9,20 → 3,28 → 0,72 pp; Random ≈ vuoto da K20 → competitività di Random in profondità confermata |
| 3 | **E18** | Anche singoli e interazioni tra finestre seguono il profilo, ma crollano molto prima (K0 → K1). Nessun orizzonte distinto delle interazioni |
| 4 | **E23** | Perché il crollo è così precoce: dopo il blocco 0 il prompt contiene già evidenza visiva (M +8,54; S +2,80 n.s.). Il «vuoto» dell'Eq. 5 non è un modello cieco |

**Discussione**: C0 moderata, C1 forte nel profilo, C4 e C5 moderate. Il paper regge sul piano comportamentale. Il contributo del progetto è mostrare che, dopo il primo blocco, «informazione del token» e «informazione già nel testo» si confondono.
**Punto di forza**: è legato direttamente alla tesi del paper ed è facile da seguire.
**Rischio**: il margine di 2 pp mancato a K24, da dichiarare.

### Percorso C: «I token visivi lavorano insieme?»

**Ipotesi di partenza**: H3 → H4, cioè l'ipotesi principale del progetto (la misura standalone ignora la complementarietà).

| Passo | Esperimento | Messaggio |
|---|---|---|
| 1 | **E5** | A livello di patch il guadagno cresce con la taglia, ma meno che additivamente (quartetto −0,18 [−0,43; +0,03]) |
| 2 | **E18** | Con le finestre del codice ufficiale: 14/200 immagini con complementarietà generata («AirPort» → «AirPort Extreme»), ma eccesso medio −3,91 [−6,77; −1,44] e crollo dopo K0 |
| 3 | **E19** | I casi sono reali: robusti in FP32, e in 7 immagini servono ≥3 finestre |
| 4 | **E25** | Il meccanismo del blocco 0 spiega raramente la perdita di complementarietà a K1: 1/100 [0,18%; 5,45%] |

**Discussione**: C3 (subadditività forte, esistenza moderata) e C4. La misura additiva del paper è un'approssimazione difendibile: le interazioni esistono solo a K0 e sono rare. **(D)** Il paper esce rafforzato, non smentito.
**Punto di forza**: è il contributo più originale.
**Rischio**: regime estremo (8–32 patch su 576) e test dell'orizzonte non superabile per costruzione.

**Raccomandazione (D).** Usare il percorso **B** come asse dell'orale, perché aggancia direttamente la tesi del paper. Del percorso A basta inserire E11 ed E27 come «secondo risultato». Il percorso C resta per le domande, salvo la slide di E18, che B già usa.

---

## 8. Assunzioni e lacune

- **Paper.** L'ho letto dall'HTML di arXiv v2 (09/03/2026), testo completo comprese le §§7–14. Le figure (1, 5, 8, 9, 13, 14, 16) sono note solo da didascalie e testo. Nel paper ho notato tre incoerenze interne:
  - orizzonte MME «16» (§4.1) contro «15» (§4.2);
  - VTW a layer 21 nel testo e a layer 26 in Tab. 5;
  - latenza CUDA «73,0%» nell'introduzione contro −63% in Tab. 3.
- **Numero di campioni del paper.** Non è indicato per le curve TextVQA di LLaVA (Fig. 6, 8). Il paper usa 200 campioni MME per la Fig. 5.
- **Dati grezzi.** `artifacts/` non è nella repository. Ho ricalcolato solo:
  - gli IC di E2;
  - il test di eterogeneità E29 vs E32. Ho assunto indipendenza tra le coorti: la sovrapposizione di immagini verificata è 0.
- **Esperimenti verificati a campione.** Per E3–E10, E12–E17, E19–E25 e WG mi sono basato su `RESULTS.md` e `STATUS.md`, controllando a campione i numeri citati.
- **Run anomale.**
  - Probe 535821 fermato su una discrepanza FP16.
  - Job 541535 di E14 terminato con exit 1, export recuperato.
  - E18: 2 generazioni troncate (domanda 38180).
  - Probe di E17 fermato su V100.
  - Run da 500 immagini di E11 cancellata in coda; si è usato il fallback a 200 deciso prima dei risultati.
- **Seed.** Un solo seed per tutti gli studi d'intervento. Seed multipli esistono solo per le maschere Random (E2, E27, E32, E33).
- **Score del modello completo in E26.** Non è riportato in `simple_criterion/RESULTS.md`.
- **Riferimento VQAv2.** Non ho un riferimento VQAv2 nel paper: la Tab. 2 non include VQAv2. L'unico confronto possibile è esterno: LLaVA-1.5 riporta 78,5 su test-dev, mentre noi misuriamo 77,67 su val con una domanda per immagine. Il confronto è indicativo.
- **Discrepanza non documentata.** La discrepanza C − B tra E29 ed E32 non è segnalata né in `EXPERIMENTS_SUMMARY.md` né nei `RESULTS.md`. Va aggiunta prima dell'orale.
- **WG.** `group_metrics.csv` (153 MB) non è tracciato. Gli IC di WG non sono verificati.
