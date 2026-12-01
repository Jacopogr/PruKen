# PruKen — Analisi critica degli esperimenti e storia per l'orale (≤ 10 min)

Redatta il 27/11/2026. Fonti: paper arXiv 2512.07580v2 (HTML) e repository a commit `d5d12be`.

**Etichette.** **(P)** = afferma il paper · **(R)** = mostrano i nostri file · **(D)** = mia deduzione.
**Numerazione.** E1–E34 = righe di [EXPERIMENTS_SUMMARY.md](EXPERIMENTS_SUMMARY.md). In più:
- E35 = selettore appreso, [experiments/learned_selector](experiments/learned_selector/results/summary.json);
- E36 = scambio di maschere, [mask_swap](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/learned_selector/mask_swap/results/summary.json);
- E37 = coppie complementari VQAv2, [complementary_pairs](experiments/vqav2/complementary_pairs/results/summary.json);
- WG = [window_groups](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/window_groups/results/2026-11-20/README.md);
- T400 = [textvqa400](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/textvqa400/results/2026-11-18/full/summary.json).

**Cosa ho ricalcolato io (CPU, dai CSV/JSON archiviati):**
- IC appaiati di E2 da `textvqa200/results/2026-11-15/*/per_example.json`;
- eterogeneità E29 vs E32 e stima combinata, da `first_token_case/results/per_image.csv` e `criterion_depth/results/per_image.csv`;
- quota del vantaggio E33 dovuta ai 36 casi a una cifra, da `vqav2/results/main/per_image.csv` ed E34;
- conteggi degli eventi di E18, da `window_interactions/results/curves.csv`.

Tutti gli altri numeri vengono dai `RESULTS.md`/`summary.json` citati. Non ho rieseguito inferenza.

---

## 1. Sintesi in 5 righe

1. **(P)** Il paper misura l'informazione di un token visivo come guadagno di probabilità del **primo token** della risposta corretta, con quel token tenuto da solo contro nessun token visivo (§3.2, Eq. 6). Su TextVQA questa informazione si azzera verso il layer 24 di LLaVA‑1.5‑7B (§4.1, Fig. 8b). Oltre quel layer il pruning casuale vale quanto quello strutturato (Tab. 2, Tab. 5: DivPrune+Random al layer 20).
2. **(R)** Sulla risposta generata l'orizzonte si riproduce qualitativamente. Togliere tutti i token visivi costa **17,65 pp** a K3, **3,28 pp** a K20 e **0,72 pp [−0,77; 2,20]** a K24 (E32). Su VQAv2 il modello risolve 0/80 coppie complementari a K0 e 54/80 a K24, come il modello completo (E37). L'equivalenza a K24 resta però non dimostrata.
3. **(R)** Scegliendo le patch con la massa della risposta (sequenza + EOS + iniziale maiuscola) invece del primo token canonico, lo score generato migliora: **+6,19 pp** a K3/72, cioè al budget del paper (E27), e **+1,83 pp** su VQAv2 (E33).
4. **(R)** La causa però non è una sola, e cambia con regime e coorte. A K0 il vantaggio viene quasi tutto dall'ammettere la maiuscola (E28). A K3/72 la sequenza aggiunge **+4,14 pp** in una coorte (E29) e **+0,40 pp** in un'altra (E32); la differenza tra le due coorti dà p≈0,012. Su VQAv2 il 9% dei casi (risposte a una cifra) produce circa il 70% dell'effetto (E34).
5. **(R+D)** Tutti questi selettori usano le annotazioni (superano persino il modello completo), quindi sono **oracoli diagnostici, non metodi di pruning**. L'unico selettore senza annotazioni (E35) imita male i suoi insegnanti (ρ≈0,13), quindi non dice nulla sulla metrica. L'ipotesi iniziale di cooperazione superadditiva tra token non regge in media: i gruppi sono subadditivi e gli eventi complementari sono rari e precoci (E5, E18).

---

## 2. Premesse e domande di ricerca

### 2.1 Problema
I metodi di pruning dei token visivi (DivPrune, FastV, DART…) scelgono quali token tenere. **(P)** Il paper osserva che negli strati profondi nessun metodo batte il pruning casuale (Intro e Fig. 1: layer 16–20; §4.1 e Fig. 5: dal layer 14 su MME). Lo spiega con un "orizzonte informativo": oltre un certo layer i token visivi non contribuiscono più (§4.1, Fig. 8; §4.2, Fig. 9: layer 15 per i task di conoscenza, 24 per TextVQA). Su questa base propone un ibrido: pruning strutturato all'inizio, casuale al layer 20 (§7, Tab. 5). La misura di informazione (Eq. 4–6) è la probabilità del **primo token** della risposta di riferimento. L'unità di analisi è il singolo token, anche se lo script upstream `scripts/v1_5/cal_info/textvqa.sh` usa finestre 2×2 (vedi [RESEARCH_PLAN.md](RESEARCH_PLAN.md) e [UPSTREAM_METRIC_AUDIT.md](experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md)).

### 2.2 Ipotesi
| | Ipotesi | Origine |
|---|---|---|
| H0 | L'utilità residua dei token visivi decade con la profondità fino a un orizzonte (~24 su TextVQA). Oltre l'orizzonte Random ≈ rimozione totale ≈ metodi strutturati. | (P) §4.1, Fig. 8b; Tab. 2 |
| H1 | Gruppi di token individualmente poco utili possono avere utilità congiunta superadditiva, che persiste più a fondo dei singoli. | Progetto, [RESEARCH_PLAN.md](RESEARCH_PLAN.md) §"Hypotheses" |
| H2 | La probabilità del primo token canonico non è una misura valida dell'utilità per la risposta. Premia formato e tokenizzazione (marcatore `▁` = ID 29871, maiuscole) più del contenuto. Scegliere patch con essa produce risposte peggiori di un criterio sull'intera risposta. | Progetto, nata da E9–E10 ([PROJECT_REVIEW](PROJECT_REVIEW_2026-11-16.md) §1) |
| H3 | Il vantaggio del criterio di sequenza si attenua con la profondità, insieme all'orizzonte. | Progetto, [criterion_depth/PROTOCOL.md](experiments/criterion_depth/PROTOCOL.md) |

