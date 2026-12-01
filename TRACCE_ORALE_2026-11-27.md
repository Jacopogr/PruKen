# PruKen — Tre tracce per l'orale

Redatto il 27/11/2026. Approfondisce la Fase 6 di [ANALISI_CRITICA_2026-11-27.md](ANALISI_CRITICA_2026-11-27.md).

**Etichette.** **(P)** = afferma il paper (arXiv 2512.07580v2) · **(R)** = mostrano i nostri file · **(D)** = mia deduzione.

**Abbreviazioni.**
- **K** = layer del decoder prima del quale si interviene (K0 = subito dopo l'encoder visivo).
- **pp** = punti percentuali di score.
- **IC** = intervallo bootstrap appaiato per immagine al 95%, salvo indicazione diversa.
- **Oracolo** = selettore che usa la risposta annotata per scegliere i token.
- **A** = probabilità del primo token del riferimento canonico. **B** = stessa misura sommando le due grafie (minuscola e con iniziale maiuscola). **C** = probabilità dell'intera risposta nelle due grafie, terminata da EOS (fine risposta).

Tutti gli esperimenti usano LLaVA‑1.5‑7B (rev. `4481d27`), FP16 e decodifica greedy deterministica fino a EOS o 128 token ([PROJECT_REVIEW §2](PROJECT_REVIEW_2026-11-16.md)). Ogni condizione è **una sola esecuzione**. I "seed" riguardano solo il campionamento delle immagini e le maschere casuali.

---

## Correzioni rispetto all'analisi precedente

1. **L'uso dell'oracolo non è una nostra anomalia.** Il paper fa lo stesso. In [ANALISI_CRITICA](ANALISI_CRITICA_2026-11-27.md) (C9, §5.2) l'uso dell'annotazione era presentato come un limite che allontana i nostri esperimenti dal paper. Ma **(P)** anche il paper, in §3.3/Fig. 6, ordina i token con l'Eq. 6, che usa l'etichetta vera y (Eq. 4). Pota i token meno informativi e riporta un miglioramento rispetto al modello senza pruning: +6,1% su TextVQA potando il 75% al layer 10. E27 è quindi lo stesso tipo di esperimento, e il suo braccio "primo token" ne riproduce il risultato qualitativo (traccia A, punto 1). Resta vero che nessuno dei due è un metodo di pruning utilizzabile in pratica.
2. **Perché il paper preferisce il primo token.** Prima avevo scritto solo che il paper "conclude che il primo token è migliore". Più precisamente: **(P)** §12/Fig. 14 sinistra confronta i risultati di pruning su TextVQA. La metrica di sequenza del paper è la *probabilità media dei token veri lungo la sequenza generata*. Gli autori ipotizzano che sia rumorosa per propagazione degli errori. La nostra C invece è calcolata a forzatura del riferimento (teacher forcing), quindi non soffre di quella propagazione. È il collegamento centrale della traccia A.
3. **Il paper misura già l'orizzonte sullo score.** In ANALISI_CRITICA (sintesi, riga 2) presentavo l'orizzonte "anche sulla risposta generata" come un nostro contributo. Invece **(P)** Fig. 8 e Fig. 9 mostrano già la prestazione dopo la rimozione di tutti i token visivi a ogni layer. E32 è quindi una **replica** con intervalli di confidenza. Le estensioni sono altre: Random e oracolo in profondità, E37 su VQAv2, E23 sul meccanismo.
4. **Riferimento sbagliato per il confronto layer per layer.** Nella sintesi precedente (riga 1) citavo Tab. 2 e Tab. 5. Ma il confronto "Random vale quanto i metodi strutturati negli strati profondi" viene da **Fig. 1 e Fig. 5 (§4.1)**. Tab. 2 e Tab. 5 riportano solo gli ibridi.
5. **Riclassificazioni.**
   - E10 passa da *essenziale* a *di supporto*: le immagini erano già state esplorate, e il meccanismo è ora sostenuto da E29 ed E34 su dati nuovi.
   - E37 passa da *di supporto* a *essenziale per la traccia B*: è l'unica prova dell'orizzonte su un secondo dataset. Ha però bassa affidabilità.

---

## Ordine delle tracce

**A** viene prima. Il suo risultato principale è replicato su **quattro coorti indipendenti con protocollo fissato prima** (E11, E26, E27, E33). Inoltre ridimensiona un'affermazione esplicita degli autori (§12).

**B** viene seconda. Il calo del danno con la profondità è un effetto grande e solido (E32), ma poggia su una sola coorte prespecificata più un pilota. In buona parte replica ciò che il paper già mostra (Fig. 8–9).

**C** viene ultima. Gli eventi sono rari, la soglia prespecificata lascia la conclusione "irrisolta", e risponde a un'obiezione nostra, non a una tesi degli autori.

---

## A. Il primo token premia la forma, non il contenuto

**Ipotesi.** Scegliere i token visivi guardando solo quanto aiutano a prevedere la *prima parola* della risposta porta a scelte peggiori di quelle fatte guardando l'*intera* risposta. La prima parola spesso è solo formato: uno spazio prima di un numero, o una maiuscola.

**Conclusione.** Al budget di pruning del paper le scelte basate sull'intera risposta producono risposte migliori: +6,19 pp su TextVQA, +1,83 pp su VQAv2. Il guadagno si concentra dove la prima parola è solo formato. Quanto conti la parte oltre la prima parola varia però da campione a campione.

**Collegamento con il paper.** Due punti.
- *Affermazione degli autori*, **(P)** §12 e Fig. 14 sinistra: con la metrica del primo token "si ottengono risultati di pruning superiori" a quelli della metrica di sequenza su TextVQA. Gli autori lo attribuiscono al rumore della sequenza generata.
- *Obiezione nostra*: **(P)** l'Eq. 4 usa solo il primo token di riferimento. Nel codice upstream è `tokenizer.encode(gt_label)[0]` ([UPSTREAM_METRIC_AUDIT.md](experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md), `llava_tokenizer.py:98–99`). Per molte risposte quel token è il marcatore di spazio `▁` (ID 29871), che non porta contenuto.

La traccia ripete l'uso del §3.3 (ordinare e potare con l'oracolo) con una misura di sequenza calcolata a forzatura del riferimento. Mostra che, così definita, la sequenza batte il primo token. Questo ridimensiona la conclusione del §12, che però usava una definizione diversa della metrica di sequenza.

### Esperimenti a supporto (ordine di racconto)

**1. E27 — Trasferimento ai budget del paper**
- *In breve.* Su 336 immagini mai usate prima abbiamo potato i token visivi come nel paper (tenendone 72 su 576 dal layer 3) con due criteri oracolo: primo token e intera risposta. L'intera risposta fa rispondere correttamente più spesso: +6,19 pp.
- *Dettagli.*
  - **Dati.** TextVQA validation con prompt OCR ufficiale, 336 immagini estratte con seed 2026112201. Escluse le 980 immagini degli studi precedenti e le 336 di E26.
  - **Metodo.** Le 144 finestre 2×2 vengono ordinate con A (primo token canonico) oppure con "semplice" (= C), espanse a 576 patch e selezionate con l'argsort upstream.
  - **Celle.** Budget di 4, 72 e 144 patch (pruning del 99,3%, 87,5% e 75%), a K0 e K3.
  - **Baseline.** Random (3 ordinamenti casuali), vuoto, completo.
  - **Esecuzione.** 11.732 condizioni, 0 risposte troncate, bootstrap 10.000 (seed 2026112202). Il protocollo è stato fissato dopo un pilota su 24 immagini ([PROTOCOL.md](experiments/criterion_budget/PROTOCOL.md)).
  - **Risultato primario, K3/72.** Semplice 69,61% contro primo token 63,42%: **+6,19 [3,04; 9,46]**; 33 immagini migliorano, 293 pareggiano, 10 peggiorano.
  - **Altre celle.** K3/144 +4,38 [1,64; 7,20]; K3/4 +5,12 [2,77; 7,74]. Random K3/72 48,66%, completo 60,45%, vuoto a K3 42,29%. Fonte: [RESULTS.md](experiments/criterion_budget/results/RESULTS.md) e [summary.json](experiments/criterion_budget/results/summary.json) (`cells`, `controls_pct`).
  - **Riproduzione del §3.3 (R vs P).** Anche il braccio "primo token" supera il modello completo: 63,42 contro 60,45 a 72 patch (+2,97 pp, pari al +4,9% relativo, calcolo mio), e 65,27 contro 60,45 a 144 patch (+8,0% relativo). **(P)** §3.3 riporta +6,1% su TextVQA al layer 10 con 144 token, senza dire se il valore è relativo o assoluto. Il nostro layer è il 3, non il 10.
- *Cosa aggiunge.* Stabilisce il fatto principale nello stesso regime d'uso del paper. Però qui "semplice" ammette due grafie e A una sola: non sappiamo ancora se il guadagno venga dalla sequenza o dalla maiuscola.

**2. E29 (affiancato da E32 a K3) — Separare grafia e sequenza**
- *In breve.* Su 384 nuove immagini abbiamo confrontato tre criteri. Ammettere la maiuscola sulla sola prima parola non basta (+1,1 pp, non significativo). Guardare l'intera risposta aggiunge +4,1 pp. In un secondo campione di 400 immagini (E32) lo stesso confronto dà solo +0,4 pp.
- *Dettagli E29.*
  - **Dati.** TextVQA validation con OCR, 384 immagini (seed 2026112302), escluse 1.652 immagini precedenti, K3/72.
  - **Criteri.** A, B e C, calcolati dagli stessi logits. 996 generazioni distinte, 0 troncate. In 87 immagini le due grafie hanno lo stesso primo token.
  - **Risultati.** B−A (primario) **+1,12 [−1,43; 3,78]**, 18/352/14: criterio di conferma non soddisfatto. C−B (secondario) **+4,14 [2,14; 6,30]**, 21/361/2. C−A +5,26 [2,63; 8,02]. Fonte: [RESULTS.md](experiments/first_token_case/results/RESULTS.md) e [summary.json](experiments/first_token_case/results/summary.json).