### 2.3 Domande di ricerca
- **RQ1** — L'orizzonte del paper (definito sul primo token) vale anche sulla **risposta generata** e su un secondo dataset?
- **RQ2** — Il primo token misura l'utilità per la risposta? La scelta della metrica cambia lo score quando si potano patch al budget del paper (K3, 72 patch)?
- **RQ3** — Quale componente del criterio di sequenza (grafia, contenuto dopo il prefisso, EOS) produce il vantaggio?
- **RQ4** — I token visivi interagiscono in modo superadditivo, e fino a che profondità?
- **RQ5** (pratica) — Un selettore senza annotazioni beneficia della supervisione di sequenza?

---

## 3. Tabella degli esperimenti

Legenda categorie: **ESS** essenziale · **SUP** di supporto · **RIM** rimovibile · **PRB** problematico.
"Oracolo" = il selettore usa la risposta annotata. pp = punti percentuali. IC = intervallo bootstrap appaiato per immagine al 95%, salvo indicazione diversa.

| ID | Obiettivo | Setup chiave | Metrica | Risultato (fonte) | Cat. | Motivazione |
|---|---|---|---|---|---|---|
| E1 | Smoke test della pipeline | 20 domande TextVQA (prime righe ufficiali), full vs DivPrune+Random, 3 seed | Score TextVQA | Full 41,0%; D+R 51,5/46,5/46,5% ([textvqa20/RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/textvqa20/RESULTS.md)) | RIM | Solo infrastruttura. n=20 e righe non casuali: nessuna conclusione. |
| E2 | Riprodurre la baseline del paper | 200 domande casuali (seed 20261114), OCR. Full 576; DivPrune 284 per tutti i layer; D+R 284→38 al layer 20, 3 seed | Score TextVQA | Full **56,10**, DivPrune 53,25, D+R **51,42** (media 3 seed). Full−D+R **+4,68 [0,95; 8,65]**; DivPrune−D+R +1,83 [0,00; 4,00] (mio ricalcolo; [RESULTS.md](experiments/textvqa200/RESULTS.md)) | **ESS** (con riserve) | Unico aggancio numerico al paper (vedi §4, C10). Riserve: DivPrune a 284 ≠ budget D+R; n=200; manca DivPrune+VTW. |
| T400 | Esempi con score 1 per WG | 400 domande (superset di E2), solo full | Score | Full 57,08% ([summary.json](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/textvqa400/results/2026-11-18/full/summary.json)) | RIM | Infrastruttura. Utile solo come secondo punto per lo score del full. |
| E3 | Coppie superadditive (primo token) | 200 img, 16 coppie/img, layer 0–28, OCR | Δp primo token | 0/16.000 osservazioni passano le soglie ([token_interactions/RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/token_interactions/RESULTS.md)) | RIM | Esplorativo e superato da E5/E18. Usa la metrica poi messa in dubbio. |
| E4 | Quartetti locali/dispersi, senza OCR | stesse 200 img, 8 quartetti, 16 sottoinsiemi | Δp primo token | 0 eventi a soglia; caso estremo 12,36 vs 4,59 pp | RIM | Come E3. |
| E5 | Crescita del guadagno vs superadditività | Rianalisi CPU di E4, tutti i sottoinsiemi | Δp primo token | K0: 0,44→0,83→1,22→1,57 pp; eccesso del quartetto **−0,18 [−0,43; +0,03]** pp ([analysis/README.md](experiments/group_interactions/analysis/README.md)) | SUP | Sostiene C1 a livello di patch. Immagini già esplorate, metrica primo token. |
| E6/E7 | Diversità vs casuale, senza/con OCR | stesse 200 img, 4 politiche, 5 layer | Δp primo token | K0: diversi 4,63 vs casuali 1,58 pp; eccesso −1,55 (senza OCR), −1,38 (con OCR) ([representation_groups](experiments/representation_groups/RESULTS.md), [_ocr](experiments/representation_groups_ocr/RESULTS.md)) | SUP | Conferma la subadditività (C1). Ridondante con E18. |
| E8 | Attenzione dalla domanda / stessa parola OCR | 200 img (89 eleggibili per parola OCR) | Δp primo token | +5,79 pp attenzione vs +1,38 casuale; due eventi, entrambi sul token `▁` ([semantic_groups](experiments/semantic_groups/RESULTS.md)) | RIM | La parte utile confluisce in E9. |
| E9 | Audit tokenizzazione/padding | Ispezione dei riferimenti di E8 | Conteggi | **41/200** riferimenti iniziano con `▁`; 50,4% dei centri "attenzione" cade nel padding ([PROJECT_REVIEW §1](PROJECT_REVIEW_2026-11-16.md)) | SUP | Origine di H2. Descrittivo. |
| E10 | Calibrazione: primo token vs sequenza vs score | 40 img già esplorate (20 con `▁`, 20 senza), quartetti, 5 layer | Δp primo token, log-lik, score | Strato `▁`, K0, question-top: **+28,46 pp** primo token, **0,00 pp** score. Strato non‑`▁`: 9/10 risposte corrette differiscono dal riferimento solo per maiuscola ([measurement_validity/RESULTS.md](experiments/measurement_validity/RESULTS.md)) | **ESS** (motivazione) | Unico studio che mostra il *meccanismo* di H2 (marcatore e grafia). Debole statisticamente: immagini già esplorate, n=20 per strato. |
| E11 | Conferma: quale metrica sceglie il quartetto migliore | 200 img nuove, K0, 6 quartetti, oracolo | Score del quartetto scelto | Pesata 46,95 vs primo token 41,10: **+5,85 [2,85; 9,30]**, 13/187/0 ([RESULTS.md](experiments/measurement_confirmation/RESULTS.md)). Full 64,05% | SUP | Prima conferma prespecificata di C4, ma a K0 e con 4 patch: regime lontano dal pruning del paper. Superata da E26/E27. |
| E12 | Ablation dei componenti | Rianalisi E11 | Score | 41,10→43,95 (sequenza)→44,95 (+EOS)→46,80 (+maiuscola)→46,95 ([STUDY_SUMMARY](experiments/measurement_confirmation/STUDY_SUMMARY.md)) | SUP | Post hoc. Utile alle domande su "da dove viene il guadagno". |
| E13 | Robustezza numerica | 20 img casuali + 13 casi favorevoli; FP16 flash/eager, FP32 | Score | 12/13 miglioramenti persistono in FP32; 0 differenze sulle 20 casuali ([STUDY_SUMMARY](experiments/measurement_confirmation/STUDY_SUMMARY.md)) | SUP | Risponde alla domanda "è rumore FP16?". |
| E14 | Complementarietà nella risposta generata | 20 img esplorate, 6 quartetti, tutti i sottoinsiemi | Score, evento = gruppo migliora e nessun singolo migliora | 8/120 quartetti a K0, su 4 immagini; 0 ai layer più profondi ([joint_coding](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/joint_coding/PROTOCOL.md)) | PRB→SUP | Immagini scelte da studi precedenti: frequenza non stimabile. Va bene come esempio qualitativo (caso *Lufthansa*). |
| E15 | Sottoinsiemi minimi | Rianalisi E14 | Dimensione minima | 6 casi: basta una coppia; 2 casi: serve una tripla ([ORIGINAL_FINDINGS](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/joint_coding/case_followup/ORIGINAL_FINDINGS.md)) | RIM | Dettaglio di E14. |
| E16 | Controllo FP32 di E14 | 4 img, FP16 eager/FP32 | Score | 8/8 eventi in FP16 eager, 7/8 in FP32 ([comparison.json](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/joint_coding/case_followup/results/comparison.json)) | SUP | Rende credibile l'esempio di E14. |
| E17 | Rimozione di quartetti da contesti DivPrune | 20 img esplorate, 72/144 token, K0/K20, V100 | Score | K20/144: 60,50 vs 60,50 vs 59,33; solo 1/20 immagini varia ([RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/contextual_removal/RESULTS.md)) | PRB | Nessuna varianza tra i bracci: il disegno non può discriminare. Da escludere. |
| E18 | Interazioni tra finestre 2×2 vs profondità | **200 img nuove**, 2 ordinamenti casuali, 2/4/8 finestre, 7 layer, banda simultanea | Massa pesata J⁺; score | J⁺ a K0 0,540 pp (lim. sup. 1,104); ≤0,18 da K1. Eccesso con 8 finestre **−3,91 [−6,77; −1,44]**. Immagini con evento (8 finestre): **14, 9, 9, 4, 3, 1, 0** a K0, 1, 2, 4, 8, 16, 20. Orizzonte delle interazioni **irrisolto** ([RESULTS.md](experiments/window_interactions/RESULTS.md); [curves.csv](experiments/window_interactions/results/curves.csv), righe `uniform,8,textvqa_score,*,decoded_event`) | **ESS** | Unico test prospettico di H1 su immagini nuove, con banda simultanea. Sostiene C1 e C2. |
| E19 | Sottoinsiemi minimi di 8 finestre | 15 gruppi selezionati, 7 immagini, 256 sottoinsiemi | Dimensione minima | Minimi di 3 (4 casi), 4 (2), 5 (1) ([RESULTS.md](experiments/window_interactions/minimal_subsets/results/RESULTS.md)) | RIM | Approfondisce casi scelti. Nessuna conclusione generale. |
| E20 | Minimalità prima e dopo il primo blocco | 22 combinazioni, 7 immagini | Minimalità | 0/22 restano minime a K1 ([RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/window_interactions/first_block/results/RESULTS.md)) | RIM | Casi selezionati. |
| E21 | Lettura delle finestre bersaglio dal prompt | 22 combinazioni, mascheramento mirato vs traslato | Massa | Nessun recupero; bersaglio−controllo −0,057 pp ([RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/window_interactions/prompt_read/results/RESULTS.md)) | RIM | Null su casi selezionati. |
| E22 | Accesso del prompt vs risposta all'immagine | 7 casi selezionati | Score | Bloccare il prompt porta lo score da 42,86 a 8,57%; bloccare la risposta conserva 7/7 ([RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/window_interactions/visual_access/results/RESULTS.md)) | RIM | Superato dalla replica E23. |
| E23 | Replica dei percorsi di accesso visivo | 100 img nuove, 5 condizioni, FP32+FP16, 2 esiti coprimari (IC 97,5%) | Massa, score | Massa **+8,54 [4,58; 13,01]**; score +2,80 [−5,70; 11,60]. Criterio congiunto **non soddisfatto** ([RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/visual_access_confirmation/results/RESULTS.md)) | SUP | Mostra che l'informazione visiva passa negli stati del prompt già nel blocco 0. Serve a interpretare il "vuoto" a K>0 (C6). |
| E24 | Ripristino della minimalità | 22 gruppi, 7 immagini | Minimalità | 5/22 tornano minimi su 2/7 immagini ([RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/window_interactions/minimality_restoration/results/RESULTS.md)) | RIM | Casi selezionati; E25 ne stima la frequenza. |
| E25 | Replica prospettica del ripristino | 100 img nuove, 2 gruppi di 8 finestre | Frequenza | **1/100** (Wilson [0,18; 5,45]%) ([RESULTS.md](experiments/window_interactions/restoration_replica/results/RESULTS.md)) | SUP | Mostra che il fenomeno di E24 è raro (C2). |
| E26 | Conferma del criterio semplice | 336 img nuove, K0, 6 quartetti, oracolo | Score | Semplice 45,71 vs primo token 40,12: **+5,60 [2,92; 8,42]**, 23/310/3 ([RESULTS.md](experiments/simple_criterion/RESULTS.md)) | SUP | Replica E11 con un criterio più semplice. Stesso regime K0/quartetti. |
| E27 | Trasferimento ai budget del paper | 336 img nuove, K0/K3 × 4/72/144 patch, ordinamento di tutte le 144 finestre, oracolo | Score | **K3/72: 69,61 vs 63,42, +6,19 [3,04; 9,46]**, 33/293/10. Random 48,66; full 60,45; vuoto K3 42,29 ([RESULTS.md](experiments/criterion_budget/results/RESULTS.md); [summary.json](experiments/criterion_budget/results/summary.json) `controls_pct`) | **ESS** | Unico test prespecificato di C4 al budget del paper. Il confronto mescola grafia e sequenza (canonico vs canonico+maiuscola). |
| E28 | Componenti a K0 | Rianalisi E26 | Score | Primo token con 2 grafie 45,30; sequenza+2 grafie+EOS 45,71: **+0,42 [−1,43; 2,26]**. Solo grafia sul primo token: **+5,18 [2,53; 8,04]** ([components/summary.json](experiments/simple_criterion/components/summary.json)) | SUP | Mostra che a K0 il vantaggio è quasi tutto grafia. Post hoc, ma decisivo per la difesa. |
| E29 | Grafia del primo token a K3/72 | 384 img nuove, A=primo token canonico, B=primo token 2 grafie, C=sequenza 2 grafie+EOS, oracolo | Score | B−A **+1,12 [−1,43; 3,78]** (primario non confermato); C−B **+4,14 [2,14; 6,30]**; C−A +5,26 [2,63; 8,02] ([RESULTS.md](experiments/first_token_case/results/RESULTS.md)) | **ESS** | Separa grafia e sequenza al budget del paper (RQ3). |
| E30 | OCR e vantaggio della sequenza | Stesse 384 img di E29, con/senza OCR | Score | C−B con OCR +4,14, senza +3,10; interazione −1,04 [−4,19; +2,03] ([RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/criterion_ocr/results/RESULTS.md)) | SUP | Esclude che l'effetto dipenda dall'OCR nel prompt. Stesse immagini di E29: non è una replica indipendente. |
| E31 | Predire il danno da pruning | Pilota CPU, 216 train/120 eval, K3/72 casuale | Score | −0,46 [−2,49; +2,22] vs allocazione casuale ([summary.json](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/pruning_risk/summary.json)) | RIM | Null, non collegato alle conclusioni principali. |
| E32 | Profondità del vantaggio + orizzonte su risposte generate | 400 img nuove, K3/12/20/24, 72 patch, B, C, Random (3 seed), vuoto, full | Score | Primario (C−B)₂₄−(C−B)₃ **−0,20 [−2,23; +1,80]**. C−B a K3 **+0,40 [−1,57; 2,45]**. Full−vuoto 17,65→9,20→3,28→**0,72 [−0,77; 2,20]**. Random−vuoto a K20 +0,51 [−0,68; 1,69]. Full 62,00 ([summary.json](experiments/criterion_depth/results/summary.json)) | **ESS** | Unico test di H0 sulle risposte generate con controlli vuoto/full/Random. Margine di 2 pp a K24 non raggiunto. Contrasto primario non informativo, perché a K3 non c'è vantaggio da attenuare. |
| E33 | Trasferimento a VQAv2 | 50 pilota + 400 img COCO val2014, K3/72, B e C con 2 grafie, oracolo | Accuratezza VQA | C−B **+1,825 [0,475; 3,300]**, 11/387/2; full 77,68; Random 65,38. Per tipo: number +10,85 (n=47), other +1,09, yes/no 0 ([summary.json](experiments/vqav2/results/main/summary.json)) | **ESS** | Secondo dataset a grafie fisse: separa la sequenza dalla grafia (RQ2–RQ3). |
| E34 | Cifra vs EOS su VQAv2 | 36 risposte a una cifra di E33 (post hoc), D=log P(▁, cifra) | Accuratezza | B 57,78 → D 71,94 (**+14,17 [1,11; 27,50]**) → C 71,94 (EOS: 0/36 cambi) ([summary.json](experiments/vqav2/digit_prefix/results/summary.json)). Contributo alla media di E33: 36/400×14,17 = **1,275 pp su 1,825 (≈70%)** (mio calcolo) | **ESS** (descrittivo) | Mostra il meccanismo di H2 su dati nuovi: il primo token è `▁`, l'informazione sta nella cifra. Sottogruppo post hoc, IC larghi. |
| E35 | Selettore appreso senza annotazioni | Train 784 img (E29+E32), test 400 nuove, MLP su stati K3, 3 seed, insegnanti B e C | Score | C−B **+0,04 [−1,74; 1,82]**. B 58,84, C 58,88, Random 55,61, DivPrune 60,88, full 63,52. Imitazione: Spearman **0,149 / 0,120**, overlap 72 patch **0,29** ([summary.json](experiments/learned_selector/results/summary.json)) | **PRB** | Il selettore non riproduce gli insegnanti: il null non informa sulla metrica. Da correggere (vedi §6). |
| E36 | Specificità della maschera appresa | Test di E35, maschere scambiate tra immagini con geometria simile | Score | Propria−scambiata **+3,16 [0,71; 5,55]**; scambiata−Random +0,12 ([summary.json](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/learned_selector/mask_swap/results/summary.json)) | SUP | Mostra che E35 ha appreso qualcosa di specifico per esempio, pur senza battere DivPrune. |
| E37 | Orizzonte su coppie complementari VQAv2 | 80 coppie (stessa domanda, risposte diverse), rimozione totale a K0/3/12/20/24 | Coppie risolte | Full 54/80; K0 0, K3 1, K12 26, K20 53, **K24 54**; full−K24 0 pp, IC conservativo [−7,70; +7,70] ([summary.json](experiments/vqav2/complementary_pairs/results/summary.json)) | SUP | Riproduce l'orizzonte su un secondo dataset, con un disegno che controlla il prior linguistico. Pilota: IC largo. |
| WG | Gruppi di finestre con 5 criteri | 204 esempi **con score 1** di T400, partenza dalla finestra con guadagno singolo **più alto**, K0–8 | Eccesso su p_first, lp_seq… | Subadditivi: K0, 8 finestre, eccesso p_first −0,53 (spatial/pertinence) vs −0,12 (random) ([README](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/window_groups/results/2026-11-20/README.md); [summary.csv](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/window_groups/results/2026-11-20/main/analysis/summary.csv)) | **PRB** | Due bias: (i) selezione sulla correttezza del full; (ii) la partenza dalla finestra migliore gonfia la somma dei singoli (regressione verso la media), quindi la subadditività è in parte un artefatto. Non è in EXPERIMENTS_SUMMARY; `group_metrics.csv` non è tracciato. Escludere dalla presentazione. |
| — | Conferma coppie (673859), scambio domande (673863), scambio stati (673861) | Solo protocolli | — | **Nessun risultato in repository** ([confirmation/PROTOCOL.md](experiments/vqav2/complementary_pairs/confirmation/PROTOCOL.md), [question_swap/PROTOCOL.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/learned_selector/question_swap/PROTOCOL.md), [state_swap/PROTOCOL.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/vqav2/complementary_pairs/state_swap/PROTOCOL.md)) | — | Non citabili come risultati. |

**Prova di controllo sugli essenziali** ("se lo tolgo, quale conclusione cade?"):
- E2 → C10, cioè il confronto quantitativo con il paper;
- E10 → il meccanismo di C3 su TextVQA (resta solo E34 su VQAv2);
- E18 → C1 e C2 su immagini nuove (restano solo dati esplorativi);
- E27 → C4 al budget del paper;
- E29 → la separazione grafia/sequenza a K3/72 (C5);
- E32 → C6 sulle risposte generate;
- E33 → C4/C5 su un secondo dataset;
- E34 → la spiegazione di *dove* si concentra il vantaggio su VQAv2.

---

## 4. Collegamento tra conclusioni e prove

| # | Conclusione | Esperimenti | Forza | Perché |
|---|---|---|---|---|
| **C6** | **(R)** L'orizzonte del paper si riproduce sulla **risposta generata**. Il danno della rimozione totale decresce con K e diventa indistinguibile da zero a K24. Random ≈ vuoto da K20. | E32 (ESS), E37, E11 (profondità) | **Moderata–forte (qualitativa); debole per l'equivalenza** | E32: 17,65 → 9,20 → 3,28 → 0,72 [−0,77; 2,20] pp. Random−vuoto a K20 +0,51 [−0,68; 1,69], a K24 −0,53 [−1,41; 0,22]. E37: 0 → 1 → 26 → 53 → 54 coppie su 80. Il margine di 2 pp a K24 è stato mancato (lim. sup. 2,20). Con la SD osservata (0,149) servirebbero ~860 immagini per una semiampiezza di 1 pp (mio calcolo). **(P vs R)** Il paper colloca l'orizzonte TextVQA a 24 (§4.1) e dice che il divario "si restringe dal layer 21" (§11). Da noi a K20 la perdita è ancora significativa (3,28 [1,18; 5,43]): i due risultati sono coerenti. |
| C6b | **(D)** A K>0 il "vuoto" non è un modello senza immagine: l'informazione visiva è già negli stati testuali. | E23, E32 | Moderata | E23: bloccare la lettura visiva del prompt nel blocco 0 riproduce la rimozione fisica in 96/100 sequenze; la massa cala di +8,54 pp in più che bloccando la risposta. Sullo score il contrasto è incerto. Il paper lo riconosce implicitamente (Eq. 5 conserva H_t^i). |
| C6c | **(D)** A K24 i token visivi residui sono inerti *in media* ma non *in assoluto*: un selettore oracolo sposta ancora la risposta. | E32 | Debole–moderata | A K24 B−Random **+2,53 [1,30; 3,95]** e C−Random +2,73 [1,51; 4,15], mentre Random−vuoto ≈ 0. Interpretazione: l'orizzonte riguarda un sottoinsieme qualsiasi; scegliendo con la risposta in mano si cambiano ancora ~22/400 risposte. È una deduzione su un oracolo. |
| **C4** | **(R)** Ordinare le patch con la massa della risposta (sequenza + 2 grafie + EOS) dà risposte migliori che ordinarle con il primo token canonico, **in regime oracolo**. | E27 (ESS), E29 (C−A), E11, E26, E33 | **Forte** (per il pacchetto) | 4 conferme prespecificate su coorti disgiunte, tutte con lim. inf. > 0: E11 +5,85, E26 +5,60, E27 +6,19, E33 +1,825. Più E29 C−A +5,26 [2,63; 8,02] (descrittivo). Pochi peggioramenti (E27: 33/293/10). |
| **C5** | **(R)** Il contributo di ciascun componente cambia con il regime. A K0 domina la grafia. A K3/72 conta anche il contenuto oltre il primo token, ma con grande variabilità tra coorti. | E28, E29 (ESS), E32 (K3), E33, E34 | **Moderata** | K0 (E28): grafia +5,18 [2,53; 8,04]; sequenza oltre la grafia +0,42 [−1,43; 2,26]. K3/72: E29 C−B +4,14 [2,14; 6,30]; E32 C−B +0,40 [−1,57; 2,45]. Differenza tra coorti 3,74 pp, **z = 2,52, p = 0,0116** (mio ricalcolo; 0 immagini in comune). Stima combinata a effetto fisso **+2,24 [0,79; 3,69]**, ma l'eterogeneità rende più appropriato un modello a effetti casuali, con IC più largo. VQAv2 a grafie fisse: +1,825, per il ~70% dai 36 casi a una cifra. |
| **C3** | **(R)** Il primo token può premiare la *forma* della risposta (marcatore `▁`, maiuscola) invece del contenuto. | E9, E10 (ESS), E34 (ESS) | **Moderata** | E9: 41/200 riferimenti iniziano con `▁`. E10: +28,46 pp sul primo token con 0,00 pp di score (strato `▁`); 9/10 risposte corrette differiscono solo per maiuscola. E34: con il solo `▁` 57,78%; aggiungendo la cifra 71,94%. Limiti: E10 su immagini esplorate, E34 post hoc. |
| C7 | **(R)** Il vantaggio della sequenza si riduce in profondità. | E11 (profondità), E32 | **Debole** | E11: +5,85 (K0) → +2,10 (K8) → +1,85 (K16) → 0,00 (K24), esplorativo e con 6 candidati. E32: primario −0,20 [−2,23; +1,80] **inconclusivo**, perché in quella coorte non c'è vantaggio già a K3. A K24 C−B = +0,20 [0,02; 0,45]: piccolo ma ≠ 0. |
| **C1** | **(R)** In media l'utilità congiunta dei gruppi è **subadditiva**: crescere col numero di token non vuol dire complementarietà. | E18 (ESS), E5, E6/E7 | **Moderata–forte** | Segno coerente su 3 disegni: E5 −0,18 [−0,43; +0,03]; E6/E7 −1,55/−1,38; E18 (200 img nuove, 8 finestre) −3,91 [−6,77; −1,44]. Limite: dipende dalla scala (probabilità/massa); E10 mostra un cambio di segno tra scale (caso 38048). |
| **C2** | **(R)** Esistono gruppi che cambiano la risposta quando nessun membro da solo la cambia, ma sono **rari e precoci**. Un orizzonte delle interazioni distinto da quello dei singoli **non è stato identificato**. | E18 (ESS), E14+E16, E25 | Moderata (rarità); **debole** (orizzonte distinto) | E18: 14/200 immagini a K0 → 0/200 a K20; banda simultanea a K0 con lim. sup. 1,104 pp sopra la soglia di 1 pp, quindi decisione "irrisolto". E14/E16: 8 eventi su 4 immagini, 7/8 robusti in FP32. E25: 1/100. |
| C8 | **(R)** Nessun beneficio pratico dimostrato dalla supervisione di sequenza. | E35, E36, E31 | **Debole** (il null non è informativo) | E35 C−B +0,04 [−1,74; 1,82], ma ρ = 0,12–0,15 con la mappa insegnante. Entrambi sotto DivPrune (−2,0 pp, IC include 0) e sopra Random (+3,2 pp). E36: la maschera è specifica per esempio (+3,16). |
| C9 | **(R+D)** I selettori di C4 sono oracoli: superano il modello completo. | E27, E32, E33, E11 | **Forte** (fatto) | E27 K3/72: 69,61 (C) vs 60,45 (full). E32 K3: 66,33 vs 62,00. E33: 81,58 vs 77,68. Guardare la risposta permette di scegliere patch che "spingono" il modello verso l'annotazione. Il confronto vale quindi tra metriche, non tra metodi. |
| **C10** | **(R vs P)** La nostra pipeline riproduce il paper in modo qualitativo, ma con uno scarto quantitativo sul ramo ibrido. | E2 (ESS), T400, E32 | **Moderata** | Full: 56,10% (n=200) e 57,08% (n=400) vs **58,3** (P, Tab. 2, riga "Upper Bound"): scarto −2,2 / −1,2 pp, entro l'errore campionario (IC ±~3 pp con n=200; D). Nostra D+R 284→38 al L20 ≈ configurazione 192 del paper (Tab. 5: rapporti 0,49→0,07 al layer 20, ≈ 282→40 token, conversione mia): **51,42 vs 55,9** (P, Tab. 2), scarto **−4,5 pp**. Calo rispetto al full: nostro −4,68 [0,95; 8,65], paper −2,4. Il confronto chiave del paper, D+Random 55,9 vs D+VTW 56,0, **non è stato replicato direttamente**. L'analogo E32 (Random−vuoto a K20, senza primo stadio DivPrune) dà +0,51 [−0,68; 1,69]: coerente con il paper. |