- *Dettagli E32 a K3.* 400 immagini diverse (0 in comune con E29, verificato da me), stesso disegno B/C a K3/72: C−B **+0,40 [−1,57; 2,45]**, 18/370/12 ([summary.json](experiments/criterion_depth/results/summary.json), `by_layer.3`).
  - **Confronto tra le due coorti (calcolo mio).** Differenza 3,74 pp, z = 2,52, p = 0,0116 (confronto post hoc). Stima combinata a effetto fisso **+2,24 [0,79; 3,69]**.
  - **Controllo OCR.** E30, senza OCR sulle stesse 384 immagini di E29: C−B +3,10 [0,78; 5,52] ([RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/criterion_ocr/results/RESULTS.md)).
- *Cosa aggiunge.* Al budget del paper il guadagno non viene solo dalla maiuscola: la parte di risposta oltre il primo token conta, ma con un effetto variabile, in media circa +2 pp. A K0 invece la maiuscola spiega quasi tutto (E28: +5,18 per la grafia e +0,42 per la sequenza, [components/summary.json](experiments/simple_criterion/components/summary.json)).

**3. E33 — Secondo dataset a grafie fissate**
- *In breve.* Su 400 immagini di VQAv2 (domande generiche su foto) abbiamo ripetuto il confronto B contro C, con le stesse due grafie in entrambi i bracci. L'intera risposta vince di +1,8 pp, quasi solo sulle domande numeriche.
- *Dettagli.*
  - **Dati.** VQAv2 validation (immagini COCO val2014), una domanda per immagine (quella con ID minimo), prompt senza OCR. Pilota di 50 immagini, poi conferma su 400 con N fissato dalla deviazione standard del pilota (seed 2026112503).
  - **Metodo.** K3/72, B e C con due grafie. Baseline: Random (3 seed) e completo. Valutazione con VQAEval ufficiale, bootstrap 10.000 (seed 2026112504) ([PROTOCOL.md](experiments/vqav2/PROTOCOL.md)).
  - **Risultati.** B 79,75%, C 81,58%, Random 65,38%, completo 77,68%. C−B **+1,825 [0,475; 3,300]**, 11/387/2. Per tipo di risposta: number +10,85 pp (n=47), other +1,09 (n=202), yes/no 0,00 (n=151). Fonte: [summary.json](experiments/vqav2/results/main/summary.json). Il pilota dava +2,80 [0,00; 8,00] ([pilot/RESULTS.md](experiments/vqav2/results/pilot/RESULTS.md)).
- *Cosa aggiunge.* Il vantaggio della sequenza oltre la grafia compare su un dataset non usato dal paper e senza OCR. La concentrazione sui numeri indica dove cercare il meccanismo.

**4. E34 — La cifra, non il marcatore né la fine risposta**
- *In breve.* Nelle 36 domande VQAv2 con risposta di una sola cifra, la prima "parola" per il modello è uno spazio. Scegliere i token guardando lo spazio dà il 57,8% di risposte corrette; guardando anche la cifra il 71,9%. Aggiungere la fine risposta non cambia nulla.
- *Dettagli.*
  - **Selezione.** Sottogruppo **scelto dopo aver visto E33**: le 36 risposte formate da una sola cifra ASCII, con percorso di token [▁, cifra, EOS].
  - **Criteri.** B (marcatore), D = log P(▁, cifra), C (con EOS). Stesso K3/72. 23 risposte riutilizzate da E33, 13 generate ex novo ([PROTOCOL.md](experiments/vqav2/digit_prefix/PROTOCOL.md)).
  - **Risultati.** B 57,78 → D 71,94 (**+14,17 [1,11; 27,50]**, 8/26/2) → C 71,94 (0/36 cambi di score, pur con 13 selezioni diverse). Fonte: [summary.json](experiments/vqav2/digit_prefix/results/summary.json).
  - **Quota sulla media di E33 (calcolo mio).** 36/400 × 14,17 = **1,275 pp su 1,825 pp, circa il 70%**.
- *Cosa aggiunge.* Chiude la traccia con il meccanismo atteso da H2: il primo token misura la forma (lo spazio), il contenuto sta nel token successivo. Come caso introduttivo si può usare l'esempio 38048 di E10 (riferimento "88 89", primo token `▁`, [measurement_validity/RESULTS.md](experiments/measurement_validity/RESULTS.md)).

**Affidabilità: alta per il fatto principale, media per la spiegazione.**
- Il vantaggio del criterio sull'intera risposta rispetto al primo token canonico è positivo, con limite inferiore sopra zero, in quattro coorti indipendenti prespecificate: E11 +5,85, E26 +5,60, E27 +6,19, E33 +1,825. I peggioramenti sono rari (E27: 10 su 336). È difficile attribuirlo al caso.
- Invece la quota dovuta alla sola sequenza (E29 contro E32) **potrebbe dipendere dal campione**: le due coorti sono eterogenee (p = 0,012). E34 è un sottogruppo post hoc con IC largo (1,1–27,5 pp).
- Il confronto è equo: stesse immagini, stesso budget e layer, stesso argsort, stessa annotazione per entrambi i bracci. Ma è un confronto tra oracoli, e la nostra metrica di sequenza non è quella del §12.

---

## B. L'orizzonte c'è, ma non perché l'immagine sia stata dimenticata

**Ipotesi.** Oltre un certo strato del modello togliere i token visivi, o tenerne una parte a caso, non cambia più la risposta (tesi del paper).