---

## 5. Difendibilità

### 5.1 Verifica sull'insieme essenziale (E2, E10, E18, E27, E29, E32, E33, E34)

| Criterio | Stato | Dettaglio |
|---|---|---|
| **Equità dei confronti** | OK nei contrasti tra metriche; **non OK** in E2 | E27/E29/E32/E33 confrontano criteri sulle stesse immagini, con lo stesso budget di patch (72), lo stesso layer, lo stesso argsort upstream e la stessa decodifica greedy ([criterion_budget/PROTOCOL.md](experiments/criterion_budget/PROTOCOL.md)). In E27 però "semplice" ha due grafie e "primo token" una: mescola grafia e sequenza. E29/E33 correggono il problema. In E2 DivPrune tiene 284 token a ogni layer, D+R scende a 38 dal layer 20: budget diversi. Il confronto equo del paper è D+Random vs D+VTW, o vs DivPrune a 192. |
| **Varianza e significatività** | Parziale | Un solo modello, decodifica deterministica: la sola fonte di varianza è il campione di immagini (bootstrap appaiato, 10.000 repliche, seed fissati), più 3 seed per Random. **L'eterogeneità tra coorti (E29 vs E32, p = 0,012) è più grande di quanto i singoli IC lasciano intendere**: va mostrata. Molti contrasti secondari sono puntuali e senza correzione per confronti multipli (dichiarato nei RESULTS). |
| **Adeguatezza delle metriche** | Da discutere | Lo score TextVQA/VQA è discreto. L'87–97% delle immagini pareggia (E27: 293/336; E33: 387/400), quindi l'effetto medio dipende da 10–40 immagini. Il criterio C usa le stesse varianti annotate che premia la metrica ufficiale: l'allineamento metrica↔endpoint è voluto, ma in parte circolare (D). |
| **Leakage / overfitting sul test** | Rischio principale = **oracolo** | Le coorti sono disgiunte per immagine (E29 vs E32: 0 immagini comuni, mio ricalcolo; esclusioni a catena nei manifest, es. [criterion_depth/PROTOCOL.md](experiments/criterion_depth/PROTOCOL.md): 2.036 immagini escluse). Ogni conferma ha un protocollo congelato prima dell'inferenza. Però: (i) tutti i selettori usano la risposta annotata (C9); (ii) le ipotesi successive nascono guardando le coorti precedenti (disegno adattivo, controllato studio per studio); (iii) il pool TextVQA validation è quasi esaurito: secondo [OSSERVAZIONI](OSSERVAZIONI_ANALISI_ESPERIMENTI_2026-11-27.md) restano 330 immagini, conteggio non ricalcolato da me. E34 e WG selezionano sottogruppi o esempi in base agli esiti. |
| **Ablation mancanti** | Vedi §6 | (a) Criterio con riferimento **non annotato** (risposta del modello completo); (b) layer 10 del paper (§3.3, Fig. 6) invece di K3; (c) D+VTW vs D+Random sulle nostre immagini; (d) secondo modello (Qwen2.5‑VL, usato dal paper). |
| **Generalizzazione** | Limitata | Solo LLaVA‑1.5‑7B, FP16; TextVQA con OCR nel prompt (il paper non specifica se lo usa); VQAv2 una domanda per immagine; nessun controllo di disgiunzione dal pretraining. |