**Conclusione.** Confermato: il danno della rimozione totale scende da 17,7 pp al layer 3 a 0,7 pp al layer 24, su TextVQA e su VQAv2. Però a quel punto l'informazione visiva è già passata nelle parole del prompt, e un selettore che conosce la risposta riesce ancora a spostare qualche risposta. "Orizzonte" significa quindi fine dell'accesso diretto all'immagine, non assenza di informazione visiva.

**Collegamento con il paper.**
- *Affermazione centrale degli autori.* **(P)** §4.1, Fig. 8b: su TextVQA l'informazione dei token visivi di LLaVA‑1.5‑7B si azzera verso il layer 24, e oltre quel punto la rimozione totale non costa. Fig. 9 aggiunge che l'orizzonte dipende dal task. Fig. 1 e Fig. 5 mostrano che Random raggiunge i metodi strutturati negli strati profondi. Su questo si basa l'ibrido DivPrune+Random al layer 20 (§7, Tab. 5).
- *Obiezione nostra* (non discussa dagli autori). **(P)** Nell'Eq. 5 il riferimento "solo testo" azzera gli stati visivi dopo il layer i, ma conserva gli stati testuali H_t^i. Quegli stati hanno già letto l'immagine nei layer precedenti.

La traccia replica la tesi con intervalli di confidenza, la estende a un secondo dataset con un disegno che neutralizza il prior linguistico, e mette alla prova l'interpretazione "informazione assente".

### Esperimenti a supporto (ordine di racconto)

**1. E2 — La nostra pipeline riproduce il paper?**
- *In breve.* Abbiamo rieseguito il codice ufficiale su 200 domande TextVQA. Il modello completo è vicino al paper (56,1% contro 58,3%). L'ibrido DivPrune+Random perde invece 4,5 pp in più di quanto riporta il paper.
- *Dettagli.*
  - **Dati.** TextVQA validation, 200 domande su 199 immagini, estratte con seed 20261114 tra i 5.000 prompt ufficiali, prompt OCR, `vicuna_v1`.
  - **Bracci.** Completo (576 token); DivPrune con 284 token per tutti i layer; DivPrune+Random con 284 token nei layer 0–19 e 38 nei layer 20–31, dallo script ufficiale, seed 0/1/2 ([README](experiments/textvqa200/README.md)).
  - **Risultati.** Completo **56,10**; DivPrune 53,25; DivPrune+Random 51,25 / 50,60 / 52,40 (media **51,42**). Fonte: [RESULTS.md](experiments/textvqa200/RESULTS.md).
  - **Differenze appaiate (calcolo mio, da `per_example.json`).** Completo − D+R +4,68 [0,95; 8,65]; DivPrune − D+R +1,83 [0,00; 4,00].
  - **Confronto con il paper.** **(P)** Tab. 2, blocco 192 token: completo 58,3, DivPrune 56,6, DivPrune+VTW 56,0, DivPrune+Random 55,9. **(P)** Tab. 5: rapporti 0,49 → 0,07 al layer 20, cioè circa 282 → 40 token (conversione mia), che corrisponde alla nostra configurazione.
  - **Scarti (R vs P).** Completo −2,2 pp; DivPrune+Random −4,5 pp. Calo dell'ibrido rispetto al completo: nostro −4,68, paper −2,4.
- *Cosa aggiunge.* Rende credibile la pipeline sul modello completo. Dichiara anche uno scarto non spiegato sul ramo ibrido, quindi le conclusioni di B si appoggiano su E32 e non sui valori assoluti di E2.

**2. E32 — Il danno della rimozione totale e il valore della selezione in profondità**
- *In breve.* Su 400 nuove immagini abbiamo tolto tutti i token visivi, oppure ne abbiamo tenuti 72 (a caso o scelti con un oracolo), a quattro profondità. Il danno della rimozione totale si riduce da 17,7 a 0,7 pp. Random diventa uguale al vuoto dal layer 20. L'oracolo conserva un piccolo vantaggio anche al layer 24.
- *Dettagli.*
  - **Dati.** TextVQA validation con OCR, 400 immagini (seed 2026112501), escluse 2.036 immagini precedenti.
  - **Bracci.** K = 3, 12, 20, 24; 72 patch (87,5% di pruning) scelte con B, con C o con 3 maschere Random da 18 finestre (le stesse a tutti i layer); più vuoto e completo.
  - **Esecuzione.** 9.744 generazioni, 0 troncate. 24 controlli contro l'archivio storico superati. Margine di equivalenza fissato prima: 2 pp ([PROTOCOL.md](experiments/criterion_depth/PROTOCOL.md)).

  | K | Completo − vuoto | Random − vuoto | B − Random (oracolo) |
  |---|---|---|---|
  | 3 | **+17,65** [13,32; 22,02] | +5,91 [3,28; 8,62] | +15,67 [12,47; 18,95] |
  | 12 | +9,20 [5,97; 12,53] | +2,63 [0,67; 4,66] | +9,62 [6,74; 12,58] |
  | 20 | +3,28 [1,18; 5,43] | +0,51 [−0,68; 1,69] | +4,42 [2,66; 6,36] |
  | 24 | **+0,72 [−0,77; 2,20]** | −0,53 [−1,41; 0,22] | +2,53 [1,30; 3,95] |

  Fonte: [summary.json](experiments/criterion_depth/results/summary.json), `by_layer`. Il completo vale 62,00%. Il limite superiore a K24 (2,20) **supera** il margine di 2 pp.
  - **(R vs P)** Il paper colloca l'orizzonte TextVQA al layer 24 (§4.1) e nota per Qwen che il divario "si restringe dal 21" (§11). Il nostro danno ancora significativo a K20 è coerente con questo. Random ≈ vuoto a K20 (+0,51) corrisponde a DivPrune+Random ≈ DivPrune+VTW in Tab. 2 (55,9 contro 56,0).