### 5.2 Domande previste e risposte

1. **"I vostri selettori battono il modello completo: non è barare?"** Sì, sono oracoli, e lo dichiariamo (C9). La domanda a cui rispondiamo non è "qual è il miglior pruning". È: "a parità di accesso all'annotazione, quale misura identifica le patch utili alla risposta?". Entrambi i bracci vedono la stessa annotazione ([criterion_budget/PROTOCOL.md](experiments/criterion_budget/PROTOCOL.md)).
2. **"Il guadagno non è solo perché accettate la maiuscola?"** A K0 quasi del tutto sì: E28, grafia +5,18 pp, sequenza oltre la grafia +0,42 n.s. A K3/72 no in E29 (B−A +1,12 n.s.; C−B +4,14). Su VQAv2 le grafie sono identiche nei due bracci (E33, +1,825). Però E32 non replica C−B (+0,40): l'effetto della sequenza oltre la grafia è reale ma variabile, stima combinata ~+2,2 pp.
3. **"L'effetto VQAv2 è tutto nei numeri?"** Circa il 70% sì: 1,275 su 1,825 pp viene da 36/400 risposte a una cifra (E34). È proprio il caso previsto da H2 (primo token = `▁`, contenuto = cifra). Il sottogruppo è post hoc: lo presentiamo come meccanismo, non come stima.
4. **"Contraddite il paper?"** No. Riproduciamo l'orizzonte sulla risposta generata (E32, E37) e Random ≈ vuoto a K20 (E32), come D+Random ≈ D+VTW in Tab. 2. Il paper stesso discute una metrica di sequenza in appendice (§12, Fig. 14) e conclude che il primo token è migliore. Noi mostriamo che, *usata per scegliere patch*, la misura di sequenza dà risposte migliori. La loro Fig. 14 ha però una definizione diversa ([UPSTREAM_METRIC_AUDIT.md](experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md)): non è una confutazione.
5. **"A K24 avete dimostrato che l'immagine non serve più?"** No: 0,72 pp con lim. sup. 2,20, sopra il margine di 2 pp fissato. E il "vuoto" a K24 conserva l'informazione visiva negli stati testuali (E23).
6. **"Perché il vostro D+R perde 4,5 pp rispetto al paper?"** Le cause possibili non sono verificate: campione di 200 domande (IC ±~3–4 pp), prompt OCR, implementazione della seconda fase, indicizzazione dei layer (il paper non dichiara se 0‑based). Il full è entro 2,2 pp. Va detto apertamente.
7. **"Il selettore appreso non mostra differenze: la metrica non conta in pratica?"** Non lo sappiamo. Il selettore imita male gli insegnanti (ρ ≈ 0,13; overlap 29%), quindi E35 non testa la metrica. Mostra solo che un MLP piccolo su stati K3 batte Random (+3,2) e non DivPrune.
8. **"Interazioni tra token: perché non è la storia principale?"** Perché in media sono subadditive (E18: −3,91 pp) e gli eventi sono rari (14/200 a K0, 0 a K20). La soglia prespecificata ha lasciato l'orizzonte delle interazioni irrisolto. È un null utile: sostiene l'analisi per singolo token come approssimazione di primo ordine.
9. **"FP16 e FlashAttention introducono rumore?"** E13: 12/13 miglioramenti persistono in FP32; E16: 7/8 eventi; E23: FP32 e FP16 danno contrasti quasi identici (+2,800/+2,800 score).