- *Cosa aggiunge.* Replica la tesi con incertezza quantificata. Mostra anche che "inerte in media" (Random ≈ vuoto) non vuol dire "inerte in assoluto": a K24 l'oracolo migliora 22 risposte su 400 e ne peggiora 3 rispetto a Random.

**3. E37 — Lo stesso orizzonte su VQAv2, a parità di domanda**
- *In breve.* Abbiamo preso 80 coppie di foto diverse con la stessa domanda e risposte diverse: rispondere bene a entrambe richiede di guardare l'immagine. Togliendo l'immagine all'inizio il modello non ne risolve nessuna. Togliendola al layer 24 ne risolve 54, come il modello completo.
- *Dettagli.*
  - **Dati.** Coppie complementari ufficiali di VQAv2 validation, permutate con seed 2026112701. Testo della domanda identico, 10 annotazioni per lato, nessuna risposta in comune. Disgiunte dalle 650 immagini VQAv2 già usate.
  - **Bracci.** Completo, poi rimozione totale prima dei blocchi 0, 3, 12, 20, 24. Prompt senza OCR, VQAEval ufficiale. Una sola esecuzione deterministica ([PROTOCOL.md](experiments/vqav2/complementary_pairs/PROTOCOL.md)).
  - **Coppie risolte su 80.** Completo 54; K0 **0**; K3 1; K12 26; K20 53; K24 **54**.
  - **Score VQA medio.** 86,75 / 24,00 / 33,06 / 57,69 / 84,31 / 86,25.
  - **Completo − K24.** 0 pp (1 coppia persa, 1 guadagnata), IC conservativo **[−7,70; +7,70]**. Fonte: [summary.json](experiments/vqav2/complementary_pairs/results/summary.json).
  - **VQAv2 non è nel paper.** Questa è un'estensione, senza un valore del paper con cui confrontarla.
- *Cosa aggiunge.* Mostra che l'orizzonte non è specifico di TextVQA e non dipende da domande risolvibili col solo testo. Su VQAv2 la transizione cade tra K12 e K20, prima che su TextVQA, coerente con **(P)** §4.2 (task meno complessi → orizzonte più precoce).

**4. E23 — Dove passa l'informazione visiva**
- *In breve.* Su 100 nuove immagini abbiamo lasciato leggere l'immagine, nel primo strato, solo alle parole del prompt oppure solo alla risposta. Impedire la lettura al prompt equivale a togliere l'immagine; impedirla alla risposta quasi non conta. L'informazione visiva passa quindi presto negli stati del testo.
- *Dettagli.*
  - **Dati.** TextVQA con OCR, 100 immagini (posizioni 401–500 di un manifest mescolato prima delle inferenze).
  - **Intervento.** Tutte le 576 patch vengono rimosse prima del blocco 1. Nel blocco 0 si incrocia l'accesso alle chiavi visive per prompt e risposta, più un braccio con rimozione fisica prima del blocco 0. FP32 e FP16.
  - **Analisi.** Due esiti coprimari con IC al 97,5% (Bonferroni), bootstrap 20.000 (seed 2026112102) ([PROTOCOL.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/visual_access_confirmation/PROTOCOL.md)).
  - **Sequenze (FP32).** Con il solo prompt bloccato la sequenza è identica alla rimozione fisica in **96/100** immagini. Con la sola risposta bloccata è identica a quella ordinaria in **95/100**.
  - **Perdita differenziale (prompt bloccato meno risposta bloccata).** Massa delle risposte accettate **+8,54 [4,58; 13,01]** pp. Score +2,80 [−5,70; 11,60]. **Il criterio congiunto non è soddisfatto.** Fonte: [RESULTS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/visual_access_confirmation/results/RESULTS.md).
- *Cosa aggiunge.* Sostiene l'obiezione all'Eq. 5. Il "vuoto" a K>0 è un modello che ha già letto l'immagine attraverso il prompt, quindi l'orizzonte misura la fine dell'accesso diretto, non la scomparsa dell'informazione visiva.

**Affidabilità: alta per il calo con la profondità, bassa per l'equivalenza e per i valori assoluti dell'ibrido.**
- Il calo è grande rispetto al rumore (17,65 [13,3; 22,0] → 0,72), monotono, coerente con il paper, con E37 e con E11 in profondità ([measurement_confirmation/RESULTS.md](experiments/measurement_confirmation/RESULTS.md): a K24 198/200 immagini danno lo stesso score con i sei candidati). Non dipende dal caso.
- Invece **potrebbero dipendere dal caso o dal campione**:
  - l'"uguaglianza" a K24 (limite superiore 2,20 > 2 pp; E37 con IC ±7,7);
  - lo scarto di −4,5 pp dell'ibrido in E2 (200 domande, nessun DivPrune+VTW eseguito);
  - l'effetto sullo score in E23.

---

## C. I token visivi cooperano poco

**Ipotesi.** Gruppi di token che da soli sembrano inutili potrebbero essere utili insieme, come le lettere di una parola. In quel caso misurare un token alla volta (come fa il paper) sottovaluterebbe l'informazione.

**Conclusione.** Casi di vera cooperazione esistono (per esempio due frammenti che insieme fanno leggere "Lufthansa"), ma sono rari: meno di una immagine su dieci, e solo nei primi strati. In media un gruppo vale *meno* della somma dei suoi membri. Misurare un token alla volta è un'approssimazione ragionevole.

**Collegamento con il paper.**
- *Obiezione nostra.* **(P)** L'Eq. 2 isola un token alla volta, e il paper non discute effetti congiunti.
- *Considerazione degli autori.* **(P)** §12: togliere un singolo token "spesso produce variazioni trascurabili". Gli autori la usano per preferire il contributo isolato a quello marginale (Fig. 13), attribuendo il fenomeno alla ridondanza visiva.

La traccia verifica se dietro i contributi isolati piccoli si nascondano contributi congiunti grandi (complementarietà) e fino a che profondità.

### Esperimenti a supporto (ordine di racconto)

**1. E5 — Il guadagno cresce con il gruppo, ma senza superadditività**
- *In breve.* Tenendo 1, 2, 3 o 4 patch, l'aiuto al modello cresce, ma meno della somma degli aiuti individuali. Già all'ottavo strato l'effetto è quasi nullo.
- *Dettagli.*
  - **Dati.** Rianalisi su CPU del run 530826: le stesse 200 domande e 199 immagini di E2, **senza OCR**.
  - **Disegno.** 8 quartetti per domanda e tutti i 16 sottoinsiemi di ciascuno, ai layer 0/8/16/24/28. 122.000 condizioni. Metrica: guadagno di probabilità del primo token rispetto al vuoto ([group_interactions/RESULTS.md](experiments/group_interactions/RESULTS.md)).
  - **Guadagni a K0.** 0,44 / 0,83 / 1,22 / 1,57 pp per 1–4 patch. Eccesso del quartetto sull'additività **−0,18 [−0,43; +0,03]** pp. A K8 i guadagni sono di circa 0,02 pp.
  - **Gruppi con guadagno congiunto > 5 e eccesso > 2 pp.** 21/1.600 a K0 (11 immagini), 1 a K8, 0 dopo. Fonte: [analysis/README.md](experiments/group_interactions/analysis/README.md).
- *Cosa aggiunge.* Pone il problema: la crescita del guadagno con la dimensione non prova la cooperazione. Serve un test su immagini nuove e sulla risposta generata.

**2. E18 — Su 200 immagini nuove i gruppi sono subadditivi e gli eventi rari**
- *In breve.* Abbiamo combinato 2, 4 o 8 finestre di 2×2 patch scelte a caso, a sette profondità. In media il gruppo vale meno della somma delle finestre. I gruppi che fanno rispondere giusto quando nessuna finestra da sola ci riesce compaiono in 14 immagini su 200 al primo strato e in nessuna al layer 20.
- *Dettagli.*
  - **Dati.** TextVQA con OCR, 200 immagini nuove (posizioni 201–400 del manifest mescolato).
  - **Gruppi.** 2 ordinamenti casuali di 8 finestre, annidati a 2/4/8 finestre (8/16/32 patch, pruning dal 94,4% al 98,6%).
  - **Layer.** 0, 1, 2, 4, 8, 16, 20.
  - **Metriche.** Primaria: massa delle risposte accettate (pesata come lo score TextVQA). Secondarie: primo token e score generato.
  - **Esecuzione.** Banda simultanea al 95% (10.000 bootstrap); 42.404 condizioni in 20 job ([PROTOCOL.md](experiments/window_interactions/PROTOCOL.md)).
  - **Interazione positiva media tra coppie (J⁺).** 0,540 pp a K0, con limite superiore simultaneo **1,104** (sopra la soglia di 1 pp); ≤ 0,18 pp da K1. Esito: **orizzonte delle interazioni "irrisolto"**.
  - **Gruppi di 8 finestre a K0.** Guadagno +11,13 pp di massa, eccesso **−3,91 [−6,77; −1,44]**.
  - **Immagini con evento sulla risposta generata (8 finestre).** **14, 9, 9, 4, 3, 1, 0** su 200 a K0/1/2/4/8/16/20. Wilson al 95% a K0: [4,2; 11,4]%; a K20: [0; 1,9]% (calcolo mio). Fonte: [RESULTS.md](experiments/window_interactions/RESULTS.md) e [curves.csv](experiments/window_interactions/results/curves.csv).
- *Cosa aggiunge.* La conclusione principale: in media niente superadditività, eventi rari e precoci. Il disegno non permette di dire se la cooperazione svanisce *dopo* i singoli.