---

## 6. Esperimenti proposti (in ordine di rapporto valore/costo)

1. **Riferimento auto‑generato invece dell'annotazione (chiude C9).** Ripetere E27/E29 a K3/72 usando come riferimento la risposta greedy del modello completo, per B e C. Serve un forward completo in più: diventa un selettore implementabile (costoso) e toglie l'oracolo. Primario: C−B. Coorte: le 330 immagini residue di TextVQA val (numero da verificare), oppure ST‑VQA/TextVQA train.
2. **Replica diretta di Tab. 2 (chiude C10).** Sulle stesse 400 immagini di E32: DivPrune 192, DivPrune+VTW (rimozione totale al layer 21) e DivPrune+Random (rapporti 0,49→0,07 al layer 20), più il full. Costo basso: 4 generazioni per immagine. Confronto diretto con 56,6 / 56,0 / 55,9 del paper.
3. **Meta‑analisi a effetti casuali di C−B a K3/72 (nessuna GPU).** Su E29+E32 (784 immagini), e su E33 come terza coorte. Va riportata come stima principale di C5 invece della singola coorte.
4. **Layer del paper (§3.3, Fig. 6).** E27 a K10 con 72/144 patch, per verificare la conseguenza della metrica nello stesso punto in cui il paper la valida.
5. **Selettore appreso con imitazione verificata (corregge E35).** Loss di ranking (listwise) sulle top‑72, più capacità. Condizione di arresto prima del test: ρ ≥ 0,5 sul validation. Solo dopo, il contrasto C−B.
6. **Equivalenza a K24.** Con la SD osservata (0,149), ~860 immagini per una semiampiezza di 1 pp. Più realistico: completare la conferma VQAv2 sulle coppie (protocollo 673859, in coda e **senza risultati** in repository).
7. **Secondo modello.** Qwen2.5‑VL‑7B (paper Tab. 1, orizzonte ~27 su TextVQA) su 200 immagini, contrasto C−B a K3 e K27.