**3. E14 + E16 — Un caso concreto, robusto alla precisione numerica**
- *In breve.* In alcune immagini due patch che da sole non bastano fanno rispondere correttamente "Lufthansa". Il fenomeno resiste ricalcolando tutto in precisione doppia.
- *Dettagli.*
  - **Dati.** 20 immagini già usate in E11, quindi **non nuove**.
  - **Disegno.** 6 quartetti per immagine, tutti i sottoinsiemi, layer 0/8/16/24/28, score generato ([joint_coding/PROTOCOL.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/joint_coding/PROTOCOL.md)).
  - **Eventi.** 8/120 quartetti a K0 su 4 immagini; 0 ai layer successivi.
  - **Caso Lufthansa.** Coppia [549, 573] con guadagni singoli +1,87 e +10,06 pp di massa e guadagno congiunto **+55,72 pp**. La coppia corregge la risposta, i singoli no ([ORIGINAL_FINDINGS.md](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/joint_coding/case_followup/ORIGINAL_FINDINGS.md)).
  - **E16 (precisione).** 8/8 eventi persistono in FP16 eager, 7/8 in FP32 ([comparison.json](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/joint_coding/case_followup/results/comparison.json)).
- *Cosa aggiunge.* Rende concreto il fenomeno e mostra che non è un artefatto numerico. Mostra anche perché "aiuto singolo nullo sullo score" non vuol dire "informazione nulla": il frammento da +10 pp di massa non bastava a cambiare la risposta.

**4. E25 — Quanto è frequente su immagini nuove**
- *In breve.* Su 100 nuove immagini abbiamo cercato in modo esaustivo i gruppi minimi di almeno tre finestre che migliorano la risposta. Li troviamo in 8 immagini su 100. Il meccanismo collegato, cioè il ripristino quando si blocca la lettura del prompt, compare in 1 sola immagine.
- *Dettagli.*
  - **Dati.** TextVQA con OCR, 100 immagini (seed 2026112103), escluse 880 precedenti.
  - **Disegno.** 2 gruppi casuali di 8 finestre per immagine; ricerca esaustiva dei sottoinsiemi minimi di almeno 3 finestre a K0 (51.030 sottoinsiemi per precisione); poi confronto a K1 con lettura ordinaria o bloccata. FP32 e FP16 ([PROTOCOL.md](experiments/window_interactions/restoration_replica/PROTOCOL.md)).
  - **Risultati.** 35 gruppi minimi comuni alle due precisioni, da **8/100 immagini** (Wilson [4,1; 15,0]%, calcolo mio). Ripristino concorde in **1/100** (Wilson [0,18; 5,45]%). Fonte: [summary.json](experiments/window_interactions/restoration_replica/results/summary.json).
- *Cosa aggiunge.* Dà una stima di frequenza indipendente da E18 e con un altro criterio (minimalità): qualche immagine su dieci, coerente con 14/200.

**Affidabilità: media per la subadditività, bassa per gli eventi e per l'orizzonte delle interazioni.**
- Il segno negativo dell'eccesso è coerente in tre disegni (E5, E6/E7, E18). Con 8 finestre l'IC esclude zero, ma dipende dalla scala di misura: E10 mostra un cambio di segno passando da probabilità a log-verosimiglianza ([measurement_validity/RESULTS.md](experiments/measurement_validity/RESULTS.md), caso 38048).
- Gli eventi sono pochi (14, 8, 4 immagini). Singoli casi **potrebbero dipendere dal caso** o dalla discretezza della decodifica greedy. E14 usa immagini già esplorate. La soglia di E18 non permette di localizzare un orizzonte delle interazioni.

---

## Considerazioni finali sulla qualità degli esperimenti

### Fedeltà della riproduzione

| Aspetto | Setup del paper (fonte) | Nostro setup (file) | Differenze | Impatto |
|---|---|---|---|---|
| Modello | LLaVA‑1.5‑7B (§3.1, Tab. 2); Qwen2.5‑VL‑7B (Tab. 1, §4.2); InternVL3.5‑8B (§14) | Solo LLaVA‑1.5‑7B rev. `4481d27`, CLIP rev. `ce19dc9` ([PROJECT_REVIEW §2](PROJECT_REVIEW_2026-11-16.md)) | Un modello su tre | Basso per la riproduzione, **alto** per la generalità |
| Codice | Repository ufficiale (link nell'abstract) | Commit `75909b2`, unica modifica `K=None` ([UPSTREAM.md](UPSTREAM.md)); `p_first` verificato contro il percorso upstream in 75 controlli ([window_groups README](https://github.com/Jacopogr/PruKen/blob/27f44114e465fbf55805f08b412eee7330563003/experiments/window_groups/results/2026-11-20/README.md)) | Nessuna sul calcolo verificato | Nessuno |
| Dataset e split | TextVQA, numero di campioni di Tab. 1–2 **non documentato**; §4.1: 200 campioni MME; §11: 1.000 per dataset | TextVQA validation, coorti di 200–400 immagini disgiunte. E2: domande uniformi su 5.000; dagli studi successivi una domanda per immagine (ID minimo) | Sottoinsiemi; regola di campionamento cambiata dopo E2 | **Alto** sui valori assoluti (il completo varia tra 56,10 e 64,05 nelle nostre coorti), basso sui contrasti appaiati |
| Secondo dataset | VQAv2 assente (§7 elenca 10 benchmark) | VQAv2 validation (E33, E37) ([vqav2/PROTOCOL.md](experiments/vqav2/PROTOCOL.md)) | Estensione, nessun riferimento nel paper | Nessuno sulla riproduzione |
| Prompt e OCR | **Non documentato** | Prompt OCR ufficiale dal question file upstream, `vicuna_v1` ([textvqa200/README](experiments/textvqa200/README.md)) | Ignota | Basso (completo −2,2 pp dal paper) |
| Decodifica e precisione | **Non documentato** (hardware A6000 solo per Tab. 3, §4.4) | Greedy, 1 beam, 128 token, FP16, FlashAttention 2; controlli FP32 in E13/E16/E23 | Ignota | Basso (E13: 12/13 risultati persistono in FP32) |
| Misura di informazione | Eq. 4–6: probabilità del primo token, singolo token contro solo testo (Eq. 2, 5) | A identica (stessa regola `encode(...)[0]`); unità = finestra 2×2 come in `cal_info/textvqa.sh` ([UPSTREAM_METRIC_AUDIT](experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md)) | Finestra invece di token (come il codice upstream) | Basso |
| Scelta della risposta di riferimento | **Non documentato** | Moda delle risposte normalizzate, spareggio lessicografico ([vqav2/PROTOCOL.md](experiments/vqav2/PROTOCOL.md)); varianti di grafia nostre | Possibile scelta diversa | Medio per la traccia A |
| Metrica di sequenza | §12, Fig. 14: probabilità media dei token veri lungo la sequenza **generata** | C: massa congiunta di due grafie con EOS, **teacher‑forced** ([criterion_budget/PROTOCOL.md](experiments/criterion_budget/PROTOCOL.md)) | Definizione diversa | **Alto** per il confronto con il §12 |
| Pruning per informazione | §3.3, Fig. 6: rimozione dei token a bassa informazione, layer 10 nell'esempio, 72/144 token, MME e TextVQA; numero di campioni non documentato | E27: K0/K3, 4/72/144 patch, ordinamento di 144 finestre + argsort upstream | Layer 3 invece di 10 | Medio |
| Ibrido DivPrune+Random | Tab. 5: rapporti 0,49 → 0,07 al layer 20 (blocco 192); 0,17 → 0,02 (blocco 64) | 284 → 38 al layer 20 (script ufficiale) ([textvqa200/README](experiments/textvqa200/README.md)); blocco 64 non eseguito | Corrispondenza solo per il blocco 192 | **Alto** sul valore (−4,5 pp), non spiegato |
| Rimozione totale (VTW) | Tab. 5: layer 21 (LLaVA); Fig. 8–9 per layer | Vuoto a K3/12/20/24 (E32); DivPrune+VTW non eseguito | Manca il braccio del paper | Medio |
| Seed e varianza | **Non documentati** per Random; nessun IC | 3 seed per Random; IC bootstrap per immagine; una run per condizione | Noi stimiamo la varianza tra immagini, il paper no | Basso (a nostro favore) |
| Valutazione | **Non documentata** | Evaluator TextVQA vendorizzato; VQAEval ufficiale | Ignota | Basso |
| Indicizzazione dei layer | **Non documentata** (0‑ o 1‑based) | "Prima del blocco K", 0‑based ([window_interactions/PROTOCOL.md](experiments/window_interactions/PROTOCOL.md)) | Possibile ±1 | Basso |

### Qualità complessiva

1. **Variabilità tra coorti più grande di quanto dicono i singoli IC.** Il modello completo va dal 56,10% (E2) al 64,05% (E11) su campioni di 200–400 immagini. Il contrasto C−B a K3/72 vale +4,14 in una coorte e +0,40 in un'altra (p = 0,012). Ne risentono di più la *spiegazione* della traccia A e lo scarto di E2 rispetto al paper. Il fatto principale di A regge, perché replicato in quattro coorti.
2. **Metrica discreta con molti pareggi.** L'85–97% delle immagini dà lo stesso score nei due bracci (E27: 293/336; E33: 387/400), quindi ogni effetto poggia su 10–40 immagini. Su VQAv2 il 70% del vantaggio viene da 36 casi (E34, post hoc). Ne risentono A (numeri) e B (equivalenza a K24, E37 con IC ±7,7 pp).
3. **Selettori oracolo, come nel §3.3 del paper.** I confronti A, B e C misurano quanto una metrica identifica i token utili alla risposta, non la qualità di un metodo di pruning utilizzabile. L'unico selettore senza annotazioni (E35) imita male i suoi insegnanti (Spearman 0,12–0,15, [summary.json](experiments/learned_selector/results/summary.json)), quindi il suo risultato nullo non dice nulla sulla rilevanza pratica di A.
4. **Differenze di implementazione nei punti di confronto con il paper.** Metrica di sequenza diversa dal §12, layer 3 invece di 10, ibrido −4,5 pp senza causa nota, DivPrune+VTW non eseguito. Ne risentono la formula "ridimensiona il §12" (A) e la replica quantitativa di Tab. 2 (B).
5. **Riuso esplorativo dei dati iniziali.** E3–E8 ed E5 usano le stesse 200 domande di E2; E10 ed E14 usano immagini già esplorate; E28 ed E34 sono analisi post hoc. Ne risente soprattutto la traccia C, che per questo poggia su E18 ed E25 (immagini nuove) per le stime di frequenza.