---

## 7. Narrazioni (3 sottoinsiemi, 3–4 esperimenti ciascuno)

### Narrazione A — "Che cosa misura il primo token?" (consigliata per l'orale)
- **Ipotesi di partenza (H2):** il primo token premia la forma della risposta. Apertura con il caso 38048 di E10: riferimento "88 89", primo token = `▁`.
- **E27**: al budget del paper (K3/72) il criterio di risposta dà +6,19 pp [3,04; 9,46] sul primo token canonico.
- **E29**: scomposizione. La sola grafia sul primo token non basta (+1,12 n.s.); la sequenza aggiunge +4,14. Mostrare subito accanto E32 K3 (+0,40): l'effetto varia tra coorti (p = 0,012), stima combinata ~+2,2 pp.
- **E33 → E34**: su VQAv2, a grafie fisse, +1,825 pp; il 70% viene da 36 risposte a una cifra, dove il primo token è `▁` e la cifra porta l'informazione (57,78 → 71,94 → 71,94).
- **Discussione (C3, C4, C5, C9):** la misura del paper può premiare patch che predicono il formato senza identificare il contenuto. L'effetto è robusto come pacchetto, variabile nei componenti, e osservato solo con oracoli. Proposta: esperimento 1 di §6.

### Narrazione B — "L'orizzonte vale sulla risposta generata?" (replica + estensione del paper)
- **Ipotesi (H0, dal paper):** oltre ~24 i token visivi non servono più; Random ≈ VTW.
- **E2**: la pipeline riproduce il full entro 2,2 pp (56,10 vs 58,3), ma il ramo D+R è 4,5 pp sotto il paper (51,42 vs 55,9). Va detto.
- **E32**: full−vuoto 17,65 → 9,20 → 3,28 → 0,72 [−0,77; 2,20] pp; Random ≈ vuoto da K20. Margine di equivalenza non raggiunto.
- **E37**: su VQAv2, a parità di domanda, coppie risolte 0 → 1 → 26 → 53 → 54/80: l'orizzonte compare anche su un altro dataset, tra K12 e K20.
- **E23**: perché il "vuoto" profondo non è "senza immagine". Nel blocco 0 l'informazione visiva passa negli stati del prompt (+8,54 pp di massa).
- **Discussione (C6, C6b, C6c, C10):** l'orizzonte è un fenomeno di *accesso diretto* ai token visivi, non di assenza di informazione visiva nel modello. Un oracolo sposta ancora risposte a K24 (+2,5 pp su Random): "inerte in media" non vuol dire "inerte".

### Narrazione C — "I token visivi cooperano?" (ipotesi iniziale e null informativo)
- **Ipotesi (H1):** gruppi di token deboli da soli sono utili insieme, e più a fondo dei singoli.
- **E5**: il guadagno cresce con la dimensione (0,44 → 1,57 pp), ma senza eccesso sull'additività (−0,18 [−0,43; +0,03]).
- **E18**: su 200 immagini nuove i gruppi di 8 finestre sono subadditivi (−3,91 [−6,77; −1,44]); gli eventi generati scendono da 14/200 a 0/200 tra K0 e K20; orizzonte delle interazioni irrisolto.
- **E14+E16**: esempio qualitativo robusto (*Lufthansa*: coppia con singoli +1,87 e +10,06 pp, guadagno congiunto +55,72 pp; 7/8 eventi in FP32).
- **E25**: il ripristino di minimalità è raro (1/100).
- **Discussione (C1, C2):** la cooperazione esiste ma è rara e precoce. L'analisi del paper per singolo token è un'approssimazione di primo ordine ragionevole. Il problema più grave sta nella *misura* (porta alla narrazione A).

**Proposta di scaletta per 10 minuti (D):**
- 1′ problema e paper;
- 2′ B ridotta (E2 + E32: replichiamo l'orizzonte e i suoi limiti);
- 5′ A (E27, E29+E32, E33/E34);
- 1′ C come una slide ("abbiamo cercato la cooperazione: rara e subadditiva", E18);
- 1′ limiti (oracolo, eterogeneità, E35 non informativo) e prossimo esperimento.

Riserva per le domande: E11, E12, E13, E26, E28, E30, E36, E37.

---

## 8. Assunzioni e lacune

- **Paper letto via HTML.** Tab. 1–5, §3–4, §7 e §8–14 sono stati letti testualmente. La conversione dei rapporti di Tab. 5 in token (0,49×576 ≈ 282; 0,07×576 ≈ 40) è mia: il paper non esplicita la convenzione, né se i layer sono 0‑based. Il paper non dice se il prompt TextVQA include i token OCR, né riporta seed o varianza per il pruning casuale. **VQAv2 non è nel paper**: E33/E37 sono estensioni, senza un riferimento numerico del paper.
- **Fig. 14 (§12).** So che confronta metrica di sequenza e primo token e che il paper preferisce il primo token. Non ho i valori della figura, quindi non quantifico lo scarto con E11/E27.
- **Run singole.** Ogni esperimento GPU è una sola esecuzione deterministica. Il full di E2 è una run su 200 domande. I 3 seed riguardano solo le maschere Random.
- **Studi pendenti.** 673859, 673861 e 673863 non hanno risultati in repository ([OSSERVAZIONI](OSSERVAZIONI_ANALISI_ESPERIMENTI_2026-11-27.md): "in coda" al 27/11).
- **Dati grezzi non versionati.** Molti `records.tar.gz` / `run-data.tar.gz` sono archiviati, ma non li ho estratti. `window_groups/.../group_metrics.csv` è generato e non tracciato (git status). WG non compare in EXPERIMENTS_SUMMARY.
- **E3–E8 e E19–E22, E24.** Mi sono basato sui numeri riportati in EXPERIMENTS_SUMMARY e nei RESULTS, con controlli a campione (E5 verificato in [analysis/README.md](experiments/group_interactions/analysis/README.md)).
- **Pool residuo di TextVQA val (330 immagini).** Viene da OSSERVAZIONI; non l'ho ricalcolato (richiede `artifacts/TextVQA_0.5.1_val.json`, non versionato).
- **Stima combinata C−B (+2,24 [0,79; 3,69]).** È a effetto fisso, calcolata da me. Data l'eterogeneità (p = 0,012), un modello a effetti casuali darebbe un IC più largo; con due sole coorti la varianza tra coorti è poco stimabile.
- **Indicizzazione dei layer.** Assumo che il nostro "K" (intervento prima del blocco K, 0‑based, [window_interactions/PROTOCOL.md](experiments/window_interactions/PROTOCOL.md)) corrisponda al layer del paper, con un possibile scarto di ±1.
