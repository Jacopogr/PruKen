# Codex conversation

## User

# Ruolo
Sei un ricercatore senior in computer vision con esperienza da revisore per conferenze di primo livello (CVPR, ICCV, NeurIPS). Devi analizzare in modo critico i risultati sperimentali di un progetto di ricerca e trasformarli in una storia sperimentale essenziale, riproducibile e difendibile, adatta a una presentazione orale di 7–10 minuti.

# Contesto
- Paper di riferimento: When Token Pruning is Worse than Random: Understanding Visual Token Infromation in VLLMs
- Repository (nella cartella corrente):  Contiene codice, configurazioni, log e risultati degli esperimenti svolti.
- Obiettivo del progetto: Estendere il paper / ablation
- Pubblico della presentazione: commissione d'esame
- Vincolo: presentazione orale di massimo 10 minuti.

# Fonti e regole sulle prove
1. Le sole fonti sperimentali valide sono il paper e la repository. Altri paper online possono essere utilizzati per comparazione o riferimenti metodici
2. Per ogni dato riportato indica da dove viene: per il paper la sezione, tabella o figura; per la repository il percorso del file (e la run, la riga o la colonna se serve).
3. Tieni sempre separati: (a) ciò che afferma il paper, (b) ciò che mostrano i nostri esperimenti, (c) le tue deduzioni. Etichetta le deduzioni come tali.
4. Se il paper e la repository non concordano (es. metriche non riprodotte), dillo esplicitamente e quantifica lo scarto. Non forzare un accordo tra i due.
5. Se un risultato è incompleto, ambiguo o mancante (run interrotta, un solo seed, log assente), dichiaralo invece di colmare il vuoto.

# Procedura
Segui le fasi in quest'ordine. Esplora tutta la repository prima di scrivere l'analisi.

**Fase 1 — Ricognizione.** Leggi il paper ed esplora la repository. Ricostruisci l'elenco completo degli esperimenti realmente svolti (cartella experiments). Per ciascuno indica: obiettivo, setup (dataset e split, modello, iperparametri rilevanti, baseline), metriche, numero di run o seed, risultato.

**Fase 2 — Premesse.** Esplicita il problema affrontato, le ipotesi (del paper e/o del progetto) e le domande di ricerca a cui gli esperimenti devono rispondere.

**Fase 3 — Collegamento tra conclusioni e prove.** Elenca le conclusioni che i risultati permettono di trarre. Per ciascuna indica quali esperimenti la sostengono, quanto è forte il sostegno (forte / moderato / debole) e perché.

**Fase 4 — Classificazione degli esperimenti.** Assegna ogni esperimento a una categoria e motiva la scelta:
- *Essenziale*: senza di esso almeno una conclusione resta senza sostegno.
- *Di supporto*: rafforza una conclusione già sostenuta da un esperimento essenziale. Va nelle slide di riserva o nelle risposte alle domande, non nella presentazione principale.
- *Rimovibile*: ridondante, non conclusivo o non legato a nessuna conclusione.
- *Problematico*: debole sul piano del metodo (confronto non equo, possibile leakage, varianza non stimata). Indica se va corretto o escluso.

Prova di controllo: per ogni esperimento chiediti "se lo togliessi, quale conclusione cadrebbe?". Se la risposta è "nessuna", non è essenziale.

**Fase 5 — Difendibilità.** Sull'insieme minimo di esperimenti essenziali verifica:
- equità dei confronti (stesso budget di calcolo, stessi dati, stesso preprocessing);
- varianza e significatività (seed multipli, intervalli di confidenza);
- adeguatezza delle metriche;
- rischio di leakage o di overfitting sul test set;
- ablation mancanti e limiti di generalizzazione.

**Fase 6 — Esperimenti proposti.** Dividili in due gruppi, al massimo 3 per gruppo:
- *Per chiudere la ricerca*: colmano lacune che oggi indeboliscono una conclusione.
- *Per estendere la ricerca*: nuove direzioni plausibili.

Per ciascuno indica: ipotesi, setup minimo, metrica, esito atteso, come cambierebbe le conclusioni e costo stimato (basso / medio / alto). Ordinali per rapporto impatto/costo.

# Formato dell'output (in italiano)
1. **Sintesi in 5 righe**: premesse e conclusioni principali, prima di qualsiasi dettaglio.
2. **Premesse e domande di ricerca.**
3. **Tabella degli esperimenti**: ID | Obiettivo | Setup chiave | Metrica | Risultato (con fonte) | Categoria | Motivazione.
4. **Collegamento tra conclusioni e prove.**
5. **Difendibilità**: punti deboli, domande previste e risposte.
6. **Esperimenti proposti.**
7. **Assunzioni e lacune**: cosa hai dovuto supporre e quali informazioni mancavano.

Sii esaustivo nelle motivazioni ma selettivo negli esperimenti: meglio un insieme piccolo e solido che uno ampio e fragile. Evita frasi generiche: ogni affermazione deve rimandare a un dato o a un file.

## Assistant

Parto dall’inventario della repository e dal paper. Per distinguere le run concluse dalle configurazioni soltanto previste, controllerò anche log, conteggi dei campioni e script che calcolano le metriche.

## Activity

    Searched the web for When Token Pruning is Worse than Random Understanding Visual Token Information in VLLMs paper arxiv

## Activity

    $ cat EXPERIMENTS_SUMMARY.md; ls experiments; ls artifacts; rg --files experiments | sort > /tmp/pruk-files-review; wc -l /tmp/pruk-files-review; ls third_party; cat README.md UPSTREAM.md
    # PruKen — Riepilogo degli esperimenti
    
    Aggiornato al 21 novembre 2026.
    
    **Domanda di ricerca.** Quando più token visivi, ciascuno poco utile da solo, cambiano la risposta se usati insieme? Il progetto studia come l'effetto dipenda dal layer del decoder, dal contesto visivo mantenuto e dalla metrica usata per valutarlo.
    
    Gli esperimenti usano LLaVA-1.5-7B su TextVQA. Un *quartetto* è un gruppo di quattro patch visive. L'intervento al layer `K` avviene prima del blocco `K`. I punti percentuali (pp) di probabilità misurano l'effetto sulla probabilità assegnata al riferimento. I pp di score TextVQA misurano la variazione del credito ufficiale della risposta generata. Nei confronti con OCR, il testo OCR ufficiale resta nel prompt.
    
    | # | Esperimento | Motivazione | In cosa consisteva | Esito |
    |---|---|---|---|---|
    | 1 | **Smoke test su 20 domande** | Verificare sul cluster l'intera pipeline, dal caricamento del modello alla valutazione. | Con OCR, confronto fra modello completo e DivPrune + Random con tre semi. 80 risposte generate. | Pipeline verificata. Score **41,0%** per il modello completo e **51,5%, 46,5%, 46,5%** per i tre semi. [Risultati](experiments/textvqa20/RESULTS.md) |
    | 2 | **Baseline su 200 domande** | Misurare l'effetto di DivPrune e della successiva rimozione casuale. | 200 domande su 199 immagini, OCR, 1.000 risposte. Modello completo con 576 patch, DivPrune con 284 e DivPrune + Random da 284 a 38. | Score **56,10%** completo, **53,25%** DivPrune e **51,42%** DivPrune + Random in media su tre semi. La seconda rimozione costa in media **1,83 pp di score** rispetto a DivPrune. [Risultati](experiments/textvqa200/RESULTS.md) |
    | 3 | **Interazioni tra coppie con OCR** | Cercare coppie utili insieme anche quando ciascuna patch incide poco da sola. | 16 coppie per domanda sui layer 0, 8, 16, 24 e 28. Si confrontano insieme vuoto, singoli e coppia sulla probabilità del primo token. | **0 su 16.000 osservazioni coppia/layer** soddisfano tutte le soglie fissate per singoli deboli, guadagno congiunto e interazione. Al layer 0 si osservano interazioni positive anche marcate con singoli già utili. |
    | 4 | **Quartetti locali e dispersi senza OCR** | Verificare se quattro patch rivelano effetti che sfuggono alle coppie. | Otto quartetti per domanda a cinque layer, con tutti i 16 sottoinsiemi. Il testo OCR è escluso dal prompt. | **Zero eventi** secondo il criterio prefissato di singoli deboli e gruppo forte. In un caso al layer 0 il gruppo guadagna **12,36 pp di probabilità** e la somma dei singoli è **4,59 pp**. |
    | 5 | **Effetto della dimensione del gruppo** · rianalisi della riga 4 | Distinguere la crescita del guadagno di gruppo dalla superadditività. | Si confrontano tutti i singoli, le coppie, le triple e i quartetti degli stessi gruppi, senza selezionare i sottoinsiemi migliori. | Al layer 0 il guadagno medio cresce da **0,44** a **0,83**, **1,22** e **1,57 pp di probabilità**. Per il quartetto l'eccesso medio sulla previsione additiva è **−0,18 pp** (IC 95% **[−0,43, +0,03]**). |
    | 6 | **Somiglianza e diversità senza OCR** | Capire se la relazione tra le patch aiuta a scegliere un quartetto utile. | Quartetti casuali, locali 2×2, simili e diversi per rappresentazione, sugli stessi esempi e a cinque layer. | Al layer 0 i diversi guadagnano **4,63 pp di probabilità**, i casuali **1,58 pp**. L'effetto dei diversi è **1,55 pp sotto** la somma dei singoli. Il vantaggio si attenua in profondità. |
    | 7 | **Replica con OCR degli stessi quartetti** | Verificare la sensibilità del confronto alla disponibilità di OCR nel prompt. | Stesse immagini, stessi quartetti e stessi layer della riga 6, con OCR ufficiale. | Al layer 0 i diversi guadagnano **4,29 pp di probabilità**, i casuali **1,38 pp**. L'eccesso dei diversi rispetto alla somma dei singoli è **−1,38 pp**. Il vantaggio iniziale compare con e senza OCR. |
    | 8 | **Attenzione alla domanda e stessa parola OCR** | Verificare se la relazione con la domanda o con una parola visibile aiuta a selezionare patch utili. | Quartetti scelti per attenzione dalla domanda, per attenzione e diversità o per appartenenza alla stessa parola OCR. Per quest'ultimo confronto erano eleggibili 89 immagini. | Al layer 0, **+5,79 pp di probabilità** per i quartetti scelti per attenzione, **+1,38 pp** per i casuali. Sulle 89 immagini eleggibili, stessa parola e casuale ottengono **+1,64** e **+1,54 pp**. Due eventi a soglia compaiono sulla stessa immagine e riguardano il token `▁`. |
    | 9 | **Audit di tokenizzazione e padding** · analisi della riga 8 | Capire che cosa misurassero i due eventi e dove cadessero le patch scelte dall'attenzione. | Si ispezionano il primo token dei riferimenti e la posizione delle patch rispetto ai bordi dell'immagine. | **41/200** riferimenti esplorativi iniziano con il solo marcatore SentencePiece `▁`. Il **50,4%** dei centri delle patch scelte per attenzione cade nel padding, contro il **24,5%** dei casuali. |
    | 10 | **Calibrazione delle metriche su 40 immagini** | Verificare se l'aumento della probabilità del primo token corrisponda a una risposta migliore. | 20 immagini già esplorate con riferimento iniziante per `▁` e 20 con altro token. Si confrontano primo token, sequenza e score generato. Il caso della riga 8 è analizzato separatamente. | Nel sottogruppo `▁`, al layer 0 i quartetti scelti per attenzione guadagnano **28,46 pp di probabilità** sul primo token e **0,00 pp medi di score TextVQA**. Nel caso della riga 8 entrambi i quartetti producono risposte con score zero. |
    | 11 | **Conferma della metrica su 200 immagini nuove** | Stabilire quale metrica scelga il quartetto che fa generare la risposta migliore. | Al layer 0, ciascun criterio sceglie uno degli stessi sei quartetti da conservare. Confronto prefissato tra probabilità del primo token e probabilità aggregata delle varianti, pesata con lo score TextVQA. Entrambi i criteri usano le annotazioni. | **46,95% contro 41,10%** di score, differenza appaiata **+5,85 pp** (IC 95% **[+2,85, +9,30]**). **13** immagini migliorano, **187** pareggiano e **0** peggiorano. È il risultato confermato sulla scelta della metrica in questo confronto diagnostico. |
    | 12 | **Ablation di sequenza, EOS, maiuscole e pesi** · rianalisi della riga 11 | Capire quali componenti contribuiscano alla qualità della selezione. | Si cambia il criterio di scelta sugli stessi output, aggiungendo sequenza canonica, token di fine risposta (EOS), varianti ortografiche e pesi ufficiali. | Score **41,10%** col primo token, **43,95%** con la sequenza canonica, **44,95%** con EOS, **46,80%** includendo anche la variante con iniziale maiuscola e **46,95%** col criterio completo. Formato e terminazione contribuiscono all'esito. |
    | 13 | **Robustezza numerica della selezione** | Verificare se il risultato dipenda dalla precisione o dall'implementazione dell'attenzione. | Confronto tra FP16 FlashAttention, FP16 eager e FP32 eager su 20 immagini scelte per ID e, in un gruppo separato, sui 13 miglioramenti osservati nella riga 11. | Nelle 20 immagini i selettori pareggiano sullo score in tutti i profili. Dei 13 miglioramenti selezionati **12 persistono in FP32**, mentre uno diventa un pareggio. |
    | 14 | **Complementarietà nella risposta generata** · pilot | Cercare gruppi che migliorano la risposta quando nessun membro la migliora da solo. | 20 immagini già studiate, sei quartetti per immagine, tutti i sottoinsiemi e cinque layer. Il riferimento è il punteggio con insieme visivo vuoto al layer d'intervento. | **8 quartetti su 120 al layer 0**, su **4 immagini**, migliorano lo score mentre nessun singolo lo migliora. Tutti gli eventi osservati sono al layer 0. Sono casi esplorativi. |
    | 15 | **Sottoinsiemi minimi** · rianalisi della riga 14 | Stabilire quante patch servano per raggiungere lo score del quartetto. | Si ispezionano tutte le coppie e le triple degli otto quartetti positivi. | In FP16 **in sei casi basta una coppia e in due serve una tripla**. Nel caso *Lufthansa* una patch aumenta la probabilità delle risposte accettate, mentre una coppia riesce anche a correggere la risposta generata. |
    | 16 | **Controllo FP32 della complementarietà** | Verificare la stabilità degli eventi e della dimensione minima dei gruppi. | Sulle quattro immagini interessate si ripetono tutti i quartetti candidati e i loro sottoinsiemi in FP16 eager e FP32 eager, con generazione effettiva. | **8/8** eventi persistono in FP16 eager e **7/8** in FP32. Ognuna delle quattro immagini mantiene almeno un evento. *Absinthe* richiede ancora una tripla. |
    | 17 | **Rimozione di quartetti da contesti DivPrune** · pilot | Capire se la rimozione congiunta danneggi la risposta quando restano disponibili molti token. | Stesse 20 immagini, sei quartetti candidati per immagine e tutte le loro rimozioni parziali e complete. Contesti da 72 e 144 token, layer 0 e 20. Il confronto principale a **144 token, layer 20** usa il primo token e le varianti pesate per stimare la somma dei contributi individuali isolati. La media delle sei rimozioni complete è il riferimento uniforme. | Run V100 FP16/eager `550693` completato e audit superato su **8.320 condizioni**. Nel confronto principale entrambi i criteri ottengono **60,50%** contro **59,33%** dell'uniforme. Scelgono gruppi diversi su **14/20 immagini**, ma lo score è uguale su tutte le 20. Solo **1/20** immagini presenta score diversi tra le sei rimozioni candidate. Al layer 20 si osservano **zero** casi di calo dello score con rimozioni singole invariate. Al layer 0 se ne osservano **3 con 72 token** e **2 con 144**. |
    | 18 | **Finestre di 2×2 patch su 200 immagini nuove** | Misurare guadagno e complementarietà in funzione della profondità e delle dimensioni del gruppo. | Due gruppi casuali annidati di 2, 4 e 8 finestre per immagine a sette profondità. | Per le coppie l’interazione positiva media scende da 0,54 pp di massa al layer 0 a 0,11 al layer 1. Con otto finestre si osservano eventi di complementarietà generata su 14 immagini. La soglia prespecificata lascia irrisolto l’orizzonte. [Risultati](experiments/window_interactions/RESULTS.md) |
    | 19 | **Sottoinsiemi dei gruppi di otto finestre** | Determinare quante finestre bastano per migliorare la risposta. | Tutti i 256 sottoinsiemi per ciascuno dei 15 gruppi selezionati, in due precisioni. | Su sette immagini servono almeno tre finestre, con minimi di tre in quattro casi, quattro in due e cinque in uno. [Risultati](experiments/window_interactions/minimal_subsets/results/RESULTS.md) |
    | 20 | **Combinazioni minime ai due lati del primo blocco** | Capire se la stessa configurazione resta necessaria. | 22 combinazioni minime comuni ai due profili e loro sottoinsiemi, su sette immagini. | Dopo il primo blocco 0/22 restano minime. Tre migliorano ancora il vuoto, ma anche un loro sottoinsieme lo migliora. [Risultati](experiments/window_interactions/first_block/results/RESULTS.md) |
    | 21 | **Lettura delle finestre bersaglio da parte del prompt** | Verificare il ruolo della lettura precoce di quelle specifiche regioni. | Maschera sulle finestre bersaglio, su un gruppo di controllo traslato o attenzione ordinaria. | Al layer 1 nessuna delle 22 combinazioni recupera la minimalità. La differenza di guadagno bersaglio meno controllo è −0,057 pp di massa in FP32. [Risultati](experiments/window_interactions/prompt_read/results/RESULTS.md) |
    | 22 | **Accesso del prompt e della risposta a tutta l’immagine** | Identificare il percorso da cui dipende il vantaggio di un blocco di visione. | Quattro combinazioni di accesso alle chiavi visive, più rimozione fisica al layer 0, sui sette casi selezionati. | Bloccare solo il prompt porta lo score medio dal 42,86% all’8,57%. Bloccare solo la risposta conserva tutte e sette le sequenze ordinarie. [Risultati](experiments/window_interactions/visual_access/results/RESULTS.md) |
    | 23 | **Replica indipendente dei percorsi di accesso visivo** | Verificare se la lettura del prompt incida più di quella della risposta su immagini scelte prima dell’inferenza. | 100 immagini TextVQA con OCR disgiunte dagli studi di intervento precedenti, cinque condizioni per immagine in FP32 e FP16. Contrasti appaiati e due esiti coprimari. | Bloccare il prompt comporta una perdita media aggiuntiva di **8,54 pp di massa pesata** (IC 97,5% [4,58; 13,01]) e **2,80 pp di score** (IC 97,5% [−5,70; 11,60]). Nello score 11 immagini favoriscono la lettura del prompt, 7 quella della risposta e 82 pareggiano. Il criterio congiunto di conferma resta insoddisfatto. [Risultati](experiments/visual_access_confirmation/results/RESULTS.md) |
    | 24 | **Ripristino della minimalità dopo il primo blocco** | Verificare se la lettura precoce del prompt cambia quante finestre servono per migliorare la risposta. | Stessi 22 gruppi minimi al layer 0 su sette immagini selezionate. Al layer 1 si conservano tutti i loro sottoinsiemi, con lettura visiva del prompt ordinaria o bloccata nel primo blocco. | Con lettura ordinaria **0/22** sono minimi. Bloccandola, **5/22** tornano minimi su **2/7 immagini** in entrambe le precisioni. Quattro sono sulla stessa immagine. Degli altri gruppi, otto migliorano anche con un sottoinsieme e nove non superano il vuoto. [Risultati per immagine e risposte generate](experiments/window_interactions/minimality_restoration/results/RESULTS.md) |
    | 25 | **Replica prospettica del ripristino** | Stimare quanto spesso la lettura visiva precoce cambia la minimalità di un gruppo su immagini nuove. | 100 immagini, due gruppi casuali di otto finestre per immagine. Ricerca dei sottoinsiemi minimi di almeno tre finestre al K0 e confronto degli stessi gruppi al K1 con lettura ordinaria o bloccata, in FP32 e FP16. | Ripristino concorde su **1/100 immagini** (IC 95% Wilson da 0,18% a 5,45%). I 35 gruppi minimi comuni al K0 provengono da otto immagini. Una tripletta recupera la minimalità su una di queste otto. [Risultati](experiments/window_interactions/restoration_replica/results/RESULTS.md) |
    
    ## Riferimenti nel checkout di ricerca
    
    I percorsi seguenti identificano i protocolli e gli export nel checkout di ricerca del 18 novembre 2026. La tabella riporta i risultati anche per chi consulta il solo riepilogo.
    
    | Righe | Percorsi nel checkout |
    |---|---|
    | 3–5 | `experiments/token_interactions/RESULTS.md`, `experiments/group_interactions/RESULTS.md`, `experiments/group_interactions/analysis/README.md` |
    | 6–7 | `experiments/representation_groups/RESULTS.md`, `experiments/representation_groups_ocr/RESULTS.md` |
    | 8–10 | `experiments/semantic_groups/RESULTS.md`, `experiments/measurement_validity/RESULTS.md` |
    | 11–13 | `experiments/measurement_confirmation/PROTOCOL.md`, `experiments/measurement_confirmation/RESULTS.md`, `experiments/measurement_confirmation/ABLATIONS.md`, `experiments/measurement_confirmation/STUDY_SUMMARY.md` |
    | 14–16 | `experiments/joint_coding/PROTOCOL.md`, `experiments/joint_coding/STATUS.md`, `experiments/joint_coding/case_followup/ORIGINAL_FINDINGS.md`, `experiments/joint_coding/case_followup/STATUS.md` |
    | 17 | `experiments/contextual_removal/PROTOCOL.md`, [risultati e audit del run V100](experiments/contextual_removal/RESULTS.md) |
    
    Nelle righe 18–21 una finestra contiene quattro patch. I gruppi di 2, 4 e 8 finestre conservano rispettivamente 8, 16 e 32 patch.
    contextual_removal
    group_interactions
    joint_coding
    measurement_confirmation
    measurement_validity
    representation_groups
    representation_groups_ocr
    semantic_groups
    textvqa20
    textvqa200
    textvqa400
    token_interactions
    visual_access_confirmation
    window_interactions
    TextVQA_0.5.1_val.json
    TextVQA_Rosetta_OCR_v0.2_val.json
    analysis-env
    analysis-environment.txt
    analysis-install.log
    clip-card.md
    contextual-removal-550028.hpc3-head1.unitn.it
    contextual-removal-550401.hpc3-head1.unitn.it
    contextual-removal-550415.hpc3-head1.unitn.it
    contextual-removal-550693.hpc3-head1.unitn.it
    environment-freeze.txt
    eval.zip
    evidence-score-check.log
    flash-attention-readme.md
    flash-download.log
    flash-install.log
    flash-release.json
    flash-wheel.sha256
    flash_attn-2.5.9.post1+cu122torch2.1cxx11abiFALSE-cp311-cp311-linux_x86_64.whl
    gpu-probes
    groups-noocr-explore-530826.hpc3-head1.unitn.it
    groups-noocr-probe-530822.hpc3-head1.unitn.it
    hf-cache
    images
    images-download.log
    install.log
    interactions-explore-530759.hpc3-head1.unitn.it
    interactions-probe-530750.hpc3-head1.unitn.it
    joint-cases-543173.hpc3-head1.unitn.it
    joint-coding-main-541535.hpc3-head1.unitn.it
    joint-coding-probe-540406.hpc3-head1.unitn.it
    joint-coding-submit-540417.hpc3-head1.unitn.it
    matplotlib-cache
    measurement-confirmation
    measurement-confirmation-200-538449.hpc3-head1.unitn.it
    measurement-confirmation-probe-538444.hpc3-head1.unitn.it
    measurement-robustness-539987.hpc3-head1.unitn.it
    measurement-robustness-539989.hpc3-head1.unitn.it
    measurement-validity-calibration-536201.hpc3-head1.unitn.it
    measurement-validity-probe-535821.hpc3-head1.unitn.it
    measurement-validity-probe-535843.hpc3-head1.unitn.it
    model-card.md
    models
    models-download.log
    models.json
    pilot200-524306.hpc3-head1.unitn.it
    pilot200-524559-submission.json
    pilot200-524559.hpc3-head1.unitn.it
    pilot200-cancelled-pbs.txt
    pilot200-submission-status.txt
    probe-failed-pbs.txt
    probe-success-pbs.txt
    probe.txt
    questions.jsonl
    representation-groups-explore-530920.hpc3-head1.unitn.it
    representation-groups-ocr-explore-531007.hpc3-head1.unitn.it
    representation-groups-ocr-probe-531006.hpc3-head1.unitn.it
    representation-groups-probe-530919.hpc3-head1.unitn.it
    run-514037.hpc3-head1.unitn.it
    semantic-groups-explore-533941.hpc3-head1.unitn.it
    semantic-groups-probe-533584.hpc3-head1.unitn.it
    size-analysis.log
    subset.jsonl
    textvqa200
    train_val_images.zip
    visual-access-confirmation
    window-first-block
    window-prompt-read
    window-restoration
    window-restoration-replica
    window-study
    window-subsets
    window-visual-access
    496 /tmp/pruk-files-review
    information-horizon
    # PruKen
    
    Advanced Computer Vision course project studying visual token pruning and the
    information horizon in vision-language models.
    
    ## Research question
    
    The [window interaction experiment](experiments/window_interactions/PROTOCOL.md) treats each 2×2 window of visual patches as one
    unit and combines 2, 4 or 8 windows (8, 16 or 32 patches). Does the benefit
    of combining windows fade earlier in the decoder than the task utility of
    the individual windows?
    
    | Evidence from the completed patch-level studies | Implication for the window experiment |
    |---|---|
    | Across groups of 1–4 patches, mean first-token probability gain grew with group size at layer 0. Quartets gained 1.57 percentage points against an additive prediction of 1.76. The average gains were already small at layer 8. | Measure both group utility and its excess over the sum of individual window contributions. Sample early layers more densely. |
    | On 200 fresh images, choosing a quartet using score-weighted answer variants improved generated TextVQA score by 5.85 percentage points over first-token selection at layer 0 (paired 95% interval 2.85 to 9.30). | Use the metric comparison to motivate the readout and also evaluate generated answers. |
    | On 20 previously explored images, 8 of 120 quartets improved the generated score at layer 0 while no singleton improved it. The events occurred on four images and seven persisted in a targeted FP32 check. | Test whether complementarity also occurs **between windows**, and report how many independent images exhibit it. |
    
    ### Results and figures
    
    | Study | Evidence to inspect |
    |---|---|
    | Group size and decoder depth | [Size–depth figure](experiments/group_interactions/analysis/size_depth.png) · [Matched subset analysis and data](experiments/group_interactions/analysis/README.md) |
    | Choice of measurement on new images | [Primary comparison and depth figure](experiments/measurement_confirmation/results200/oracle_comparison.png) · [Results and paired interval](experiments/measurement_confirmation/RESULTS.md) · [Ablations and precision checks](experiments/measurement_confirmation/STUDY_SUMMARY.md) |
    | Complementarity in generated answers | [Pilot design](experiments/joint_coding/PROTOCOL.md) · [Minimal successful subsets](experiments/joint_coding/case_followup/ORIGINAL_FINDINGS.md) · [FP32 comparison](experiments/joint_coding/case_followup/results/comparison.json) |
    | Deleting quartets with visual context | [V100 pilot outcomes](experiments/contextual_removal/RESULTS.md) · [Frozen protocol](experiments/contextual_removal/PROTOCOL.md) |
    
    The horizon for interactions between 2×2 windows remains an open question.
    The Italian [experiment inventory](EXPERIMENTS_SUMMARY.md) also describes earlier exploratory work.
    The links above lead to results that can be inspected without GPU access.
    Inference requires the model, images and OCR assets described in the baseline setup.
    
    ## Official baseline
    
    The official Information-Horizon implementation is vendored in
    [`third_party/information-horizon/`](third_party/information-horizon/), pinned to
    commit [`75909b2`](https://github.com/YahongWang1/Information-Horizon/commit/75909b2936a13d7214e83514f0bc0cb9cc91139e).
    
    See [UPSTREAM.md](UPSTREAM.md) for the exact version, import details and license.
    The upstream [README](third_party/information-horizon/README.md) contains the
    original preparation and evaluation instructions.
    
    ## Working with the imported code
    
    The original instructions assume the upstream directory is the working directory.
    From the PruKen repository root, use:
    
    ```bash
    cd third_party/information-horizon
    ```
    
    Before running evaluations on the UniTN HPC cluster, configure the environment,
    model and dataset locations. The upstream shell scripts contain absolute paths
    that need to be adapted to the cluster. The first TextVQA GPU baseline is validated; see
    [`RESULTS.md`](experiments/textvqa20/RESULTS.md).
    
    The first milestone is complete: the full model and DivPrune + Random were run
    on 20 TextVQA examples, recording outputs, runtime and memory usage.
    
    ## TextVQA smoke-test baseline
    
    See [`experiments/textvqa20/README.md`](experiments/textvqa20/README.md) for the
    20-example protocol, environment setup, PBS submission, provenance and runtime
    checks. The sample IDs and original OCR prompts are recorded in
    [`subset.json`](experiments/textvqa20/subset.json). Large assets and run artifacts
    are kept locally under `artifacts/` (ignored by Git).
    
    For step-by-step checkpoint and dataset downloads, see the
    [Data download guide](experiments/textvqa20/DATA_DOWNLOAD.md).
    
    The [versioned baseline evidence](experiments/textvqa20/results/2026-11-13/README.md)
    includes all 80 answers, individual measurements and provenance; no model weights
    or image files are included.
    
    ## TextVQA-200 pilot
    
    The [200-question pilot](experiments/textvqa200/README.md) uses a fixed random
    sample to compare the full model, DivPrune alone and DivPrune + Random with
    three seeds. It has separate data and outputs from the verified 20-question
    baseline. See the pilot guide for preparation, PBS submission and validation.
    
    The [verified pilot results](experiments/textvqa200/RESULTS.md) are available:
    1,000 answers across five runs on 200 questions, completed on 2026-11-15.
    # Upstream source
    
    PruKen vendors the official implementation of *When Token Pruning is Worse than
    Random: Understanding Visual Token Information in VLLMs* by Yahong Wang et al.
    
    | Field | Value |
    | --- | --- |
    | Repository | https://github.com/YahongWang1/Information-Horizon |
    | Source branch at import | `main` |
    | Commit | `75909b2936a13d7214e83514f0bc0cb9cc91139e` |
    | Git tree | `3dfca14664f976e8f6606215c07cea1ad278c9a4` |
    | Upstream commit date | `2026-05-27T21:33:24+08:00` |
    | Import date | 2026-11-13 |
    | Destination | `third_party/information-horizon/` |
    | Tracked files imported | 140 |
    | License | Apache-2.0, see [upstream LICENSE](third_party/information-horizon/LICENSE) |
    
    ## Import method
    
    The import copies every tracked file from the commit above, preserving file
    contents and executable permissions. Git repository metadata is excluded.
    The imported files are tracked directly by PruKen, so a normal clone includes
    the source snapshot.
    
    The baseline import makes no modifications to upstream files. The original
    README, license, citations, acknowledgments and copyright headers are retained.
    Future PruKen changes should be recorded in separate commits, with modification
    notices in changed upstream files where required by the upstream license.
    
    [Browse the pinned source](https://github.com/YahongWang1/Information-Horizon/tree/75909b2936a13d7214e83514f0bc0cb9cc91139e)
    
    ## Verification scope
    
    Import verification compares all tracked paths, bytes and executable permissions
    against the pinned upstream snapshot. It checks source integrity only. Model
    inference and dependency compatibility require validation on the project GPU.
    
    ## Local baseline adaptation (2026-11-13)
    
    `llava/model/language_model/modeling_llama_self.py` initializes `K = None`
    before the optional pruning configuration, allowing full-model inference without
    an unbound-local error. The added comment identifies this local modification.
    The experiment harness in `experiments/textvqa20/` verifies the existing offset
    35 and retained token counts without changing the upstream pruning algorithms.
    ✓ • 311ms

## Activity

    Opened https://openaccess.thecvf.com/content/CVPR2026/papers/Wang_When_Token_Pruning_is_Worse_than_Random_Understanding_Visual_Token_CVPR_2026_paper.pdf

## Activity

    $ cat experiments/textvqa{20,200}/RESULTS.md experiments/textvqa400/{README.md,results/2026-11-18/README.md}; cat experiments/window_interactions/RESULTS.md experiments/window_interactions/*/results/RESULTS.md experiments/visual_access_confirmation/results/RESULTS.md
    # Verified baseline — 2026-11-13
    
    PBS job `514037.hpc3-head1.unitn.it` completed with exit status 0 on
    `hpc3-g06-n01.unitn.it`. All 80 answers and measured results are available in the
    [versioned evidence bundle](results/2026-11-13/README.md). Original artifacts remain
    in `artifacts/run-514037.hpc3-head1.unitn.it/`. Git was initially clean at execution;
    no commit or push was performed during the experiment.
    
    ## Environment
    
    - NVIDIA H100 NVL, 95,830 MiB reported by nvidia-smi, driver 595.71.05.
    - Python 3.11.3; PyTorch 2.1.2+cu121; Transformers 4.37.2;
      torchvision 0.16.2; FlashAttention 2.5.9.post1 (official cu122/Torch2.1 ABI
      wheel, successfully used with the installed CUDA 12.1 runtime).
    - Toolkit CUDA 12.1.105. The CUDA 13.2 label in nvidia-smi is driver capability,
      not the runtime used by PyTorch.
    - FP16, no quantization, one active GPU, batch 1, greedy decoding, max 128 tokens.
    - PBS reserved the two-GPU node exclusively because diagnostic device visibility
      did not identify the assigned GPU. Four CPUs and 64 GiB host RAM requested.
    - PBS walltime: 152 seconds, equivalent to 0.0844 reserved GPU-hours (two GPUs).
    - Full resolved environment is in `requirements.lock.txt` and per-run pip freeze.
    
    ## Observations
    
    | Method | Seed | TextVQA accuracy | Loading (s) | Inference total, 20 (s) | Mean/example (ms) | Peak allocated (GiB) |
    |---|---:|---:|---:|---:|---:|---:|
    | Full | 0 | 41.0% | 81.710 | 2.561 | 128.07 | 14.181 |
    | DivPrune + Random | 0 | 51.5% | 2.754 | 2.490 | 124.48 | 13.756 |
    | DivPrune + Random | 1 | 46.5% | 2.570 | 2.490 | 124.52 | 13.756 |
    | DivPrune + Random | 2 | 46.5% | 2.554 | 2.463 | 123.13 | 13.756 |
    
    Pruning accuracy mean across seeds: 48.17%; range 46.5–51.5%.
    This is a deterministic first-20 smoke test, not a representative accuracy
    comparison or evidence of general superiority. Timing differences are small;
    no speedup claim is warranted from this single short measurement.
    
    Warm-up is excluded. Inference includes vision encoding, pruning, prefill and
    cached decoding, with CUDA synchronization at measurement boundaries. CPU image
    preprocessing and H2D transfer are measured separately: mean 41.71 ms full,
    26.02 / 21.69 / 25.69 ms pruning. Loading excludes Python imports. The first
    model load was much slower than later loads, consistent with filesystem cache
    warming; this is not a pruning speedup. Memory is PyTorch allocator peak including
    weights, not the full process VRAM footprint. Peak reserved memory, loading peak,
    individual scores and output token counts are retained in raw JSON.
    
    ## Checks passed
    
    - Identical IDs and verbatim OCR prompts for all four runs; 20 results each.
    - Actual tokenized image marker at offset 35 on every example; 576 CLIP patches.
    - Full model: all 32 decoder layers retain all 576 visual tokens.
    - Official pruning configuration: 284 tokens entering layers 0–19, 38 entering
      layers 20–31. Counts verified through actual prefill tensor lengths.
    - Kept indices recorded for each stage; uniqueness and bounds verified.
    - Every model parameter on CUDA; no CPU offload; eval mode; FP16.
    - Official TextVQA evaluator prints the same aggregate scores as per-example
      scoring. Mapping uses image ID plus normalized question; native question IDs
      are also retained in the manifest and per-example records.
    - `pip check`, module imports, Python syntax, shell syntax and `git diff --check`
      passed. The real runs exercised the previously broken no-pruning path.
    
    ## Cost projection
    
    For 5,000 examples with similar prompt/output lengths:
    
    - Full: about 10.67 minutes inference, plus 3.48 minutes preprocessing.
    - Each pruning seed: about 10.26–10.38 minutes inference, plus 1.81–2.17 minutes
      preprocessing.
    - Full + three seeds: 41.68 minutes inference; approximately 51.27 minutes with
      measured preprocessing. Allow roughly 54 minutes including loading and process
      startup under conditions resembling this run, excluding queue/setup/downloads.
    - At the current exclusive allocation this is about 1.8 reserved GPU-hours;
      actual single-device runtime is about 0.9 hours. A verified single-GPU allocation
      would avoid the idle second GPU reservation. No monetary tariff was supplied.
    
    These are linear extrapolations from only 20 examples with short answers (full
    model output tensors contain 3–8 tokens). More varied or longer answers can
    increase runtime substantially. Re-measure on a larger pilot before budgeting
    full-scale experiments. For a 5,000-example suite, increase the one-hour PBS limit
    with appropriate headroom (the queue maximum observed is 07:59:00).
    
    ## Re-run
    
    ```bash
    qsub experiments/textvqa20/baseline.pbs
    # Once finished, substitute the complete new PBS job ID:
    python3 experiments/textvqa20/summarize.py artifacts/run-JOBID --examples 5000
    ```
    
    Preparation and source URLs are in `README.md` in this directory. Run folders
    are unique, and the runner refuses to overwrite existing output folders.
    
    ## Issues resolved / remaining limitations
    
    The first diagnostic job (`513945`, H100 node g05-n01) repeatedly failed before
    script execution, PBS exit -10. It was stopped; the second diagnostic (`513964`,
    g06-n01) succeeded. No cause is asserted without administrator logs. The baseline
    was completed on the verified node, and there are no remaining execution blockers.
    
    Only upstream source change: initialize `K=None` for unpruned inference. Offsets
    are preserved and verified rather than silently changed. Training/UI dependencies
    from the large upstream environment are omitted; this environment is for inference.
    
    The lightweight evidence bundle is versioned. Complete original artifacts remain
    local and Git-ignored: keep `artifacts/run-514037.hpc3-head1.unitn.it/`,
    `artifacts/models.json`, source datasets and logs to reproduce and audit results.
    # TextVQA-200 pilot results — 2026-11-15
    
    PBS job `524559.hpc3-head1.unitn.it` completed successfully with exit status **0**
    on `hpc3-g05-n01.unitn.it`. It started at **00:17:28 CET** and ended at
    **00:24:49 CET** on 2026-11-15; PBS reports **7 minutes 20 seconds** walltime.
    All five runs completed, producing **1,000 answers** on the same 200 questions.
    Original artifacts: `artifacts/pilot200-524559.hpc3-head1.unitn.it/` from the
    repository root (local, Git-ignored).
    The [versioned results archive](results/2026-11-15/README.md) contains the
    answers, per-example measurements and evidence needed to check the comparison.
    
    ## GPU allocation and environment
    
    The revised allocation requested one H100, 4 CPUs, 64 GiB host RAM and exclusive
    node placement, without specifying a hostname. The guard queried the running
    job's PBS resources, confirmed exclusivity and found no existing GPU compute
    processes. The node exposed two H100 NVL GPUs; the guard selected exactly one
    by UUID (`GPU-6dfee6b0-6dc3-fab9-4ae8-19621bba1b99`). CUDA exposed one selected
    device and the FP16 FlashAttention smoke test passed before model loading.
    
    Environment: Python 3.11.3, PyTorch 2.1.2+cu121, Transformers 4.37.2,
    torchvision 0.16.2, FlashAttention 2.5.9.post1, CUDA runtime/toolkit 12.1,
    NVIDIA driver 580.105.08. H100 NVL device memory: 95,830 MiB reported by
    nvidia-smi. LLaVA-1.5-7B and CLIP revisions match the initial baseline.
    FP16 without quantization, batch 1, greedy decoding, one beam, max 128 tokens;
    original OCR prompts and `vicuna_v1` preserved.
    
    This validates the exclusive-node workaround on this host. The shared-node
    inventory/assignment discrepancy observed on g05-n02 remains unresolved. Exclusive
    placement reserves the whole two-GPU node even though PBS accounts for one
    requested GPU and the model uses one. Walltime corresponds to about 0.122
    requested GPU-hours, or 0.244 physical GPU-hours made unavailable by reserving
    the two-GPU node; neither is a monetary billing estimate.
    
    ## Accuracy, time and memory
    
    The fixed-seed sample (`20261114`) contains 200 distinct questions and 199 images,
    uniformly sampled from 5,000 validation prompts. There is no overlap with the
    first-20 question IDs. Accuracy uses the vendored official TextVQA evaluator,
    including its answer normalization and soft agreement score.
    
    | Method | Seed | Accuracy | Delta vs full (pp) | Mean inference (ms/question) | Peak allocated (GiB) |
    |---|---:|---:|---:|---:|---:|
    | Full, 576 patches | 0 | 56.10% | — | 134.34 | 14.245 |
    | DivPrune, 284 throughout | 0 | 53.25% | -2.85 | 131.50 | 13.927 |
    | DivPrune + Random, 284 → 38 | 0 | 51.25% | -4.85 | 134.48 | 13.811 |
    | DivPrune + Random, 284 → 38 | 1 | 50.60% | -5.50 | 134.48 | 13.811 |
    | DivPrune + Random, 284 → 38 | 2 | 52.40% | -3.70 | 132.89 | 13.811 |
    
    Mean accuracy over random-pruning seeds: **51.42%**, range **50.60–52.40%**.
    The extra random stage decreases accuracy by 0.85–2.65 percentage points relative
    to the same DivPrune first stage (mean decrease 1.83 pp). The first stage alone
    loses 2.85 pp relative to full inference on this sample.
    
    | Run | Loading (s) | Inference, 200 questions (s) | Preprocessing/H2D total (s) |
    |---|---:|---:|---:|
    | Full | 63.764 | 26.868 | 5.230 |
    | DivPrune | 2.540 | 26.301 | 4.467 |
    | DivPrune + Random, seed 0 | 2.547 | 26.895 | 4.578 |
    | DivPrune + Random, seed 1 | 2.596 | 26.896 | 4.507 |
    | DivPrune + Random, seed 2 | 2.513 | 26.579 | 4.270 |
    
    One complete warm-up per process is excluded from reported inference time and
    allocator peak resets. Inference includes the vision encoder, pruning, prefill,
    decoding and audit hooks, measured with CUDA synchronization. Resident model
    weights are included in allocated peaks. Reserved peaks and loading peaks are
    retained in raw outputs. These are PyTorch allocator measurements, not complete
    process VRAM or host RAM measurements.
    
    DivPrune lowers mean latency by about 2.1%; two-stage pruning differs from full
    by roughly -0.1% to +1.1% latency reduction. These small differences in one short
    run do not establish a meaningful speedup. Output lengths also differ across
    methods. Peak allocated memory decreases by about 0.32 GiB for DivPrune and
    0.43 GiB for two-stage pruning (2.2% and 3.0% of the full peak).
    
    Loading order and filesystem cache are confounded: the full model loaded first
    and took much longer. This must not be interpreted as a pruning loading benefit.
    The sum of reported loading, inference and preprocessing does not equal PBS
    walltime: imports, preflight, warm-ups, scoring, instrumentation and file writes
    are additional. Batch 1 and the Python audit code limit efficiency conclusions.
    
    ## Paired comparison
    
    Counts compare individual official soft scores, not just correct/incorrect labels.
    
    | Comparison | Better | Worse | Equal | Mean score delta (pp) |
    |---|---:|---:|---:|---:|
    | DivPrune vs full | 6 | 10 | 184 | -2.85 |
    | Random seed 0 vs DivPrune | 1 | 5 | 194 | -2.00 |
    | Random seed 1 vs DivPrune | 1 | 7 | 192 | -2.65 |
    | Random seed 2 vs DivPrune | 4 | 5 | 191 | -0.85 |
    
    For question 35047 the full model answered `TEMPER`, DivPrune answered `Temper`
    (both score 1.0), and random seed 0 answered `Big brother` (score 0.0). For
    question 35526 the full/DivPrune answers normalize to `8z62131` (score 1.0), while
    random seed 0 answered `X6839812` (score 0.0). These are concrete cases for later
    visual inspection; no causal claim about particular patches is established.
    
    ## Verification
    
    The post-run audit recomputed all 1,000 individual scores and all five aggregate
    scores from answers and official local annotations with the vendored evaluator.
    It also reran the comparison checks and verified:
    
    - 200 aligned answers per run, identical question IDs, images and OCR prompts;
    - subset/manifest consistency and all 200 image hashes;
    - per-example JSONL matches the final JSON array;
    - all 32 prefill layer lengths match 576, 284, or 284 → 38 as configured;
    - visual offset 35 and retained index counts, uniqueness and bounds;
    - identical first-stage DivPrune indices for the control and three random seeds;
    - second-stage survivor-to-original-patch index mapping;
    - consistent precision, versions, model revisions, generation settings and subset;
    - aggregate score, timing and allocated-memory peaks consistent with raw records.
    
    No GPU inference was rerun for this audit. The original 20-question baseline
    remains unchanged. Raw audit output is `verification.txt` in the local run folder.
    
    ## Interpretation and next experiment
    
    On this sample the full model has the highest accuracy, and the random second
    stage introduces a further loss after DivPrune. This differs from the ordering
    on the first-20 smoke test, which used a different, much smaller sample. Neither
    sample alone warrants general claims about the paper or all TextVQA questions.
    The three seeds measure random-selection variability, not independent dataset
    replication; 199 images underlie 200 question records. No significance claim is
    made. DivPrune-only and two-stage methods also have different compute budgets.
    
    The next useful extension is a spatially balanced second stage with the same
    first-stage survivor set, layer 20 and 38-token budget, on this exact sample and
    matched seeds. Before scaling, inspect errors and verify the collaborator's
    independent reproduction. A performance claim would additionally need repeated
    benchmarking with controlled output lengths and minimized audit overhead.
    
    Linear planning estimate from this pilot: for 5,000 questions, the full model
    needs about 11.20 minutes of inference; DivPrune about 10.96 minutes; each
    random seed about 11.07–11.21 minutes. All five runs together require about
    55.64 minutes of inference and 9.60 minutes of preprocessing/H2D, approximately
    65.25 minutes before loading and other overhead. A larger PBS run needs more
    than the current one-hour limit; a two-hour initial request would provide
    headroom but remains an estimate. Setup/downloads and queue time are excluded.
    The short-answer distributions and instrumentation may change with sample size.
    
    ## Inspect locally
    
    ```bash
    qstat -fx 524559.hpc3-head1.unitn.it
    cat artifacts/pilot200-524559.hpc3-head1.unitn.it/comparison.json
    python3 experiments/textvqa200/summarize.py artifacts/pilot200-524559.hpc3-head1.unitn.it
    ```
    
    The complete cluster logs are stored with the original run under `artifacts/`.
    # TextVQA-400 full-model baseline
    
    Doubles the [200-question pilot](../textvqa200/README.md) to obtain more examples
    on which the full model scores 1, for the token-interaction pilot. Only the full
    model is run; the pruning comparisons stay in `textvqa200`.
    
    ## Protocol
    
    - Same seed (`20261114`) and procedure as `textvqa200/prepare.py`, with 400
      questions. The first 200 draws equal the 200-question pilot, so that sample is
      a strict subset; `prepare.py` asserts this and marks each example with
      `in_textvqa200`.
    - Runner identical to `textvqa200/run.py` apart from paths and sample size:
      LLaVA-1.5-7B, original OCR prompts, `vicuna_v1`, FP16, batch 1, greedy decoding,
      max 128 tokens, official TextVQA evaluator.
    - Runs on a shared node: the job uses the H100 with the most free memory (no exclusivity guard). Answers and scores are unaffected; per-example timings may be noisy.
    
    ## Run
    
    From the repository root on the cluster, with the environment and data of the
    earlier baselines already in place:
    
    ```bash
    python3 experiments/textvqa400/prepare.py
    qsub experiments/textvqa400/baseline.pbs
    ```
    
    Output goes to `artifacts/baseline400-<PBS_JOBID>/`. At the end the job runs
    `select_examples.py`, which:
    
    - verifies the 400 answers against the manifest and the prefill traces;
    - compares the 200 shared questions with the archived answers in
      `textvqa200/results/2026-11-15/full/` (reproducibility check; differences are
      listed, not fatal);
    - writes `selection.json` (score distribution, counts) and
      `score1_examples.json` (score-1 examples in sample order, with answer,
      rendered prompt and generated token ids).
    
    ## Teacher-forcing references
    
    Use `reference_ids` from `score1_examples.json`, not a re-tokenization of
    `answer`. LLaMA's tokenizer can split the decoded text differently from the
    generated sequence (notably the leading-space piece), so the "first answer
    token" would no longer be the one the model produced. `run.py` therefore stores
    per example:
    
    - `output_ids`: raw generated ids (generation from `inputs_embeds` returns only
      new tokens), including the final `</s>`;
    - `reference_ids`: `output_ids` without a leading `<s>` or trailing `</s>`/pad;
      decoding it reproduces `answer` (asserted during the run);
    - `retokenized_ids` and `retokenization_matches`: diagnostic comparison with
      `tokenizer(answer, add_special_tokens=False)`.
    
    `selection.json` reports `token_ids_available` and how many score-1 examples
    would get a different reference if re-tokenized. Runs made before this change
    contain no ids: `select_examples.py` still works on them but prints a warning,
    and the full model must be rerun before the examples are used as references.
    
    ## Results
    
    The [2026-11-18 run](results/2026-11-18/README.md) (PBS job `551315`) scored
    57.08% on the 400 questions and yielded 204 score-1 examples (99 of them in
    TextVQA-200). All 200 answers shared with the TextVQA-200 baseline were
    identical. The selected examples are in
    [`score1_examples.json`](results/2026-11-18/score1_examples.json).
    
    Expected cost: about 1 minute of inference plus model loading (the 200-question
    full run took 26.9 s of inference).
    # TextVQA-400 full-model baseline evidence — 2026-11-18
    
    PBS job `551315.hpc3-head1.unitn.it` ran the full LLaVA-1.5-7B model on the 400
    questions of the [sample manifest](../../subset.json) on an NVIDIA H100 NVL
    (shared node, H100 with the most free memory; see `gpu-candidates.csv`).
    Code was commit `b9ed466` plus the uncommitted changes in `source.patch`, which
    are the shared-node GPU selection committed together with these results.
    
    | Metric | Value |
    | --- | --- |
    | Questions | 400 |
    | Accuracy (official TextVQA) | 57.08% |
    | Score 1.0 / 0.9 / 0.6 / 0.3 / 0.0 | 204 / 13 / 14 / 14 / 155 |
    | Score-1 examples also in TextVQA-200 | 99 |
    | TextVQA-200 shared answers identical to the 2026-11-15 run | 200 / 200 |
    | Score-1 examples whose re-tokenized answer differs from `reference_ids` | 3 |
    | Inference / model load | 57.1 s / 32.4 s |
    
    Contents:
    
    - `full/answers.jsonl`, `full/per_example.json`, `full/summary.json`: answers,
      per-example scores, timings, memory peaks and generated token ids; model paths
      in the summary are repository-relative.
    - `selection.json`: score distribution and reproducibility check produced by
      `select_examples.py`.
    - `score1_examples.json`: the 204 score-1 examples in sample order, with answer,
      rendered prompt and `reference_ids` for teacher forcing (see the
      [experiment guide](../../README.md#teacher-forcing-references)).
    - `environment.txt` (pip freeze), `git-head.txt`, `source.patch`,
      `source.sha256` (patched LLaMA module), `gpu-candidates.csv`.
    
    Timings come from a shared node and may be noisy; answers and scores are not
    affected. Check the archive from the repository root:
    
    ```bash
    (cd experiments/textvqa400/results/2026-11-18 && sha256sum --check SHA256SUMS)
    ```
    # Complementarietà tra finestre visive su 200 immagini nuove
    
    Il 19 novembre 2026 i 20 job H100 (554731–554750) e l'analisi CPU (554751) sono terminati con codice 0. I 20 audit hanno verificato 42.404 condizioni. Due generazioni della domanda 38180 al layer 0 hanno raggiunto il limite di 128 token e hanno ricevuto score zero. La misura primaria deriva dalle probabilità teacher-forced delle varianti annotate. [Protocollo](PROTOCOL.md)
    
    ## Confronto primario
    
    Con due coppie casuali per immagine, l'interazione J è il guadagno della coppia meno la somma dei guadagni delle due finestre rispetto al controllo vuoto allo stesso layer. La statistica primaria è la media della parte positiva di J, con uguale peso per immagine. La soglia prespecificata è 1 punto percentuale (pp) di massa pesata delle risposte.
    
    | Layer | Interazione positiva media (pp) | Limite superiore simultaneo 95% (pp) | Guadagno positivo medio della singola finestra (pp) |
    |---:|---:|---:|---:|
    | 0 | 0,540 | 1,104 | 2,137 |
    | 1 | 0,107 | 0,671 | 0,765 |
    | 2 | 0,159 | 0,722 | 0,795 |
    | 4 | 0,177 | 0,741 | 0,854 |
    | 8 | 0,154 | 0,718 | 0,773 |
    | 16 | 0,037 | 0,601 | 0,138 |
    | 20 | 0,039 | 0,603 | 0,060 |
    
    **Orizzonte operativo irrisolto.** Dal layer 1 in poi i limiti superiori sono tutti sotto 1 pp. A nessun layer il limite inferiore dell'interazione positiva supera 1 pp. Inoltre, dal layer 1 in poi, anche il limite inferiore del guadagno positivo delle finestre singole è sotto 1 pp. Manca quindi la sequenza di condizioni richiesta per identificare una transizione distinta. Le bande simultanee coprono entrambe le curve e i sette layer campionati. [Bande numeriche](results/simultaneous_band.csv) · [Figura primaria](results/primary_horizon.pdf)
    
    ## Dimensione dei gruppi e risposte generate
    
    Al layer 0, per i gruppi casuali contro il controllo vuoto, i pp di massa pesata si riferiscono alle varianti annotate. I pp di score TextVQA si riferiscono alle risposte generate.
    
    | Finestre (patch) | Guadagno del gruppo, massa (pp) | Eccesso con segno sulla somma, massa (pp) | Guadagno di score TextVQA (pp) | Immagini con almeno un gruppo migliorativo e nessun singolo migliorativo |
    |---|---:|---:|---:|---:|
    | 2 (8) | +3,63 | +0,17 | +1,55 | 3/200 |
    | 4 (16) | +6,39 | −0,59 | +3,68 | 8/200 |
    | 8 (32) | +11,13 | −3,91 | +8,80 | 14/200 |
    
    Aumentando il numero di finestre cresce il guadagno medio al layer 0. Per otto finestre il contributo osservato è inferiore alla somma dei singoli, con intervallo esplorativo puntuale al 95% da −6,77 a −1,44 pp per l'eccesso. Le dimensioni sono annidate e i conteggi di immagini possono sovrapporsi. I confronti dei gruppi estesi non determinano il sottoinsieme minimo. Al layer 20, per ciascuna delle tre dimensioni, nessuna delle 200 immagini mostra un evento di complementarietà nella generazione tra i due gruppi casuali campionati. [Curve e intervalli](results/curves.csv) · [Figura per dimensione](results/size_depth.pdf)
    
    Nella domanda 37329, al layer 0, il controllo vuoto e le finestre 138 e 71 prese separatamente producono tutti “AirPort”, con score zero. La coppia produce “AirPort Extreme”, con credito pieno.
    
    ## Controlli secondari
    
    A parità di prima finestra, al layer 0 il passaggio dal partner casuale a quello adiacente riduce l'eccesso medio con segno di 0,67 pp (IC puntuale 95% da −1,14 a −0,23). Aggiungere quattro finestre di contesto alla coppia casuale cambia l'eccesso medio di −0,22 pp al layer 0 (da −0,50 a +0,04). Anche ai layer 4 e 8 gli intervalli di questo confronto contestuale includono zero. Questi confronti secondari riguardano la scala della massa pesata. [Controlli appaiati](results/paired_controls.csv)
    # Combinazioni minime ai due lati del primo blocco
    
    Al layer 1, 0/22 combinazioni su 0/7 immagini migliorano lo score del vuoto senza che alcun sottoinsieme proprio lo migliori, in entrambi i profili per gli stessi ID.
    
    | Domanda | Finestre | Combinazioni | Minime K1 in entrambi | Migliorative K1 in entrambi | Score vuoto FP32 K0 → K1 |
    |---:|---:|---:|---:|---:|---:|
    | 34809 | 4 | 2 | 0 | 0 | 0.6 → 1 |
    | 34983 | 5 | 1 | 0 | 0 | 0 → 1 |
    | 35678 | 3 | 3 | 0 | 0 | 0 → 1 |
    | 35886 | 3 | 12 | 0 | 2 | 0 → 0 |
    | 36155 | 3 | 1 | 0 | 1 | 0 → 0 |
    | 36177 | 3 | 1 | 0 | 0 | 0 → 0 |
    | 36649 | 4 | 2 | 0 | 0 | 0 → 0 |
    
    | Profilo | Minime K0 → K1 (su 22) | Guadagno medio sul vuoto, score (pp) | Guadagno medio sul vuoto, massa (pp) | Immagini con vuoto a credito pieno a K1 |
    |---|---:|---:|---:|---:|
    | fp16 | 22 → 0 | 70.48 → 15.71 | 12.09 → 9.40 | 3/7 |
    | fp32 | 22 → 0 | 70.48 → 15.71 | 12.01 → 9.36 | 3/7 |
    
    | Profilo | Score medio del gruppo K0 → K1 (%) | Score medio del vuoto (%) | Eccesso sulla somma dei guadagni dei singoli, massa (pp) |
    |---|---:|---:|---:|
    | fp16 | 79.05 → 58.57 | 8.57 → 42.86 | 8.59 → 0.50 |
    | fp32 | 79.05 → 58.57 | 8.57 → 42.86 | 8.44 → 0.76 |
    
    In 3/7 immagini il controllo vuoto al layer 1 ottiene già credito pieno in entrambi i profili. In 3/22 combinazioni il gruppo continua a migliorare lo score in entrambi i profili e lo migliora anche almeno un suo sottoinsieme proprio in ciascun profilo.
    
    Le medie pesano allo stesso modo le sette immagini. Le combinazioni sono state selezionate in base alle risposte al layer 0. I confronti descrivono questi casi. Il controllo vuoto al layer 1 include gli effetti del primo blocco con immagine intera.
    
    [Contrasti per combinazione](contrasts.csv) · [Audit della sovrapposizione e statistiche per immagine](summary.json)
    # Quante finestre bastano per migliorare la risposta?
    
    Abbiamo testato tutti i 256 sottoinsiemi dei 15 gruppi selezionati su 14 immagini TextVQA. Ogni finestra contiene quattro patch. Il confronto riguarda le sole finestre del gruppo, con intervento prima del primo blocco e OCR nel prompt.
    
    I due profili hanno ciascuno 3853 condizioni distinte, compresi 14 controlli con l’immagine intera. Nel confronto FP16 con lo studio precedente, 0 su 194 controlli condivisi cambiano score e 0 cambiano sequenza generata. Lo scarto massimo di massa pesata è 0.00000 punti percentuali.
    
    | Profilo | Eventi riprodotti su 15 | Minimo per migliorare (finestre → gruppi) | Minimo per raggiungere lo score delle otto (finestre → gruppi) |
    |---|---:|---|---|
    | FP16 | 15 | 2 → 8, 3 → 4, 4 → 2, 5 → 1 | 2 → 7, 3 → 4, 4 → 2, 5 → 1, 7 → 1 |
    | FP32 | 14 | 1 → 1, 2 → 7, 3 → 4, 4 → 2, 5 → 1 | 1 → 1, 2 → 6, 3 → 4, 4 → 2, 5 → 1, 7 → 1 |
    
    In 7 gruppi su 15 una coppia basta a migliorare lo score in entrambi i profili. In 7 di questi gruppi funziona almeno una stessa coppia. In 7 gruppi su 7 immagini, entrambi i profili richiedono almeno tre finestre per ottenere qualsiasi miglioramento.
    
    | Domanda | Gruppo (0/1) | Minimo per migliorare FP16 / FP32 | Minimo per raggiungere le otto FP16 / FP32 |
    |---:|---:|---:|---:|
    | 38021 | 1 | 2 / 2 | 7 / 7 |
    | 37771 | 0 | 2 / 2 | 2 / 2 |
    | 34809 | 1 | 4 / 4 | 4 / 4 |
    | 36492 | 1 | 2 / 2 | 2 / 2 |
    | 39049 | 0 | 2 / 2 | 2 / 2 |
    | 37329 | 1 | 2 / 1 | 2 / 1 |
    | 34983 | 0 | 5 / 5 | 5 / 5 |
    | 35886 | 0 | 3 / 3 | 3 / 3 |
    | 35678 | 1 | 3 / 3 | 3 / 3 |
    | 36177 | 0 | 3 / 3 | 3 / 3 |
    | 35552 | 0 | 2 / 2 | 2 / 2 |
    | 36910 | 1 | 2 / 2 | 2 / 2 |
    | 36649 | 1 | 4 / 4 | 4 / 4 |
    | 36155 | 0 | 2 / 2 | 2 / 2 |
    | 36155 | 1 | 3 / 3 | 3 / 3 |
    
    ## Due casi osservati
    
    - Domanda 34983, gruppo 0 (FP16). Il vuoto genera «Bayard» (score 0). Le otto finestre generano «March» (1). Il sottoinsieme minimo [37, 39, 42, 107, 142] raggiunge lo stesso credito o più con «March» (1).
    - Domanda 39049, gruppo 0 (FP16). Il vuoto genera «Focus» (score 0). Le otto finestre generano «53251080» (1). Il sottoinsieme minimo [1, 117] raggiunge lo stesso credito o più con «53251080» (1).
    
    Un evento richiede che le otto finestre migliorino lo score rispetto al controllo vuoto e che nessuna finestra singola lo migliori. Il minimo per raggiungere lo score delle otto è definito quando le otto migliorano sul vuoto. Ogni profilo usa i propri controlli. La selezione dei casi in FP16 impedisce di stimare da questi 15 gruppi la frequenza sulla popolazione.
    
    ## Decisione da discutere
    
    Nei 7 casi che richiedono almeno tre finestre in entrambi i profili, uno studio limitato alle coppie perderebbe il miglioramento osservato al layer 0. Per la domanda sulla profondità, la scelta più informativa su questi casi è seguire le stesse combinazioni minime ai due lati del primo blocco. Un riscontro su nuove immagini richiede di congelare la regola di selezione prima di misurare l'effetto congiunto.
    
    I minimi a una sola profondità lasciano aperto il meccanismo del calo dopo il primo blocco. La verifica del trasferimento precoce al testo richiede l'intervento sull'attenzione.
    
    [Tabella dei casi](cases.csv) · [Tutti i sottoinsiemi di cardinalità minima e relative risposte d’esempio](minima.json)
    # Minimalità dopo il blocco della lettura visiva del prompt
    
    Al layer 1 lo stesso gruppo recupera la minimalità in entrambe le precisioni su **2/7 immagini**. Questo accade per **5/22 combinazioni**. Tutte e 22 erano minime al layer 0 in entrambe le precisioni. Con attenzione ordinaria nessuna è minima al layer 1.
    
    Il gruppo è minimo quando, nella stessa condizione, la sua risposta greedy supera lo score TextVQA del vuoto e ogni sottoinsieme proprio ottiene al massimo lo score del vuoto. La tabella conta le combinazioni per domanda dopo il blocco di tutte le chiavi visive accessibili al prompt nel primo blocco del decoder.
    
    | Domanda | Minime in entrambe | Migliorano, anche con meno finestre | Nessun guadagno sul vuoto | Classificazione discorde |
    |---:|---:|---:|---:|---:|
    | 34809 | 0 | 0 | 2 | 0 |
    | 34983 | 0 | 0 | 1 | 0 |
    | 35678 | 0 | 0 | 3 | 0 |
    | 35886 | 4 | 8 | 0 | 0 |
    | 36155 | 1 | 0 | 0 | 0 |
    | 36177 | 0 | 0 | 1 | 0 |
    | 36649 | 0 | 0 | 2 | 0 |
    
    Le medie assegnano lo stesso peso a ciascuna immagine, dopo la media delle combinazioni al suo interno.
    
    | Precisione | Lettura del prompt | Score vuoto (%) | Score gruppo (%) | Massa vuoto (%) | Massa gruppo (%) | Guadagno massa (pp) |
    |---|---|---:|---:|---:|---:|---:|
    | fp32 | ordinaria | 42.86 | 58.57 | 15.86 | 25.23 | 9.36 |
    | fp32 | bloccata | 8.57 | 23.33 | 1.97 | 6.14 | 4.17 |
    | fp16 | ordinaria | 42.86 | 58.57 | 15.86 | 25.24 | 9.38 |
    | fp16 | bloccata | 8.57 | 23.33 | 1.99 | 6.17 | 4.19 |
    
    ### Risposte per gli stessi gruppi nei tre interventi
    
    Per ogni immagine con ripristino mostriamo il primo gruppo ripristinato in ordine di ID. Includiamo anche la domanda sul mese (34983), esaminata nello studio precedente. Le risposte e il miglior punteggio dei sottoinsiemi propri sono in FP32.
    
    | Domanda | Finestre | Intervento | Risposta vuoto (score) | Risposta gruppo (score) | Miglior score con meno finestre |
    |---:|---|---|---|---|---:|
    | 34983 | [37, 39, 42, 107, 142] | K0 ordinario | Bayard (0) | March (1) | 0 |
    | 34983 | [37, 39, 42, 107, 142] | K1 ordinario | March (1) | March (1) | 1 |
    | 34983 | [37, 39, 42, 107, 142] | K1 lettura bloccata | Bayard (0) | Bayard (0) | 0 |
    | 35886 | [2, 52, 79] | K0 ordinario | Free (0) | Sugar (1) | 0 |
    | 35886 | [2, 52, 79] | K1 ordinario | Coffee (0) | Coffee (0) | 0 |
    | 35886 | [2, 52, 79] | K1 lettura bloccata | Free (0) | Sugar (1) | 0 |
    | 36155 | [17, 44, 79] | K0 ordinario | BAONA (0) | Bayonetta (1) | 0 |
    | 36155 | [17, 44, 79] | K1 ordinario | Bona (0) | Bayonetta (1) | 1 |
    | 36155 | [17, 44, 79] | K1 lettura bloccata | BAONA (0) | Bayonetta (1) | 0 |
    
    Per ciascuna precisione abbiamo verificato 298 condizioni distinte. Le 149 condizioni ordinarie e i sette vuoti con lettura bloccata riproducono i token generati e gli score storici. I contrasti sono descrittivi su immagini selezionate per la minimalità al layer 0.
    
    [Protocollo](../PROTOCOL.md) · [Risposte per sottoinsieme](conditions.csv) · [Contrasti per gruppo](contrasts.csv) · [Controlli numerici e gruppi ripristinati](summary.json)
    # Lettura del prompt nel primo blocco
    
    Sulle sette immagini selezionate, 0/22 combinazioni in FP32 e 0/22 in FP16 sono minime dopo aver impedito ai token del prompt di leggere le finestre della combinazione. Il gruppo è minimo se migliora lo score TextVQA del vuoto e tutti i sottoinsiemi propri ottengono al massimo lo score del vuoto.
    
    La massa misura la probabilità aggregata delle varianti di risposta pesate con i crediti TextVQA. Il guadagno è la differenza tra massa del gruppo e massa del vuoto nello stesso braccio.
    
    | Precisione | Maschera | Massa nel vuoto (%) | Massa del gruppo (%) | Guadagno (pp) | Eccesso sulla somma (pp) | Gruppi minimi su 22 |
    |---|---|---:|---:|---:|---:|---:|
    | fp32 | Ordinaria | 15.864 | 25.227 | 9.362 | 0.761 | 0 |
    | fp32 | Finestre bersaglio | 15.923 | 25.241 | 9.318 | 0.686 | 0 |
    | fp32 | Finestre di controllo | 15.909 | 25.283 | 9.374 | 0.685 | 0 |
    | fp16 | Ordinaria | 15.857 | 25.236 | 9.380 | 0.725 | 0 |
    | fp16 | Finestre bersaglio | 15.916 | 25.242 | 9.326 | 0.734 | 0 |
    | fp16 | Finestre di controllo | 15.920 | 25.334 | 9.414 | 0.749 | 0 |
    
    | Precisione | Massa vuota controllo − bersaglio (pp) | Guadagno bersaglio − controllo (pp) | Massa del gruppo bersaglio − controllo (pp) | Immagini con entrambi i contrasti primari positivi |
    |---|---:|---:|---:|---:|
    | fp32 | -0.014 | -0.057 | -0.042 | 0/7 |
    | fp16 | +0.003 | -0.088 | -0.091 | 1/7 |
    
    | Domanda | Gruppi | Massa vuota controllo − bersaglio (pp FP32) | Guadagno bersaglio − controllo (pp FP32) | Ripristini specifici FP32 |
    |---:|---:|---:|---:|---:|
    | 34809 | 2 | -0.066 | +0.057 | 0 |
    | 34983 | 1 | +0.196 | -0.442 | 0 |
    | 35678 | 3 | -0.224 | -0.040 | 0 |
    | 35886 | 12 | -0.008 | -0.005 | 0 |
    | 36155 | 1 | -0.001 | +0.014 | 0 |
    | 36177 | 1 | +0.001 | -0.001 | 0 |
    | 36649 | 2 | -0.000 | +0.020 | 0 |
    
    Con la maschera bersaglio, 0/22 gruppi su 0/7 immagini recuperano la minimalità in entrambi i profili e la perdono nei due confronti (attenzione ordinaria e maschera di controllo).
    
    Le medie pesano allo stesso modo le sette immagini. Il controllo spaziale è una traslazione del gruppo, disgiunta dalle otto finestre originarie. Il test riguarda solo la lettura diretta del prompt al primo blocco su casi selezionati.
    
    [Tutti i bracci per combinazione](arms.csv) · [Contrasti e controlli numerici](summary.json)
    # Replica su immagini nuove di TextVQA
    
    Su tutte le immagini arruolate il ripristino concorde riguarda **1/100 (1.0%, IC 95% Wilson [0.18%, 5.45%])**. Tra le immagini con almeno un gruppo minimo K0 comune alle due precisioni riguarda **1/8 (12.5%, IC 95% Wilson [2.24%, 47.09%])**.
    
    Abbiamo identificato 35 gruppi K0 minimi comuni di almeno tre finestre. Il numero di gruppi che perdono la minimalità al K1 ordinario e la recuperano al K1 con lettura visiva del prompt bloccata nel primo blocco, con gli stessi ID in entrambe le precisioni, è 1.
    
    | Precisione | Condizioni generate totali | Sottoinsiemi distinti K0 | Generati K0 | Dedotti non minimi K0 | Generazioni troncate |
    |---|---:|---:|---:|---:|---:|
    | fp32 | 30894 | 51030 | 30320 | 20710 | 1 |
    | fp16 | 30890 | 51030 | 30280 | 20750 | 0 |
    
    Le frequenze riguardano due gruppi casuali di otto finestre per immagine, il decoding greedy di LLaVA-1.5-7B e TextVQA con OCR. I conteggi dei gruppi comprendono più osservazioni sulla stessa immagine.
    
    [Protocollo](../PROTOCOL.md) · [Esito per immagine](images.csv) · [Gruppi e risposte](contrasts.csv) · [Audit](summary.json)
    # Accesso visivo di prompt e risposta nel primo blocco
    
    Rimuoviamo tutti i token visivi prima del secondo blocco. La riga finale di controllo li rimuove prima del primo. Le medie assegnano peso uguale alle sette immagini. La massa somma le probabilità delle risposte annotate, terminate con EOS e pesate con il credito TextVQA.
    
    | Condizione | Score FP32 (%) | Massa FP32 (%) | Score FP16 (%) | Massa FP16 (%) |
    |---|---:|---:|---:|---:|
    | Entrambi consentiti | 42.857 | 15.864 | 42.857 | 15.857 |
    | Prompt bloccato | 8.571 | 1.972 | 8.571 | 1.986 |
    | Risposta bloccata | 42.857 | 15.870 | 42.857 | 15.856 |
    | Entrambi bloccati | 8.571 | 1.989 | 8.571 | 2.003 |
    | Rimozione prima del blocco | 8.571 | 1.989 | 8.571 | 1.995 |
    
    | Domanda | Ordinario | Prompt bloccato | Risposta bloccata | Entrambi bloccati | Rimozione al layer 0 |
    |---:|---|---|---|---|---|
    | 34809 | Same same (1) | Same (0.6) | Same same (1) | Same (0.6) | Same (0.6) |
    | 34983 | March (1) | Bayard (0) | March (1) | Bayard (0) | Bayard (0) |
    | 35678 | Dodgers (1) | Baseball (0) | Dodgers (1) | Baseball (0) | Baseball (0) |
    | 35886 | Coffee (0) | Free (0) | Coffee (0) | Free (0) | Free (0) |
    | 36155 | Bona (0) | BAONA (0) | Bona (0) | BAONA (0) | BAONA (0) |
    | 36177 | Telegram (0) | Yes (0) | Telegram (0) | Yes (0) | Yes (0) |
    | 36649 | Coca cola (0) | Cola (0) | Coca cola (0) | Cola (0) | Cola (0) |
    
    Nel profilo FP32, bloccare soltanto la risposta riproduce la sequenza ordinaria su 7/7 domande. Bloccare soltanto il prompt riproduce la sequenza della rimozione fisica su 7/7 domande. Il doppio blocco e la rimozione fisica producono sequenze identiche su 7/7 domande. La massima differenza di massa per immagine è 0.000050 pp.
    
    Nel profilo FP16, bloccare soltanto la risposta riproduce la sequenza ordinaria su 7/7 domande. Bloccare soltanto il prompt riproduce la sequenza della rimozione fisica su 7/7 domande. Il doppio blocco e la rimozione fisica producono sequenze identiche su 7/7 domande. La massima differenza di massa per immagine è 0.087806 pp.
    
    Le tre domande prespecificate con credito pieno dopo il primo blocco sono 34809, 34983 e 35678. Le misure si riferiscono al controllo visivamente vuoto e a sette casi selezionati su TextVQA con OCR.
    
    [Tutte le risposte, i token e le masse](cases.csv) · [Contrasti fattoriali, sottogruppo e audit](summary.json)
    # Replica su 100 immagini TextVQA distinte dagli studi di intervento precedenti
    
    La replica usa tutte le 100 immagini congelate prima del run. Perdita differenziale positiva significa che bloccare la lettura del prompt riduce la metrica più di bloccare la lettura della risposta. Il campionamento bootstrap è appaiato per immagine, con correzione per i due esiti primari in FP32.
    
    | Metrica | Perdita differenziale FP32 (pp) | IC individuale 97,5% | Differenza FP16 (pp) |
    |---|---:|---:|---:|
    | Score TextVQA | +2.800 | [-5.700, +11.600] | +2.800 |
    | Massa pesata | +8.538 | [+4.585, +13.008] | +8.516 |
    
    Criterio prespecificato di conferma: non soddisfatto.
    
    | Condizione | Score FP32 (%) | Massa FP32 (%) | Score FP16 (%) | Massa FP16 (%) |
    |---|---:|---:|---:|---:|
    | Entrambi consentiti | 34.600 | 21.137 | 34.600 | 21.129 |
    | Prompt bloccato | 31.800 | 12.518 | 31.800 | 12.529 |
    | Risposta bloccata | 34.600 | 21.056 | 34.600 | 21.045 |
    | Entrambi bloccati | 31.800 | 12.462 | 31.800 | 12.476 |
    | Rimozione prima del blocco | 31.800 | 12.462 | 31.800 | 12.483 |
    
    In FP32, bloccare solo la risposta conserva la sequenza ordinaria in 95/100 immagini. Bloccare solo il prompt riproduce la sequenza della rimozione fisica in 96/100. Bloccare entrambi riproduce la rimozione fisica in 100/100 sequenze e 100/100 score. Massimo scarto di massa tra doppio blocco e rimozione fisica: 0.00051 pp. Generazioni troncate: 0/500.
    
    In FP16, bloccare solo la risposta conserva la sequenza ordinaria in 96/100 immagini. Bloccare solo il prompt riproduce la sequenza della rimozione fisica in 96/100. Bloccare entrambi riproduce la rimozione fisica in 99/100 sequenze e 100/100 score. Massimo scarto di massa tra doppio blocco e rimozione fisica: 0.38555 pp. Generazioni troncate: 0/500.
    
    La baseline TextVQA400 comprende 7 delle immagini della replica e 4 delle stesse domande. Escludendo queste immagini in un controllo post hoc, sulle 93 restanti si ottengono i seguenti contrasti FP32 con IC 97,5%.
    
    - Score TextVQA +0.97 pp [-7.63, +9.35].
    - Massa pesata +8.30 pp [+4.17, +12.76].
    
    Queste stime riguardano il primo blocco di LLaVA-1.5-7B, con OCR e rimozione di tutti i token visivi al layer 1. L’intervento misura il ruolo dei percorsi di accesso. La frequenza della complementarietà fra finestre richiede condizioni dedicate.
    
    [Tutte le condizioni](cases.csv) · [Contrasti, sensibilità e audit](summary.json)
    ✓ • 1.94s

## Activity

    Searched the web

## Activity

    Searched the web

## Activity

    $ cat experiments/{token_interactions,group_interactions,representation_groups,representation_groups_ocr,semantic_groups,measurement_validity}/RESULTS.md experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md
    # First pair-interaction exploration — 2026-11-15
    
    Job `530759.hpc3-head1.unitn.it` completed with **PBS exit 0** on
    `hpc3-g05-n02`, from 16:34:29 to 16:49:02 CET. Reported walltime: **14:32**.
    The exclusive-node GPU guard passed, selecting one H100 NVL. The shared-node
    inventory issue is not resolved by this successful exclusive run.
    
    Completed: **200 questions, 199 images, 50,000 conditions and 16,000 pair/depth
    observations**. There are 16 distinct candidate pairs per question, reused at
    five boundaries, so the 16,000 observations are not independent pairs/images.
    All 1,000 full-retention suffix checks exactly reproduce unmodified logits
    (maximum logit/probability error zero). The independent CPU audit passed on
    manifest, completeness, targets, positions, probabilities/log-probabilities,
    pair arithmetic and validation coverage. It did not rerun GPU inference.
    
    The technical probe (`530750`) had already verified cached-prefix versus
    uncached pair intervention and repeatability with zero observed error on five
    questions at boundaries 0 and 24.
    
    ## Main observations
    
    The primary interaction is J=f(ij)-f(i)-f(j)+f(empty), where f is the probability
    of the fixed first reference-answer token. The following table combines both
    geometry categories. Units are **percentage points of answer-token probability**,
    not TextVQA accuracy and not a percentage change relative to the empty condition.
    
    | Boundary | Pair observations | Mean absolute J (pp) | Largest positive J (pp) | Low-isolated/high-joint events |
    |---|---:|---:|---:|---:|
    | 0 | 3,200 | 0.185657 | 11.275816 | 0 |
    | 8 | 3,200 | 0.020953 | 3.754392 | 0 |
    | 16 | 3,200 | 0.007247 | 0.374225 | 0 |
    | 24 | 3,200 | 0.006869 | 0.701359 | 0 |
    | 28 | 3,200 | 0.007276 | 0.406909 | 0 |
    
    The fixed event requires both absolute isolated gains below 1 pp, joint gain
    above 5 pp, and J above 2 pp. **No sampled pair satisfies all conditions.**
    This is a descriptive null result for that event under this protocol. There
    are nonadditive effects, including large positive effects at boundary 0, but
    the strongest examples involve tokens that already have appreciable isolated
    contributions. They do not satisfy the central 'individually negligible but
    strong together' criterion.
    
    For example, question **38327**, adjacent original patches **546/547** at
    boundary 0: empty probability 28.16%; isolated gains +2.68 and +6.95 pp;
    joint gain +20.90 pp; interaction **+11.28 pp**. Thus the combined effect exceeds
    the additive prediction, but neither token is individually negligible by the
    predeclared threshold. This is a selected extreme for inspection, not a typical
    example or a confirmed biological/information-theoretic coding mechanism.
    
    Among pairs with both isolated gains below 1 pp, the largest joint gain is
    1.93 pp at boundary 0, 1.08 pp at 8, 1.15 pp at 16, 0.79 pp at 24 and 0.38 pp
    at 28. We do not change the original thresholds after observing these results.
    
    Mean absolute interactions are much smaller at late boundaries than at 0.
    The nonzero late values need precision/perturbation controls before being
    interpreted as meaningful residual dependence. A no-op validation error of
    zero does not bound numerical error when coalition shape/content changes.
    No significance, confidence-interval or horizon-location claim is made here.
    
    ## Interpretation limits
    
    - This samples only 16 pairs per question, not all 165,600 possible pairs or
      larger coalitions. A pairwise null cannot exclude four-way or larger effects.
    - Original reference OCR remains in the prompt. First-token probabilities can
      miss evidence required later in an answer. No complete-answer scoring was run.
    - Text states are held fixed at their unmodified prefix values. At deep layers,
      they already contain visual/OCR evidence: this measures residual utility.
    - Preserving positions removes one confound, but keep-only-one/two-token
      suffixes are still severe interventions and may be out of distribution.
    - Signed averages can cancel; all raw effects and log-probability interactions
      are retained. The displayed absolute effects summarize magnitude, not synergy.
    - Questions/pairs share images and candidates repeat across depth. Do not treat
      16,000 observations as 16,000 independent samples for statistical testing.
    
    ## Cost and evidence
    
    Synchronized measured suffix work totalled **719.12 seconds (11:59)**. PBS
    walltime also includes model loading/imports, prefix calculations, reference and
    validation passes, warm-ups and file writes. No full answers were generated.
    The existing FP16/Transformers/FlashAttention environment and frozen manifest
    are recorded in the run. No model or upstream code changes were required.
    
    Versionable numeric summary, selected cases, audit result and raw-file hashes:
    [exploration_summary.json](exploration_summary.json).
    Full local outputs (Git-ignored):
    `artifacts/interactions-explore-530759.hpc3-head1.unitn.it/results/`.
    
    ## Recommended next step
    
    Before increasing sample size again, use this exploration to define the next
    controlled protocol: inspect the strong early cases, test preselected quartets
    (including every subset for a few 2x2 groups), and repeat selected examples
    without reference OCR. Add precision/perturbation controls for small late effects.
    Keep all new measurements separate from this frozen run. Then confirm any
    specific surviving hypothesis on new image-disjoint examples with locked rules.
    These results do not currently justify a new group-aware pruning claim.
    # No-OCR quartet exploration — 2026-11-15
    
    Job `530826.hpc3-head1.unitn.it` completed with **PBS exit 0** on
    `hpc3-g05-n02`, 17:25:24–17:56:54 CET on 2026-11-15. PBS walltime: **31:28**.
    The exclusive-node guard passed and one H100 NVL was selected by UUID.
    
    **200 questions, 199 images, 122,000 conditions and 8,000 quartet/depth records**
    are complete. Each question has eight fixed quartets, reused at five boundaries:
    1,600 distinct question/quartet combinations, not 8,000 independent groups.
    All 16 subsets per quartet and all full/empty controls are present.
    
    The automatic audit passed, and the post-run audit was repeated successfully.
    All 1,000 full-retention checks reproduced unmodified logits exactly (maximum
    logit/probability discrepancy zero). Checks cover the absence of supplied OCR,
    complete subset sets, frozen targets/manifest, original positions, probabilities,
    inclusion-exclusion arithmetic and reconstruction of joint gain. The earlier
    five-question GPU probe validated cached versus uncached interventions for every
    subset size 0–4, also with zero observed error. No GPU inference was rerun here.
    
    ## Main outcome
    
    No group satisfied the fixed **low-singletons/high-joint** event. No group
    satisfied the stricter **all-proper-subsets-low/high-joint** event either.
    The first requires all isolated gains below 1 probability point in magnitude,
    joint gain above 5 points and excess over summed singleton gains above 2 points.
    The stricter event additionally requires every pair/triple gain below 1 point
    in magnitude and a positive fourth-order term above 2 points.
    
    This is a bounded null result for the sampled groups and declared thresholds,
    not proof that joint coding does not exist. We nevertheless observe substantial
    nonadditivity in selected early groups, including contributions beyond pairs
    and triples. Such effects do not necessarily imply low individual utility.
    
    Units below are **percentage points of first-answer-token probability**, not
    TextVQA answer accuracy. H4 is the inclusion-exclusion fourth-order coefficient;
    it differs from the total joint gain and the excess over singleton additivity.
    
    | Boundary | Group/depth records | Mean absolute H4 (pp) | Largest positive H4 (pp) | Fixed-threshold events |
    |---|---:|---:|---:|---:|
    | 0 | 1,600 | 0.18498 | 16.63438 | 0 |
    | 8 | 1,600 | 0.03653 | 0.94231 | 0 |
    | 16 | 1,600 | 0.01386 | 0.88925 | 0 |
    | 24 | 1,600 | 0.01198 | 1.03693 | 0 |
    | 28 | 1,600 | 0.00976 | 0.42621 | 0 |
    
    For groups whose four singleton gains all have magnitude below 1 point, the
    largest joint gain is 2.68 pp at boundary 0, 1.47 at 8, 0.94 at 16, 0.32 at 24,
    and 0.33 at 28. These fall below the predeclared 5-point requirement. Thresholds
    were not relaxed after observing these results.
    
    Local 2x2 groups have a larger mean absolute H4 than dispersed groups at boundary
    0 (0.28508 versus 0.08488 pp). These are descriptive averages; no uncertainty or
    significance analysis was performed. The two distributions and their extrema
    should not be interpreted as an established general geometric advantage.
    
    ## An early case worth checking
    
    Question **39315**, original patches **539, 540, 563, 564**, local 2x2 group,
    boundary 0:
    
    | Quantity | Probability-point change |
    |---|---:|
    | Singleton 539 | +0.647 |
    | Singleton 540 | +1.483 |
    | Singleton 563 | +0.565 |
    | Singleton 564 | +1.893 |
    | Sum of singleton gains | +4.587 |
    | Full quartet gain | +12.357 |
    | Excess over singleton additivity | +7.769 |
    | Fourth-order coefficient H4 | +4.034 |
    | Largest absolute proper-subset gain | 7.389 |
    
    This illustrates useful nonadditivity and a positive fourth-order coefficient.
    It fails the original event because two singleton gains exceed 1 pp and proper
    subsets also carry signal. It is not an example where every smaller group is
    uninformative. The case was selected after inspecting extrema, so it needs
    precision/perturbation checks and independent confirmation rather than a
    population-level inference. All 16 observations are exported in
    [case_39315.json](case_39315.json).
    
    Also avoid interpreting the **largest H4** as the strongest beneficial synergy:
    question 37927 has H4 +16.63 pp, but the joint gain is +54.41 pp and the singleton
    gains sum to +98.18 pp, giving **negative additive excess (-43.77 pp)**. A positive
    fourth-order term can coexist with strong lower-order substitutability or
    saturation. All interaction orders are needed for interpretation.
    
    ## Depth and OCR interpretation
    
    Average fourth-order magnitudes are smaller at late boundaries than at boundary
    0. The small residual effects need numerical and intervention controls; exact
    no-op agreement does not bound error across different coalition shapes. H4 is
    a signed sum of 16 terms and can amplify approximation error. These values are
    functional response-scale interactions, not Shannon/PID synergy estimates or
    proof of a particular representational code.
    
    No reference OCR line was supplied, but later text states still contain evidence
    from earlier processing of the image. This measures residual visual contribution
    conditional on those text states. Keep-only-small-subset suffixes can also be
    far from normal inference. First-token scoring may miss later answer dependence.
    
    Both the prompt and the candidate group geometry changed relative to the earlier
    pair experiment. We cannot attribute any change exclusively to OCR removal.
    Within this run, however, singleton, pair, triple and quartet effects are measured
    under the same no-OCR prompt and with the same candidate members.
    
    ## Cost, evidence and next step
    
    Measured scoring suffix time: **1,720.57 seconds (28:41)**. PBS walltime includes
    loading, prefixes, references, validations, warm-up, file writes and final audits.
    Existing FP16 LLaVA-1.5-7B/CLIP weights and software versions were reused; no
    upstream source changes or model training were needed.
    
    The compact [exploration_summary.json](exploration_summary.json) includes the
    numeric summary, selected cases, audit and raw-file hashes. Full original outputs
    are local and Git-ignored under
    `artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/`.
    
    Before increasing group size or sample size again, inspect case 39315 visually
    and check its 16 conditions under another numerical precision and intervention
    policy. A matched OCR control should reuse these exact quartets. If a specific
    interaction pattern survives, freeze a hypothesis/selection rule and confirm on
    new image-disjoint examples. Do not keep changing thresholds until an event
    appears or infer a deployable pruning benefit from ground-truth-conditioned scores.
    
    No new GPU job was submitted during the audit. No commit or push was performed.
    
    ## Matched subset-size analysis
    
    A CPU-only [distributional comparison of sizes 1–4](analysis/README.md) now
    includes equal-image weighting, clustered uncertainty, frequency and scale checks,
    and exportable figures. It uses the same no-OCR inputs and all subsets of each
    quartet; no new model inference was performed.
    # Completed candidate comparison — 2026-11-15
    
    Job `530920.hpc3-head1.unitn.it` completed with PBS exit 0 on
    `hpc3-g05-n02`, one H100 NVL (95,830 MiB) under an exclusive node allocation.
    Start 18:40:12 CET, scheduler walltime **30m37s**. The preparatory probe
    `530919` also passed (1m11s). No commit, push or further GPU job was performed.
    
    ## Verified scope
    
    - 200 questions, 199 images, four criteria, two quartets per criterion/question,
      five boundaries: **8,000 quartet/depth records**.
    - **114,830 unique conditions**: overlapping coalitions are intentionally reused.
      All 16 subsets of every quartet are present; fewer than 122,000 conditions
      reflects overlap, not missing work.
    - Repeated CPU audit passes. All 1,000 full-retention checks have exactly zero
      observed logit/probability discrepancy. The probe also checked uncached suffixes.
    - The first five candidate examples, including cosine hashes and all metadata,
      reproduce exactly between the independent probe and main selection runs.
    - FP16, no quantization, FP32 probability/log-probability, original RoPE positions,
      no reference OCR, fixed target first-answer token. Package/model revisions match
      the earlier experiments; see the saved config and manifest.
    
    ## Main observation
    
    All numbers below are **probability points, not answer accuracy**. Average repeats
    and questions within each image, then give all 199 images equal weight.
    
    | Boundary 0 criterion | Joint gain over empty visual set | Excess over singleton additivity | Mean absolute H4 |
    |---|---:|---:|---:|
    | Uniform | +1.578 | +0.052 | 0.087 |
    | Local 2x2 | +1.282 | -0.987 | 0.361 |
    | Similar | +1.481 | -0.517 | 0.117 |
    | Diverse | **+4.628** | **-1.553** | 0.115 |
    
    Diverse minus uniform joint gain is **+3.050 pp**, paired image-bootstrap 95%
    interval **[+1.543, +4.909] pp**. This supports an exploratory early selection
    advantage under this intervention. It does **not** establish synergistic coding:
    the sum of diverse singleton gains is +6.180 pp, exceeding its joint +4.628 pp.
    Its excess has interval [-2.492, -0.711] pp. Uniform excess has interval
    [-0.129, +0.236] pp, and no positive mean excess is established there either.
    First-token log gains at boundary 0 are +0.0614 nats (uniform), +0.0048 (local),
    -0.0198 (similar), +0.3457 (diverse); thus some response-scale dependence remains.
    These are descriptive log means, without separate log-gain confidence intervals.
    
    ## Depth
    
    | Boundary | Uniform joint gain | Local joint gain | Similar joint gain | Diverse joint gain |
    |---|---:|---:|---:|---:|
    | 0 | +1.5777 | +1.2817 | +1.4813 | +4.6276 |
    | 8 | +0.2504 | +0.1596 | -0.0058 | +0.3718 |
    | 16 | +0.0268 | +0.0078 | -0.0056 | +0.0642 |
    | 24 | +0.0144 | -0.0105 | -0.0137 | +0.0119 |
    | 28 | +0.0068 | -0.0061 | -0.0081 | +0.0028 |
    
    Changing candidate policy has not revealed a large late-layer group benefit.
    Small late effects still require precision/context controls; zero no-op error
    does not establish their numerical accuracy. Text states retain earlier image
    evidence, so these are conditional residual visual-token effects.
    
    ## Event counts and candidate geometry
    
    The unchanged original event (all |singleton gains| <1 pp, joint gain >5 pp,
    excess >2 pp) occurs **zero times for all criteria and depths**. The stricter
    all-proper-subsets-negligible event is also absent. Zero observations do not
    prove zero population prevalence.
    
    Without requiring negligible singletons, groups with joint gain >5 pp and excess
    >2 pp at boundary 0 number: uniform **8/400 (7 images)**, local **2/400 (2 images)**,
    similar **8/400 (7 images)**, diverse **5/400 (4 images)**. At boundary 8: uniform
    2/400 and diverse 2/400, each on two images; none for other criteria. At 16/24/28
    all counts are zero. These filters are descriptive, not hypothesis tests.
    
    | Criterion | Mean within-group cosine | Mean Manhattan patch distance |
    |---|---:|---:|
    | Uniform | 0.357 | 16.22 |
    | Local | 0.541 | 1.33 |
    | Similar | 0.896 | 9.46 |
    | Diverse | 0.011 | 15.72 |
    
    The selector changes representation similarity as intended. Similar groups are
    also spatially closer than uniform; that association prevents attributing their
    effects exclusively to representation similarity. Diverse and uniform have
    similar mean spatial spread, but this is not a matched-geometry causal control.
    Candidates are selected from pre-decoder embeddings and are not question-conditioned.
    
    ## Statistical limits and decision
    
    5,000 paired image-cluster bootstrap resamples, seed 2026111602. Intervals are
    pointwise, exploratory and uncorrected for multiple comparisons. Resampling
    conditions on these two candidate repeats and does not cover numerical error or
    the validity of tiny-set interventions. The images were already used in exploration;
    this is not held-out confirmation. H4 magnitude is not beneficial joint utility.
    
    The result strengthens the case for investigating **selection utility separately
    from functional interaction**. A positive early selection advantage is present,
    but the hypothesis of individually negligible tokens rescued by grouping remains
    unsupported here. Prioritise matched background contexts and precision controls
    before larger groups or a claimed group-preserving pruning method. A future pruning
    evaluation must measure full answers, realistic token budgets and selection cost.
    
    ## Timing, memory and evidence
    
    Measured suffix inference: **1,608.46 s (26m48s)**; median condition **13.14 ms**.
    Maximum reported inference allocation: **13.55 GiB**, excluding model-selection
    stage and not equivalent to driver memory. Scorer model load: **3.15 s**;
    separate selector load **3.66 s**, summed candidate extraction/selection **25.30 s**.
    GPU guard, startup, checks, file output and CPU audits account for remaining walltime.
    Warm-up is excluded from recorded condition latency.
    
    At the same number of candidates/depths, 1,000 questions would imply roughly
    **2.2 h suffix inference / 2.5 h total** by linear extrapolation, not a measured
    large-run benchmark. Different overlap, prompt lengths and I/O can change this.
    
    Raw results remain at:
    `artifacts/representation-groups-explore-530920.hpc3-head1.unitn.it/`.
    Compact evidence saved here: `selected_manifest.json`, `run_config.json`,
    `audit.json`, `analysis.json`. The latter contains all means, paired intervals,
    event counts, tail diagnostics, log metrics and raw input hashes.
    
    ```bash
    module load Python/3.11.3-GCCcore-12.3.0
    python3 experiments/group_interactions/verify.py \
      artifacts/representation-groups-explore-530920.hpc3-head1.unitn.it/results \
      --manifest experiments/representation_groups/selected_manifest.json
    OPENBLAS_NUM_THREADS=1 artifacts/analysis-env/bin/python \
      experiments/representation_groups/analyze.py \
      artifacts/representation-groups-explore-530920.hpc3-head1.unitn.it \
      --output experiments/representation_groups/analysis.json
    ```
    # Verified OCR comparison — 2026-11-16
    
    Job `531007.hpc3-head1.unitn.it` completed on 2026-11-15, PBS exit 0,
    **30m16s**, `hpc3-g05-n02`, one H100 NVL under exclusive node placement.
    Start 19:25:20 CET, completion registered 19:55:37. The prerequisite probe
    `531006` also passed. No further GPU computation, commit or push was performed.
    
    ## Validation
    
    200 questions, 199 images, **114,830 conditions**, **8,000 quartet/depth records**,
    five boundaries 0/8/16/24/28. All 1,000 full-retention checks have exactly zero
    observed logit/probability discrepancy. The CPU audit was repeated and passed.
    The OCR probe verified uncached/cached suffixes for subset sizes 0–4.
    
    The paired analysis verifies **every condition's question/image, layer, target
    answer/token IDs, visual offset and retained coalition** against no-OCR job
    `530920`. All example metadata except prompt is identical. Models, versions,
    precision, position policy and thresholds match. The restored OCR strings match
    the official question file exactly; no OCR correction or reselection occurred.
    
    ## Early criterion comparison
    
    Numbers are **probability points for the first reference-answer token**, not
    TextVQA accuracy. Average repeats/questions within image, then weight 199 images
    equally. The joint gain is relative to removing all visual tokens at that boundary.
    
    | Criterion, boundary 0 | Joint gain without OCR | Joint gain with OCR | Additive excess with OCR |
    |---|---:|---:|---:|
    | Uniform | +1.578 | +1.375 | +0.037 |
    | Local 2x2 | +1.282 | +1.290 | -1.355 |
    | Similar | +1.481 | +1.563 | -0.589 |
    | Diverse | +4.628 | **+4.294** | **-1.378** |
    
    With OCR, diverse minus uniform joint gain is **+2.919 pp**, paired image-bootstrap
    95% interval **[+1.432, +4.741] pp**. The early selection advantage remains.
    Its negative additive excess has interval **[-2.162, -0.683] pp**: individual
    gains sum to +5.672 pp, exceeding the quartet's joint +4.294 pp. This does not
    support a mean superadditive benefit. Uniform excess is +0.037 pp, interval
    [-0.154, +0.268] pp. Local/similar excess means are also negative.
    
    The OCR-minus-no-OCR early joint-gain differences are -0.203 pp (uniform),
    +0.008 pp (local), +0.081 pp (similar), -0.333 pp (diverse). All four exploratory
    intervals include zero. This does not establish equivalence between OCR modes.
    
    ## All measured depths with OCR
    
    | Boundary | Uniform joint gain | Local joint gain | Similar joint gain | Diverse joint gain |
    |---|---:|---:|---:|---:|
    | 0 | +1.3752 | +1.2900 | +1.5627 | +4.2942 |
    | 8 | +0.0450 | -0.0230 | -0.0299 | +0.0861 |
    | 16 | +0.0176 | +0.0065 | +0.0079 | +0.0112 |
    | 24 | +0.0019 | -0.0033 | -0.0017 | -0.0084 |
    | 28 | +0.0019 | +0.0000 | +0.0019 | +0.0020 |
    
    No large late-layer benefit appears. At boundary 8, diverse joint gain decreases
    from +0.3718 to +0.0861 pp, paired difference **-0.2858 pp**, interval
    [-0.5056, -0.0950] pp. Uniform and local also decrease with pointwise intervals
    below zero there; similar's interval crosses zero. These are exploratory contrasts,
    not corrected confirmatory tests or evidence of a universal horizon.
    
    ## Interaction events
    
    The original event — all |singleton gains| <1 pp, joint gain >5 pp and additive
    excess >2 pp — occurs **zero times for every criterion at every depth**. The
    stricter event requiring negligible effects for every proper subset is also zero.
    Thus the earlier qualitative outcome persists with the official OCR prompt.
    
    Without the negligible-singletons requirement, positive joint/excess events at
    boundary 0 are uniform **3/400 (3 images)**, local **3/400 (3 images)**, similar
    **7/400 (6 images)** and diverse **9/400 (7 images)**. At boundaries 8/16/24/28
    there are none for any criterion. These are descriptive event filters, not
    independent trials or significance tests.
    
    Large absolute H4 is not a beneficial event: at boundary 0, |H4| >1 pp occurs
    6/400, 15/400, 12/400 and 9/400 times respectively. A few |H4| >1 pp terms also
    exist at 24/28, but no corresponding positive joint/excess events. Raw H4 signs,
    magnitudes and tails are included in `analysis.json`.
    
    ## Baselines and interpretation
    
    Full-model mean target-token probability is **18.682% without OCR vs 18.220%
    with OCR**, difference -0.462 pp, interval [-1.058, +0.032] pp. This fixed-target
    probability is not generated-answer accuracy. OCR does not uniformly improve
    this particular score; source OCR may be incomplete or erroneous.
    
    At boundary 8 the empty-visual baseline is **16.727% without OCR vs 17.786%
    with OCR**. Because this baseline also changes, reduced joint gain must be
    interpreted as a conditional marginal effect, not simply lower total answer
    probability. At deep boundaries, preserved text states have already processed
    the image. Empty-visual interventions there are not image-free input runs.
    
    5,000 paired image-cluster bootstrap replicates, seed 2026111602; pointwise
    exploratory 95% percentile intervals, no multiplicity correction. Candidate
    sampling and numerical error are not covered. The 200 questions were already
    used for exploration, so this is not held-out confirmation. Tiny late effects
    and high-order cancellation still have numerical limits; exact-zero no-op
    checks establish harness consistency, not FP16 accuracy.
    
    **Decision:** keep the paper-style retain-only intervention and first-token
    measurement for the main research comparison. These four candidate policies
    support an early utility advantage for diversity but do not currently support
    the proposed pattern of negligible individual effects rescued by grouping.
    Do not infer absence of all shared coding or propose a group-preserving method
    solely from these results. The prompt now matches the official OCR condition;
    candidate policies, sampled depths and interaction decomposition remain project
    extensions, not an exact reproduction of the complete paper experiment suite.
    
    ## Runtime, evidence and reproduction
    
    Measured suffix inference **1,633.41 s (27m13s)**, median condition **13.40 ms**,
    maximum reported inference allocation **13.69 GiB**, model loading **3.23 s**.
    No selection was recomputed. The generic `analysis.json` timing fields
    `selector_load_seconds` / `selection_seconds` come from the inherited selection
    manifest and describe the preceding no-OCR run; do not count them in this OCR
    run. `paired_analysis.json` records the actual OCR timing with selection cost 0.
    
    At fixed candidates/depths, linear extrapolation gives about **2.3 h suffix
    inference / 2.5 h total for 1,000 questions**, subject to prompt lengths, overlap
    and I/O. This is not a measured larger-run benchmark.
    
    Raw results: `artifacts/representation-groups-ocr-explore-531007.hpc3-head1.unitn.it/`.
    Compact files here: frozen `manifest.json`, `analysis.json`, `paired_analysis.json`,
    `run_config.json`, `audit.json`, `SHA256SUMS`. All examples/coalitions and raw input
    hashes are preserved; large condition files remain Git-ignored.
    
    ```bash
    module load Python/3.11.3-GCCcore-12.3.0
    python3 experiments/group_interactions/verify.py \
      artifacts/representation-groups-ocr-explore-531007.hpc3-head1.unitn.it/results \
      --manifest experiments/representation_groups_ocr/manifest.json
    OPENBLAS_NUM_THREADS=1 artifacts/analysis-env/bin/python \
      experiments/representation_groups/analyze.py \
      artifacts/representation-groups-ocr-explore-531007.hpc3-head1.unitn.it \
      --output experiments/representation_groups_ocr/analysis.json
    OPENBLAS_NUM_THREADS=1 artifacts/analysis-env/bin/python \
      experiments/representation_groups_ocr/compare.py \
      artifacts/representation-groups-explore-530920.hpc3-head1.unitn.it \
      artifacts/representation-groups-ocr-explore-531007.hpc3-head1.unitn.it \
      --output experiments/representation_groups_ocr/paired_analysis.json
    ```
    # Semantic candidate results — verified 2026-11-16
    
    **Completed successfully.** Job `533941.hpc3-head1.unitn.it`, PBS exit 0,
    44m14s on one H100 NVL under exclusive node placement, `hpc3-g05-n01`.
    Start 12:15:50 CET, completion registered 13:00:05 on November 16.
    No further GPU job, commit or push was performed.
    
    ## Verification
    
    All **181,200 unique conditions**, **12,890 quartet/depth observations** and
    1,000 full-retention checks are present. Observed full-retention logit/probability
    discrepancy is exactly zero. Candidate audit passed for all 200 questions;
    the independent output audit was repeated and passed. Probe `533584` also passed
    (1m16s, 1,008 conditions, 70 group/depth records, uncached/cached checks).
    Environment/model revisions and official OCR prompts match the preceding run.
    
    The original first-target-token probability measurement and thresholds are kept.
    Candidates are selected before interventions, without target answers or utility
    scores. The result below must be interpreted with the tokenization caveat.
    
    ## Early utility: full 200-question comparison
    
    Equal-image weighting over 199 images; average repeats/questions within image.
    All values below are **probability points**, not generated-answer accuracy.
    
    | Criterion, boundary 0 | Joint gain over empty visual set | Additive excess |
    |---|---:|---:|
    | Uniform | +1.375 | +0.037 |
    | Local | +1.290 | -1.355 |
    | Similar | +1.563 | -0.589 |
    | Diverse | +4.294 | -1.378 |
    | Question top | **+5.785** | **-4.711** |
    | Question diverse | **+5.054** | **-2.042** |
    
    Question-top minus uniform gain is +4.410 pp, paired exploratory 95% interval
    [+2.531, +6.596] pp; question-diverse minus uniform is +3.679 pp,
    [+2.040, +5.644] pp. This shows a utility advantage under the measured response,
    not average superadditivity. Question-top excess is -4.711 pp,
    [-7.467, -2.310] pp; question-diverse excess -2.042 pp, [-3.397, -0.897] pp.
    
    ## Same-word comparison on the identical eligible subset
    
    Only 89 questions (89 images) admit two distinct same-word quartets according
    to the predefined geometry rule. Restrict every criterion to these images.
    
    | Criterion, boundary 0 | Joint gain | Additive excess |
    |---|---:|---:|
    | Uniform | +1.535 | -0.026 |
    | Local | +1.436 | -1.369 |
    | Similar | +1.436 | -0.505 |
    | Diverse | +4.993 | -0.933 |
    | Question top | +6.269 | -4.546 |
    | Question diverse | +5.045 | -1.890 |
    | Same word | **+1.642** | **-0.054** |
    
    Same-word minus uniform joint gain is +0.107 pp, interval [-1.096, +1.436] pp.
    No clear average advantage is established; this does not establish equivalence
    or absence of word-level joint coding. Coverage, detector boxes and selecting
    only four patches constrain this test.
    
    ## Depth profiles for the new criteria
    
    | Boundary | Question top (200 questions) | Question diverse (200) | Same word (89) |
    |---|---:|---:|---:|
    | 0 | +5.7852 | +5.0537 | +1.6418 |
    | 8 | -0.0389 | -0.0022 | -0.0585 |
    | 16 | -0.0040 | +0.0124 | +0.0076 |
    | 24 | -0.0045 | -0.0073 | -0.0054 |
    | 28 | +0.0000 | -0.0038 | -0.0011 |
    
    No large late-layer mean benefit emerges under these policies. Small signed
    effects require caution about FP16, response scale and preserved text states.
    The same-word column has a different image population; use the matched numeric
    export for cross-criterion comparisons at each depth.
    
    ## Two flagged quartets, one image
    
    The unchanged low-singleton/high-joint event occurs **2/400 times for question_top
    at boundary 0, both on question 38048 / image 803e0332090b144f**. This is **one
    image out of 199**, not two independent confirmations. One is ranks 1–4; the
    other ranks 5–8. No such event occurs for any other policy or boundary.
    The stricter event requiring negligible effects for every proper subset occurs
    zero times throughout the experiment.
    
    Question: “What pages are they reading?” Reference: `88 89`.
    
    | Rank band | Maximum absolute singleton gain | Joint gain | Excess | H4 | Maximum proper-subset gain magnitude |
    |---|---:|---:|---:|---:|---:|
    | 1–4 | 0.051 pp | +5.169 pp | +5.337 pp | +1.472 pp | 2.429 pp |
    | 5–8 | 0.122 pp | +9.932 pp | +9.846 pp | +3.029 pp | 3.451 pp |
    
    These are functional nonadditive effects under the fixed probability metric.
    They are not evidence that all four tokens are necessary: some proper subsets
    have appreciable effects, and neither passes the stricter event. The H4 terms
    change sign in log-probability (-1.017 and -0.913 nats), illustrating response-
    scale dependence. This is an exploratory case on already explored images.
    
    ### Tokenization caveat: what the event actually scores
    
    The encoded target `88 89` is `[29871, 29947, 29947, 29871, 29947, 29929]`.
    The first piece **29871 is the standalone SentencePiece boundary `▁`**, which
    decodes to an empty string by itself. Thus these two events measure a change
    in the probability of emitting a boundary piece, **not either page-number digit**.
    The reference rule in the imported official `llava/eval/llava_tokenizer.py`
    (lines 98–99) also uses `tokenizer.encode(..., add_special_tokens=False)[0]`.
    This is a limitation of the retained operational measurement, not a silently
    changed target rule. No conclusion about reconstructing `88 89` is justified.
    
    A CPU SentencePiece audit of all 200 frozen references finds **41/200** begin
    with this standalone piece. Event token IDs were additionally checked in the
    actual raw inference conditions. Preserve the paper-style primary measure;
    any future content-token or full-answer validation must be a separately labelled
    analysis with explicit conditioning, not a replacement of these recorded results.
    
    ### Padding caveat
    
    Each flagged quartet contains **three patches entirely in square padding** and
    one patch overlapping the original image. Original image dimensions 1024x768;
    vertical padding is 128 pixels on each side before square resizing. The two
    quartets are `[444,557,559,569]` and `[289,542,574,575]`.
    
    Across all images, the question-top policy selects about **50.4%** patch centers
    in padding, versus **24.5%** for uniform and **26.9%** for question-diverse.
    These are equal-image-weighted fractions of selected centers. This is evidence
    that attention-based selection is not straightforward localization of relevant
    image content. However, CLIP patch representations are contextual: padding-region
    tokens can carry information from the image, so geometric padding is not proof
    that their hidden states are uninformative. No attention-sink mechanism is proven.
    
    ## Interpretation and statistical limits
    
    These policies increase early first-token utility, but the sample does not
    support broad positive mean superadditivity. The new threshold events are confined
    to one image and a boundary-token target. They should be reported as a diagnostic
    case and measurement limitation, not a robust semantic joint-coding discovery.
    Same-word grouping yields no clear gain over matched random groups here.
    
    5,000 paired image-cluster bootstrap replicates, seed 2026111604; pointwise,
    exploratory 95% percentile intervals without multiplicity correction. They
    condition on candidates and do not cover numerical error. Images have already
    been explored; no held-out confirmation. Record counts are not independent
    observations. Selection from block 2 also evaluated at boundary 0 is diagnostic,
    not a deployable pre-decoder pruning algorithm. No OCR, contexts, targets,
    thresholds or candidate IDs were changed after seeing results.
    
    ## Timing and evidence
    
    Measured suffix inference **2,487.37 s (41m27s)**, maximum recorded inference
    allocation **13.69 GiB**, scorer model load **2.67 s**. Question-candidate
    selection load **2.71 s**, summed extraction/selection **12.44 s**; inherited
    old selection timing is not a new cost. The remainder of 44m14s includes
    startup, full checks, warm-up, I/O and audits. Warm-up is excluded from suffix
    condition timings. Allocation is not total driver memory.
    
    At unchanged policy/coverage/depths, linear extrapolation to 1,000 questions
    would imply roughly **3.5 h suffix inference / 3.7 h total**, subject to word
    eligibility, prompt lengths, overlap and I/O. This is not a measured larger run.
    
    Compact evidence: `analysis.json` (both populations, paired intervals, rank-band
    diagnostics, cases and geometry), `event_conditions.json` (all 32 relevant raw
    conditions), `tokenization_audit.json`, `selected_groups.json`, config/audits and
    SHA256SUMS. Full raw run remains Git-ignored at
    `artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it/`.
    
    ```bash
    module load Python/3.11.3-GCCcore-12.3.0
    python3 experiments/group_interactions/verify.py \
      artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it/results \
      --manifest artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it/manifest.json
    OPENBLAS_NUM_THREADS=1 artifacts/analysis-env/bin/python experiments/semantic_groups/analyze.py \
      artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it --output experiments/semantic_groups
    .venv/bin/python experiments/semantic_groups/audit_targets.py \
      artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it/manifest.json \
      --output experiments/semantic_groups/tokenization_audit.json
    ```
    # Measurement-validity calibration — 16 November 2026
    
    Job **536201.hpc3-head1.unitn.it** completed with PBS exit status 0 on
    `hpc3-g05-n01`, one NVIDIA H100 NVL, in **48m47s** (17:18:28–18:07:16 CET).
    The allocation was exclusive. LLaVA-1.5-7B, FP16, no quantization, official OCR
    prompts, PyTorch 2.1.2/CUDA 12.1, Transformers 4.37.2, FlashAttention 2.5.9.post1.
    Exact model revisions and configuration are in
    [calibration_results/config.json](calibration_results/config.json).
    
    All **17,770 conditions** and **205 image/depth units** passed the completeness,
    frozen-input, arithmetic and official TextVQA scoring audit, independently rerun
    after completion. No generation hit the 128-token cap (maximum observed: 17,
    including EOS). Full-retention metrics and generated token sequences are identical
    across all five intervention boundaries for each image. This does not establish
    that all pruned conditions are numerically insensitive.
    
    ## What was measured
    
    There are **40 calibration images**, with 20 starting their frozen reference with
    the standalone SentencePiece boundary token 29871 and 20 starting with another
    token. These are previously explored images, not a held-out sample. The known
    case 38048 is an additional diagnostic, excluded from aggregate estimates.
    
    Each calibration image has two quartets per selection criterion: uniform,
    representation-diverse, and question-attention top-ranked. Every subset of each
    quartet is measured at boundaries 0, 8, 16, 24 and 28, sharing repeated conditions.
    The 1,200 calibration group/depth records are not 1,200 independent observations.
    
    Below, a **gain** means retaining the quartet minus retaining no visual tokens
    from the intervention boundary onward. Text states and shallower-layer caches
    are preserved. In deeper interventions, the empty condition can still contain
    visual information in text states and earlier caches. OCR remains available.
    This is a severe retain-only diagnostic, not a practical pruning comparison.
    
    Probability and score differences are in percentage points (pp). Mean sequence
    log likelihood is in nats per reference token, excluding EOS. Higher is better.
    Each image receives equal weight, averaging its two groups per criterion first.
    Intervals are 5,000-replicate paired image bootstrap 95% intervals, **pointwise
    and exploratory**, without correction for the many comparisons. Twenty images
    per stratum cannot establish equivalence, absence of effects, or rare-event rates.
    
    ## Early-layer findings
    
    Boundary 0, 20 images whose reference starts with token 29871:
    
    | Selection | First-token gain (pp) | Mean reference log-likelihood gain | Mean gain excluding boundary tokens | Generated TextVQA score gain (pp) |
    |---|---:|---:|---:|---:|
    | Uniform | +4.831 | +0.0526 | +0.0190 | −4.25 |
    | Diverse | +19.969 | +0.0720 | −0.0547 | +2.50 |
    | Question top | +28.457 | +0.1438 | −0.0468 | 0.00 |
    
    For question-top, the first-token gain interval is **[+15.30, +43.18] pp**;
    the TextVQA gain interval is **[−20, +20] pp**. The reference mean-log gain
    interval is [+0.0144, +0.2720], while excluding boundary tokens gives
    [−0.1810, +0.0346]. Thus a large, consistently positive first-token signal does
    not automatically transfer to content-token likelihood or actual answer benefit.
    The zero mean score gain hides individual improvements and deteriorations.
    Excluding boundary tokens still conditions on them in the reference prefix: it
    is a sensitivity diagnostic, not marginalization over answer formatting.
    
    Question-top minus uniform gives +23.626 pp on the first token
    ([+11.263, +37.220]), but only +4.25 pp in TextVQA score ([−11.5, +20.0]).
    These data do not establish an accuracy advantage of question-top over uniform.
    
    Among the **34/40 question-top groups** with first-token gain >1 pp, spanning
    17 images, 4 improve TextVQA score, 28 leave it unchanged and 2 worsen it.
    Twenty of those 34 have nonpositive mean log-likelihood gain after excluding
    boundary tokens. These are dependent, descriptive counts; unchanged score can
    also reflect the discreteness of greedy decoding and evaluation.
    
    Boundary 0, the 20 images with another initial reference token:
    
    | Selection | First-token gain (pp) | Mean reference log-likelihood gain | Generated TextVQA score gain (pp) |
    |---|---:|---:|---:|
    | Uniform | −0.0056 | −0.0511 | +10.50 |
    | Diverse | −0.0091 | −0.1688 | +10.75 |
    | Question top | −0.0100 | −0.4278 | +12.50 |
    
    Here the frozen first-token probabilities are tiny, even for the full model:
    mean **0.03772%**, while its official TextVQA score is **53%**. The strata differ
    in answer type and length as well as tokenization, so comparing them does not
    isolate a causal tokenizer effect. Their deliberately balanced mixture is not
    a population estimate for TextVQA.
    
    ### Exact reference spelling is a second measurement limitation
    
    For **9 of these 20 images**, the full-model answer differs from the frozen
    reference only by capitalization and obtains full TextVQA credit. Examples:
    `no` → `No`, `texas` → `Texas`, `process` → `Process`, `yes` → `Yes`.
    Their first token IDs differ. Nine of the ten fully correct answers in this
    stratum have this case-only mismatch. Another correct answer matches a different
    accepted annotation rather than the selected canonical reference.
    
    The reference was normalized during our target preparation. Official evaluation
    accepts formatting variants and multiple answers, while exact-token probability
    targets one spelling. **Sequence likelihood alone does not remove this mismatch.**
    This is established for our frozen targets, not a measured claim about the exact
    frequency in the authors' experiments or their reference-selection pipeline.
    
    ### Candidate rankings depend on the metric
    
    For the marker stratum at boundary 0, comparing all 15 candidate pairs within
    each image yields 300 dependent comparisons:
    
    - First-token versus mean sequence log-likelihood: 201 concordant, 99 discordant.
    - First-token versus mean nonboundary log-likelihood: 127 concordant, 173 discordant.
    - First-token versus teacher-forced mean probability: 240 concordant, 60 discordant.
    - First-token versus TextVQA score: 30 concordant, 10 discordant, **260 tied**.
    
    For the other-token stratum, sequence-log rankings agree much more often
    (271/300); TextVQA again has many ties (267/300). These observations do **not**
    support the blanket claim that the first-token signal is uncorrelated with utility.
    The arithmetic average of token probabilities can behave differently from log
    likelihood; neither is interchangeable with generated-answer accuracy.
    
    ## The previously flagged case
    
    Question 38048, “What pages are they reading?”, frozen reference `88 89`.
    Its first reference token is the standalone boundary piece, not the digit 8.
    All values below are from the new run at boundary 0.
    
    | Visual set | First-token probability (%) | Mean reference log likelihood | Generated answer | TextVQA score |
    |---|---:|---:|---|---:|
    | Empty | 0.2100 | −4.0306 | Reading | 0 |
    | Question-top ranks 1–4 | 5.3786 | −3.0754 | Problems | 0 |
    | Question-top ranks 5–8 | 10.1422 | −2.8149 | Reference | 0 |
    | Full 576 tokens | 75.2343 | −2.0833 | 109 | 0 |
    
    The two quartets still satisfy the original first-probability event criterion.
    They also improve sequence log likelihood and nonboundary conditional likelihood,
    so the observation is **not solely a boundary-token effect**. Nevertheless, neither
    produces the correct answer, and the full model is also wrong. This is a useful
    diagnostic of the gap between likelihood changes and decoding, not evidence of
    practical answer recovery or a general joint-coding phenomenon. The previous
    padding/context limitations still apply. No additional calibration quartet meets
    the original first-token event criterion at any tested depth.
    
    The case's four-way inclusion–exclusion effects also change sign across scales:
    first-token probability gives +1.472 and +3.029 pp, whereas mean reference log
    likelihood gives −0.1480 and −0.0932 nats/token. Excess over singleton gains remains
    positive for the reference log likelihood (+0.5618 and +0.5859 nats/token).
    Excess over singletons and the pure four-way term therefore answer different
    questions; neither sign alone establishes information-theoretic shared coding.
    
    ## Depth, numerical precision and coverage
    
    The large early first-token gains generally diminish at later boundaries. For
    question-top in the marker stratum, first-token gain goes from +28.457 pp at 0
    to −0.0073 at 8, +0.1011 at 16, +0.0137 at 24 and +0.0362 at 28. Other metrics
    show small residual effects, with occasional changes in discrete answers. These
    data neither demonstrate literal zero information at depth nor contradict the
    paper's broad horizon result. The paper already includes a sequence diagnostic;
    see [the source audit](UPSTREAM_METRIC_AUDIT.md) before describing novelty.
    
    Main-run full-retention structural checks passed with no warnings. Across all
    conditions, however, canonical prefill versus parallel teacher-forcing first
    probabilities differ by up to **0.41366 pp** in the marker stratum (0.00339 pp in
    the other stratum). The separate probe's matched FP32-eager versus FP16-eager
    differences reached **1.1497 pp** on 68 conditions from two images. These are
    different comparisons and neither is a universal numerical error bound. Main-run
    checks only repeat the full-retention reference; the stronger pruned/cache checks
    were conducted in the probe. Small late-layer effects and cancellation-based
    interaction estimates need targeted precision confirmation before interpretation.
    
    Generated-prefix reference coverage is incomplete in **1,295/8,795** marker
    conditions and **2,390/8,815** other-token conditions because generation ends
    before the entire reference is covered. This is not hitting the generation cap.
    The JSON reports secondary free-prefix comparisons only when both matched
    conditions cover the whole reference, with eligible counts. That selection depends
    on the outcome and cannot replace the fixed-sample primary analysis. It is not
    claimed to reproduce Appendix 12 exactly.
    
    ## Assessment and next experiment
    
    The most defensible direction now is **validating visual-token utility measures
    against answer content and actual task performance**, retaining joint coding as
    the motivating question. This calibration supplies concrete metric disagreements
    and a reference-formatting confound, but does not refute the paper or establish a
    better pruning algorithm. Another large search for rare first-token events alone
    would have a weak evidential return.
    
    Before scaling, freeze a target/metric comparison with:
    
    1. The existing first-token measure unchanged for continuity.
    2. Sequence likelihood for explicitly defined answer variants, including original
       annotation spellings and case variants selected without looking at model
       outputs. Treat their aggregate as a defined finite-set proxy, not the exact
       probability of the complete TextVQA equivalence class. Deduplicate variants;
       account for lengths/EOS and avoid double-counting prefix-overlapping strings.
    3. Actual greedy generation scored with the official evaluator as the practical
       endpoint; retain the original reference likelihood as a diagnostic.
    4. Prespecified paired image-level comparisons of candidate rankings/utility,
       and FP32 checks on a small, outcome-blind subset plus separately labelled
       interesting cases. Keep OCR and intervention conditions fixed.
    
    Then use **new image-disjoint data**, with a natural-frequency sample plus an
    explicitly labelled stratified diagnostic if needed. Around 200–500 images is a
    reasonable budget range, not a power guarantee; determine the final number from
    the primary paired endpoint and the smallest effect worth detecting. Keep the
    known case and these 40 explored images out of confirmation. Avoid interpreting
    a change in formatting or a log-scale interaction as information-theoretic synergy.
    
    ## Runtime, evidence and reproduction
    
    - Model loading: **3.074s**, with existing local caches.
    - Teacher-forced likelihood passes: **540.686s** (9m01s).
    - Generation, decoding and official per-answer scoring: **2,296.904s** (38m17s).
    - Measured condition work: **2,837.589s** (47m18s), excluding warm-up/checks.
    - Peak allocated GPU memory, including weights: **13.907 GiB**.
    - Calibration cost: **70.253s/image** for six quartets and five boundaries.
    
    At the same protocol and observed lengths, 200 images project to **3.90h** and
    500 to **9.76h** of measured condition work on one H100, plus setup/check overhead
    and queue time. Extra reference variants or longer answers increase the cost.
    Split a 500-image run into several audited jobs: one job would exceed the observed
    shortGPUQ limit. Exclusive placement can reserve the whole node despite using
    one GPU, so these are elapsed execution estimates, not billing estimates.
    
    Raw outputs remain under the ignored directory
    `artifacts/measurement-validity-calibration-536201.hpc3-head1.unitn.it/`.
    Compact evidence, all 1,210 group/depth effects (including the known case), selected
    answers, hashes, intervals and plots are in [calibration_results/](calibration_results/).
    The known case is excluded from all calibration summaries.
    
    ```bash
    qstat -fx 536201
    module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
    .venv/bin/python experiments/measurement_validity/verify.py \
      artifacts/measurement-validity-calibration-536201.hpc3-head1.unitn.it/results
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 artifacts/analysis-env/bin/python \
      experiments/measurement_validity/analyze.py \
      artifacts/measurement-validity-calibration-536201.hpc3-head1.unitn.it \
      --output experiments/measurement_validity/calibration_results
    ```
    
    No additional GPU job was submitted for this analysis. No commit or push.
    # Audit of the upstream sequence-metric claim
    
    Reviewed 2026-11-16. Source snapshot imported at
    `75909b2936a13d7214e83514f0bc0cb9cc91139e`; attribution/license in
    [UPSTREAM.md](../../UPSTREAM.md). No upstream source changes for this experiment.
    
    ## What is explicit
    
    - [Paper v2, Appendix 12 / Figure 14](https://arxiv.org/html/2512.07580v2#S12)
      describes an alternative based on averaging reference-token probabilities
      along the generated sequence, reports a depth decline, and compares standalone
      versus marginal contribution. It does not describe joint sequence log likelihood
      as the evaluated metric. These reported results have not been independently
      reproduced here.
    - Imported `llava/eval/llava_tokenizer.py:98–99` takes
      `tokenizer.encode(gt_label, add_special_tokens=False)[0]`.
    - `scripts/v1_5/cal_info/textvqa.sh` requests first-token logits for no visual
      tokens and 2x2 windows using the official OCR question file.
    - `modeling_llama_self.py`'s greedy loop saves `next_token_logits` while
      `first_output` is true, then clears that flag. The recorded logits are for the
      initial prediction, not a sequence trace.
    - Searches across the imported Python/shell sources for sequence-level metric
      names, target handling and saved logits did not identify a separate implementation
      of Figure 14. Absence from this identified path is not proof that no author
      implementation exists elsewhere.
    
    ## Unresolved from the available implementation
    
    The exact reference-prefix policy, handling of generated/reference length mismatch,
    EOS and standalone boundary pieces in Figure 14 cannot be established from the
    located code. We therefore do not label a newly chosen definition as an exact
    replication. No author correspondence was sent.
    
    ## Explicit operational metrics implemented here
    
    1. **Primary**: probability of the original first reference token. Same target
       rule as imported code, including standalone boundary piece 29871; evaluated
       from prompt-prefill logits. Parallel teacher-forced first-position differences
       are recorded rather than silently replacing that primary computation.
    2. **Teacher-forced arithmetic mean**: average target-token probability conditional
       on its correct preceding reference tokens. This is not claimed as Figure 14.
    3. **Joint reference log likelihood**: sum of the same conditional log probabilities,
       and its mean per token. Reference EOS is excluded; token IDs are fixed before
       inference. A secondary mean excludes standalone piece 29871 only; it is not
       described as eliminating every nonsemantic token.
    4. **Generated-prefix diagnostic**: reference-token probability at each available
       aligned position along greedy generation. Average only over available positions;
       report reference coverage and do not treat partial averages as complete or
       directly comparable to the full teacher-forced metric. Never continue after EOS
       merely to complete the reference. This is an explicitly defined approximation
       to the broad description, not an exact reproduction.
    5. **Actual output**: greedy generation with EOS/128-token limit, scored against
       all ten annotations with the vendored TextVQA evaluator. Capped outputs are
       flagged, not silently considered complete.
    
    Reference tokens are teacher-forced, not sampled. Image/prompt state computation
    and the pruning intervention stay causal. No full-model answer-prefix cache is
    used in the pruned suffix. In incremental generation, layers before the pruning
    boundary retain their full prompt cache while layers at/after it keep only the
    selected visual rows, matching a one-boundary pruning intervention. Consequently
    new answer tokens can still access visual evidence in shallow layers; this is
    not an experiment that removes all image dependence from the model.
    ✓ • 472ms

## Activity

    $ cat experiments/measurement_confirmation/{STUDY_SUMMARY,NUMERICAL_CHECKS}.md experiments/contextual_removal/RESULTS.md experiments/joint_coding/{STATUS,case_followup/STATUS}.md; cat experiments/{visual_access_confirmation,window_interactions,window_interactions/restoration_replica}/PROTOCOL.md
    # Completed measurement study: defensible project claim
    
    The 200-image experiment supplies one fixed primary diagnostic ranking comparison:
    among six visual quartets per image, choose a group using first canonical-token
    probability or finite-set answer probability weighted by official TextVQA score.
    The latter yields **46.95% vs 41.10%**, a paired **+5.85 pp [2.85, 9.30]** at
    boundary 0. The cohort is image-disjoint from preceding exploratory studies;
    the comparison, sample/fallback rule and bootstrap were fixed before inference.
    The full model scores 64.05% with a different visual-token budget.
    
    The claim is limited to **better task-utility ranking in this diagnostic setting**.
    Both measures use reference answers. No deployable pruning method, general
    information-theory estimator, shared coding or refutation of the information
    horizon has been demonstrated by this contrast.
    
    ## What the subsequent checks establish
    
    Component ablations reuse the same 200-image data and are explicitly exploratory:
    
    | Criterion | Selected-answer TextVQA score |
    |---|---:|
    | First canonical token | 41.10% |
    | Canonical sequence, no EOS | 43.95% |
    | Canonical sequence + EOS | 44.95% |
    | Canonical + uppercase-initial spelling + EOS | 46.80% |
    | All frozen spellings + official score weights | 46.95% |
    
    Formatting and termination therefore deserve attention; the combined gain cannot
    simply be attributed to semantic multi-token information. Extra aliases do not
    provide a uniform advantage. Similar observed scores do not prove equivalence.
    See [ABLATIONS.md](ABLATIONS.md) for component contrasts and intervals.
    
    Numerical job **539989**, H100 NVL, completed all 528 conditions in each of three
    profiles (FP16 FlashAttention, FP16 eager, FP32 eager), with successful audits,
    in 19m57s. Boundary-0 findings:
    
    | Cohort | FP16 FlashAttention | FP16 eager | FP32 eager |
    |---|---|---|---|
    | 20 images sampled by IDs alone | 0 score difference between selectors | 0 | 0 |
    | 13 known score-changing diagnostic cases | 13 improvements | 13 improvements | 12 improvements, 1 tie |
    
    The FP16 FlashAttention repeat reproduces original measurements and answers
    exactly on the tested 33 images. In FP32, the first-token selector improves on
    question 37951 (`Glass` → `Borosilicate`), eliminating one original gap. The
    weighted selector's score advantage does not disappear from the remaining 12
    diagnostic cases. Group identities and some generated strings still change.
    
    The two cohorts must remain separate: the diagnostic13 were selected because of
    their favorable original outcomes. They do not estimate a population effect;
    the random20 contain no original score-changing case. This is a numerical stress
    check, not a full FP32 rerun of the 200-image primary contrast. New matched
    FP32/FP16 weighted log-mass differences exceed the original two-image probe's
    0.03286-nat observation, illustrating why that value was never an error bound.
    The original pointwise interval is not an interval for an unmeasured FP32 effect.
    
    ## Compact presentation narrative
    
    1. Motivation: measuring individual-token utility may miss useful coalitions;
       first check whether the response metric measures task-relevant changes.
    2. Controlled setup: fixed OCR prompts, intervention boundary, candidates and
       references; vary the response metric, preserve original first-token measure.
    3. New-image result: show the 200-image paired primary effect and actual scores.
    4. Explanation and controls: component ablations, numerical cohorts and limits.
    5. Joint-contribution study: all-subset answer-set measurements on an explored
       pilot, with E, H4 and decoded complementarity kept distinct. Treat pending
       results as pending; a new-image hypothesis follows calibration only.
    
    The scientific contribution can stand as a measurement-validity study even if
    the joint-coding pilot yields no robust content-level interaction. A positive
    pilot would motivate a separate frozen, image-disjoint confirmation.
    
    ## Evidence
    
    - [Full confirmation results](RESULTS.md) and frozen [protocol](PROTOCOL.md).
    - [Primary/depth figure](results200/oracle_comparison.pdf).
    - [Ablation exports](ablations_results/analysis.json).
    - [Numerical follow-up exports](robustness_results/analysis.json), all profile
      audits/configurations and selections with checksums.
    - [Joint-contribution pilot protocol](../joint_coding/PROTOCOL.md).
    
    All numerical controls use the same loaded checkpoint weights; casting to FP32
    does not reconstruct weight precision absent from the checkpoint. Retain-only
    quartets are severe interventions. Deep empty states retain earlier visual
    evidence, and the paper itself already discusses a sequence diagnostic. The
    new study must not be described as its exact reproduction.
    # Technical probe 538444
    
    Completed on H100 NVL (`hpc3-g05-n01`), 2026-11-16 23:37:06–23:41:11 CET,
    PBS exit 0, recorded walltime 4m04s. Five previously explored images were used,
    so no new confirmation outcomes entered implementation or budget decisions.
    
    FP16 eager and FP32 eager controls each have 68 original conditions at boundaries
    0/24. The five-image FP16 FlashAttention probe has 458 original conditions. All
    three completeness/scoring/variant arithmetic audits passed; no generation hit
    the cap. Every relevant new EOS-terminated variant pass was compared against an
    independent ordinary-model pruning-hook forward for the first frozen variant.
    This complements the existing cache, position and pruning checks.
    
    The existing FP16 cache-versus-parallel probability sensitivity warnings remain:
    5 in eager and 3 in FlashAttention; FP32 has no such warning. They are retained
    in the evidence and do not constitute zero numerical error.
    
    On matched conditions:
    
    | Comparison | Max first-token probability difference | Max finite-set log-mass difference |
    |---|---:|---:|
    | FP16 eager vs FP16 FlashAttention | 0.21239 pp | 0.01516 nats |
    | FP32 eager vs FP16 eager | 1.14967 pp | 0.03286 nats |
    
    There are 68 matched first-token conditions and 12 matched finite-set conditions,
    on only two images. Weighted and unweighted finite-set differences coincide in
    these particular controls; nontrivial weights are also covered by CPU unit tests.
    These observations are not universal bounds and do not prove rank stability
    on the fresh sample. FP32 uses cast loaded weights; greedy generation is not
    repeated in FP32. Small contrasts require caution and possible follow-up.
    
    Measured base cost is 0.16567s per original condition. A variant pass costs
    0.04818s on average **including extra probe-only independent validation work**.
    Budgeting conservatively uses those times and upper bounds before group overlap:
    
    | Sample | Original conditions (upper bound) | Variant passes (upper bound) | Projected work | With 40% headroom + 10min |
    |---|---:|---:|---:|---:|
    | 200 | 92,000 | 46,760 | 4.860h | 6.970h |
    | 500 | 230,000 | 114,960 | 12.123h | 17.139h |
    
    The selected main request must fit the measured budget. Earlier 9.76h for 500
    images concerned the old protocol without variant passes. New references have
    longer tails than this small probe, and actual generation lengths remain unknown.
    Raw probe outputs are retained under the ignored artifact directory; compact
    audits/configuration/checks are versionable in `probe_results/`. Full comparisons
    and timing arithmetic are in `readiness200.json` and `readiness500.json`.
    # Removing four patches from a DivPrune context
    
    PBS job `550693` completed on 18 November 2026 in 3 h 29 min 38 s on a V100 using FP16 eager attention. All 8,320 conditions passed the main audit. The pilot reused 20 previously explored images, with six candidate quartets per image. Both selectors use reference answers and remove the quartet with the smallest sum of isolated patch contributions. Uniform removal averages the scores of all six choices within each image. [Protocol](PROTOCOL.md) · [Configuration](results/config.json) · [Audit](results/audit.json)
    
    | Decoder boundary | Initial tokens | Context score (%) | After first-token choice (%) | After weighted-variant choice (%) | After uniform removal (%) | Images with joint harm and four neutral single deletions |
    |---:|---:|---:|---:|---:|---:|---:|
    | 0 | 72 | 62.50 | 65.50 | 59.00 | 60.75 | 3/20 |
    | 0 | 144 | 64.00 | 64.00 | 62.50 | 60.17 | 2/20 |
    | 20 | 72 | 55.50 | 55.50 | 55.50 | 55.50 | 0/20 |
    | **20** | **144** | **60.50** | **60.50** | **60.50** | **59.33** | **0/20** |
    
    At the prespecified boundary 20 and budget 144, the paired difference in generated TextVQA score was **0.00 percentage points**. The selectors chose different quartets on 14/20 images and tied on score on every image. Only one image had any score variation across the six possible removals. These observations limit the ability of this pilot to distinguish the selectors at depth. [Summary and paired intervals](results/analysis.json) · [Per-image choices](results/decisions.json) · [All candidate outcomes](results/groups.json)
    
    At boundary 0, joint deletion harmed the generated score despite all four single deletions preserving it in three quartets on three images at budget 72 and two quartets on two images at budget 144. Both budgets use the same cohort. The published JSON exports come from the completed run and can be checked with `sha256sum -c SHA256SUMS` inside the results directory.
    # Status — 17 November 2026
    
    - Frozen all-subset pilot and outcome-blind numerical subset prepared. Counts,
      IDs and checksums in `preparation.json` and the three manifests.
    - Four functional-contrast tests pass (additive cancellation, pair-only excess,
      pure four-way term, discrete complementarity without full-order necessity).
      Existing sequence/variant tests pass; Python/shell syntax checks pass.
    - Technical probe **540406.hpc3-head1.unitn.it** submitted. Main inference must
      await complete audited output and the measured runtime gate.
    - Probe observed **Q**, waiting for an assignable exclusive H100; no inference
      has started yet. All compatible nodes have running jobs. Their walltime
      ceilings do not guarantee when they will release resources.
    - CPU continuation **540417.hpc3-head1.unitn.it** registered with
      `afterok:540406.hpc3-head1.unitn.it`, observed **H / dependency hold d**. This is
      the expected dependency hold, not an allocation error. After the probe succeeds,
      it audits source/results and measured budget, then submits one main pilot.
      The main job ID will appear in
      `artifacts/joint-coding-submit-540417.hpc3-head1.unitn.it/submission.json`.
      No main GPU job has been submitted yet; do not manually duplicate the pipeline.
      PBS jobs survive logout. Failure of the probe/gate prevents main submission.
    - Completed measurement study consolidated in
      [STUDY_SUMMARY.md](../measurement_confirmation/STUDY_SUMMARY.md), linking
      confirmation, formatting/alias/weight ablations and numerical controls.
    - No main-pilot or new-image confirmation result is claimed yet. No commit/push.
    
    ## Update — probe completed and main submitted
    
    - Probe **540406** completed on `hpc3-g05-n01`, 2026-11-17 13:01:14–13:03:28
      CET, exit 0, PBS walltime 2m13s. All 340 conditions and 512 variant passes
      audited successfully; new all-subset analysis completed, 24 group/depth records.
    - CPU gate **540417** passed source, completeness and timing checks, but its
      subsequent qsub call exited **175**. The helper captured but did not persist
      qsub stderr, so the precise reason cannot be established from its saved log.
      It did not submit the main job. Do not rely on unattended nested submission
      without verifying the resulting job ID; failure records are preserved.
    - Measured projection: main 5,010.8s, FP16 eager 342.8s, FP32 eager 1,347.2s;
      total **6,700.8s (~1h52)**, or **~2h58** with 50% headroom and startup,
      within the 4-hour ceiling. These are projections, not completion guarantees.
    - After verifying no active/duplicate user job, main **541535.hpc3-head1.unitn.it**
      was submitted from the login node using the unchanged validated source and
      original probe path. Last observed state **Q**, waiting for assignable resources.
      Raw output will be `artifacts/joint-coding-main-541535.hpc3-head1.unitn.it/`.
      No main-pilot result or start time is claimed yet.
    
    ## Update — GPU measurements complete, CPU export repair
    
    - Main **541535** ran on `hpc3-g05-n02`, 2026-11-17 15:31:56–17:02:20 CET,
      PBS elapsed **1h30m23s**. All GPU measurements completed: main 8,790 conditions,
      FP16 eager 704, FP32 eager 704. All three CPU audits passed, no truncations.
    - PBS exit status is **1** because the final comparison exporter attempted to
      serialize a NumPy int64 count. No inference or scoring failed. The sign-change
      count is now explicitly cast to Python int; the CPU comparison is rerun on
      existing saved group effects. Original source snapshot/logs are preserved.
    - Main pilot has 8 decoded-complementarity group/depth events on 4 images, all
      at boundary 0. None exceeds every proper subset; no historical first-token
      flags. These events lie outside the four-image numerical subset and are not
      FP32-verified. A small numerical subset without events cannot validate them.
    - No additional GPU job was submitted for the export correction.
    - Corrected CPU comparison **completed successfully**. Compact analyses, events,
      audits, numerical comparison and repair provenance are in `results/` with
      checksums. PBS's historical exit 1 is retained; this is a recovered CPU-export
      failure, not a scheduler-success claim.
    
    ## Four-case follow-up
    
    - Original FP16 minimal-subset analysis completed: six flagged quartets have
      successful pairs, two require triples; singleton probability effects can be
      substantial despite unchanged decoded score. All qualifying minimal subsets
      are retained in `case_followup/original_analysis/`.
    - Case diagnostic **543173.hpc3-head1.unitn.it** submitted, last observed Q.
      All six quartet controls and all subsets for all four outcome-selected images
      are included at boundary 0, 351 conditions/profile. FP16/FP32 eager with actual
      generation, plus fixed original FlashAttention baseline. See
      [case_followup/PROTOCOL.md](case_followup/PROTOCOL.md). No new-image confirmation
      has been launched; these cases cannot supply a population-frequency estimate.
    
    ```bash
    qstat -f 541535
    qstat -fx 541535
    ```
    
    ```bash
    qstat -f 540406
    qstat -f 540417
    cat artifacts/joint-coding-submit-540417.hpc3-head1.unitn.it/submission.json
    ```
    # Status — 17 November 2026
    
    - Original-data minimal-subset analysis complete on all 24 quartet controls from
      four outcome-selected images. Eight original flags retained; six reach quartet
      score with a pair, two require at least a triple. All 21 inclusion-minimal
      improving subsets and all underlying conditions are exported, not just examples.
    - Frozen manifests, unchanged images/prompts/targets/candidates and source hashes
      validated. Exact count: **351 conditions + 1,414 variant passes per profile**.
      Two CPU tests pass; Python compilation, shell syntax and diff whitespace pass.
    - Cost gate passed: condition work ~454s (7m34s), or ~1,281s (21m21s) with
      50% headroom and 10-minute startup. Requested one-hour ceiling on exclusive H100.
    - Job **543173.hpc3-head1.unitn.it** submitted from the login node; last observed
      **Q**, no numerical case measurements started yet. No nested qsub dependency.
      Profiles FP16 eager and FP32 eager are followed by independent audits and
      matched minimal-subset/functional/decoded comparison on CPU.
    - Outputs will be under `artifacts/joint-cases-543173.hpc3-head1.unitn.it/`.
      Original findings are not yet numerically confirmed on these cases; no new-image
      confirmation, population-frequency claim, commit or push.
    
    ## Completion — checked 18 November 2026
    
    - Job **543173** ran on `hpc3-g05-n02`, **2026-11-17 22:59:27–23:05:38 CET**,
      PBS elapsed **6m10s**, exit **0**. Both profiles completed **351 conditions**
      and passed all audits; no generation was truncated. Final comparison passed.
    - All 8 original decoded-complementarity quartet flags remain in FP16 eager;
      **7/8 remain in FP32 eager**. Each of the four images retains at least one
      positive group. The diverse Toronto Star quartet loses its correct answer
      in FP32, so it is not numerically robust as a decoded event.
    - The Toronto Star question-top repeat-1 quartet remains positive, but its
      minimum successful subset size changes from 3 to 2. The Absinthe event still
      requires a triple. Fixed original minimal-subset comparisons and all 24
      candidate controls are retained in `results/comparison.json`.
    - These are outcome-selected case diagnostics. Seven surviving groups do not
      estimate population frequency, prove shared information or establish practical
      pruning relevance. No larger/new-image experiment was submitted here.
    
    ```bash
    qstat -f 543173
    qstat -fx 543173
    cat artifacts/joint-cases-543173.hpc3-head1.unitn.it/fp32-eager/progress.json
    ```
    # Replica del confronto tra lettura visiva del prompt e della risposta
    
    Usiamo tutte le 100 immagini delle posizioni 401–500 del manifest TextVQA precedentemente mescolato, una domanda per immagine, con OCR. Le prime 200 sono servite alla conferma sulla metrica e le successive 200 allo studio delle finestre. I 214 esempi a livello di immagine esclusi a monte coprono le coorti di baseline ed esplorazione. La regione riservata del manifest era stata preparata con le annotazioni, prima delle inferenze. Includiamo ogni domanda indipendentemente da correttezza del modello, formato della risposta ed esito dei controlli vuoti. Numerosità fissa e nessun arresto anticipato basato sui risultati.
    
    Prima del blocco 1 rimuoviamo tutte le 576 patch e, nel blocco 0, incrociamo la disponibilità delle chiavi visive per il prompt e per i token della risposta. Un quinto braccio rimuove fisicamente tutte le patch prima del blocco 0. Modello, OCR, 128 token massimi di generazione greedy, posizioni RoPE e punteggi pesati delle varianti con EOS seguono il pilot. La misura include anche risposte che ottengono zero. [Protocollo del pilot](../window_interactions/visual_access/PROTOCOL.md)
    
    Gli esiti coprimari sono lo score TextVQA generato e la massa pesata delle varianti in FP32. Per ogni immagine calcoliamo la perdita da blocco del prompt meno la perdita da blocco della risposta, ossia valore con la sola risposta bloccata meno valore con il solo prompt bloccato. L'ipotesi prevede valori medi positivi su entrambi. Usiamo 20.000 bootstrap appaiati per immagine, seme 2026112102, e intervalli percentili bilaterali individuali al 97,5% (Bonferroni per due esiti, copertura familiare nominale 95%). L'ipotesi è confermata secondo il protocollo se entrambi i limiti inferiori superano zero. Il confronto FP16 sulle stesse 100 immagini è un controllo numerico descrittivo.
    
    Riportiamo anche livelli assoluti per tutti i bracci, confronti con il caso ordinario, risposte identiche e chiusura rispetto alla rimozione fisica al layer 0. Le differenze di sequenza e di massa per immagine sono ispezionate, comprese le generazioni troncate. Il run verifica maschere, cache, primo token, completezza delle condizioni, score ufficiale e ricostruzione della massa dalle probabilità salvate. Nessuna esclusione successiva all'inferenza.
    
    Dal root del progetto preparare `input500.json` come nello studio delle finestre, eseguire `python3 experiments/visual_access_confirmation/design_replica.py` e inviare `qsub experiments/visual_access_confirmation/run.pbs`. L'analisi accetta la cartella del run come argomento.
    # Interactions between visual windows across decoder depth
    
    One visual unit is a disjoint 2×2 window on LLaVA's 24×24 projected patch grid. At each boundary the prompt prefix sees the intact image. Text states and original positions are preserved. The model uses official TextVQA OCR prompts and greedy generation. Each image contributes equally.
    
    ## Sample and intervention
    
    The pilot uses ten images selected by fixed seed from the completed 200-image confirmation. The first two are the matched precision controls. The main cohort uses positions 201–400 of the previously shuffled, annotation-only 500-image manifest. Only positions 1–200 received confirmation inference. The earlier baseline images are excluded. Each main image has one question and a nonempty canonical reference. Model correctness plays no role in sampling. Preparing the prior 500-image manifest from the official assets also extracts the images for this study.
    
    For each image use two seeded uniform orderings of eight distinct windows. Keep the first 2, 4 or 8 windows, and measure each window alone. At boundaries 0, 1, 2, 4, 8, 16 and 20 use the same candidates, empty and full controls. For each ordering also compare its uniform pair with an edge-adjacent partner sampled uniformly around the same first window. A uniform partner can itself be adjacent. At 0, 4 and 8 repeat the uniform pair comparison conditioned on four other random windows. The context is sampled independently of the annotations, disjoint from both families, fixed across layers. Neither control changes the primary population.
    
    ## Outcomes and operational horizon
    
    Primary response F is finite EOS-terminated, TextVQA-weighted answer mass, expressed as a probability. For each pair with baseline C, compute singleton gains relative to C, joint gain and J = F(C+A+B) − F(C+A) − F(C+B) + F(C). For larger groups report joint gain minus the sum of all individual window gains. This aggregates all orders of interaction. Repeat the descriptive analysis for first-token probability and generated TextVQA. A decoded event requires a score gain and no improving individual window.
    
    The primary curve is the image-weighted mean of max(J,0) for the two uniform pairs against empty. Also report signed excess, fraction of pairs and images exceeding one percentage point and fraction of images with any decoded event. The retained-singleton comparator is the within-pair average positive singleton gain. The practical margin is fixed at 0.01 for both positive curves, meaning one point of average accepted-answer mass. Pair differences on the two numerical-control images must agree within half that margin across FP16 FlashAttention, FP16 eager and FP32 eager. This is a technical sensitivity check on those cases.
    
    Use 10,000 paired image bootstrap resamples and a joint 95% band based on the maximum absolute centered deviation across both curves and all seven boundaries. Report the first tested boundary with an earlier excess lower bound above the margin, all subsequent excess upper bounds (including the boundary itself) below the margin, and simultaneous singleton lower bound above the margin there. Require at least one later observed boundary and variation between images for each remaining excess estimate. Otherwise report the horizon as unresolved. The result is specific to these interventions, layers and response scale. Figures and secondary paired comparisons use pointwise intervals. Similarity of deep scores alone cannot establish representational independence.
    
    ## Execution
    
    From the repository root, prepare the frozen design once. On a clean checkout first use the baseline data/model setup and run the measurement confirmation preparation script to regenerate its input500.json from official assets. Existing matching manifests are accepted. Raw runs are stored under the ignored artifacts directory.
    
    ```bash
    python3 experiments/window_interactions/prepare.py
    qsub experiments/window_interactions/run.pbs
    ```
    
    The ten-image pilot checks actual vendored first-prediction logits and retained positions for the empty control, corner and interior windows at boundaries 1 and 8. The runner records teacher, variant and generation timings. CUDA events split prefix and suffix timing on the upstream comparison forwards. The report also estimates runtime per main shard from measured condition and variant counts. Review the report and allocation headroom before the main study. Every shard requires the audited pilot report and matching source/design fingerprints.
    
    ```bash
    pilot=artifacts/window-study/pilot-PILOT_JOB_ID
    for i in {00..19}; do
        qsub -v "WINDOW_STAGE=main-$i,WINDOW_PILOT=$pilot" experiments/window_interactions/run.pbs
    done
    ```
    
    Each ten-image shard writes a separate job directory. Retry an incomplete shard in a fresh allocation. Pass exactly one audited directory for each distinct shard to the analysis. The example glob assumes one successful attempt per shard. Use the existing CPU analysis environment with NumPy and Matplotlib.
    
    ```bash
    OPENBLAS_NUM_THREADS=1 artifacts/analysis-env/bin/python experiments/window_interactions/analyze.py \
        --output artifacts/window-study/analysis artifacts/window-study/main-??-*.hpc3-head1.unitn.it
    ```
    
    Outputs include per-group effects, paired contextual and spatial comparisons, per-depth summaries, the simultaneous band, horizon decision, primary-band PDF and two-panel size/depth PDF. Inputs to the bootstrap are images. Repeated groups and layer evaluations of one image stay paired.
    # Replica prospettica della minimalità delle finestre su TextVQA
    
    Stimiamo quanto spesso la lettura visiva del prompt nel primo blocco del decoder cambia la minimalità di uno stesso gruppo di finestre. Il modello è LLaVA-1.5-7B con OCR ufficiale. L’unità di analisi è l’immagine. La frequenza dipende dal metodo e dal numero di gruppi campionati.
    
    ## Campione e criteri congelati
    
    Cento immagini estratte senza reinserimento con seme 2026112103 tra le 2.286 immagini disponibili dopo l’esclusione di 880 immagini degli studi precedenti, inclusa la baseline TextVQA400. Usiamo la domanda con ID più basso per immagine e dieci risposte umane. L’estrazione avviene prima dell’inferenza e include anche immagini con risposte iniziali già corrette. Il campione fisso di 100 consente, con zero eventi, un limite superiore Wilson al 95% di circa il 3,7%. [Coorte, gruppi, riferimenti e hash delle fonti](cohort.json)
    
    Come nello studio sulle finestre, estraiamo per ciascuna domanda due gruppi uniformi di otto finestre distinte sulla griglia 12×12. Ogni finestra contiene quattro patch. Per ciascuna precisione cerchiamo **tutti i sottoinsiemi minimi per inclusione** di almeno tre finestre entro uno dei due gruppi. Un insieme migliora quando la sua risposta greedy supera lo score ufficiale del vuoto nello stesso intervento. È minimo quando nessun sottoinsieme proprio migliora. Un gruppo di otto finestre può contenere un sottoinsieme minimo anche quando il gruppo intero ottiene zero.
    
    Al layer 0 enumeriamo per cardinalità crescente. Un insieme contenente un sottoinsieme già migliorativo è escluso dalla minimalità per definizione, anche se il suo score è sconosciuto. Se il vuoto raggiunge il massimo credito possibile per le dieci annotazioni, nessun insieme può migliorare. Queste due deduzioni danno la stessa classificazione della ricerca esaustiva senza ipotesi di monotonia. Ogni altra condizione viene generata. Condividiamo misure identiche tra i due gruppi.
    
    Al layer 1 misuriamo ogni sottoinsieme dei candidati minimi K0 di quel profilo. Nello stesso esempio confrontiamo la lettura ordinaria con la maschera di tutte le 576 chiavi visive per le query testuali post-immagine del prompt nel blocco 0. Le query della risposta conservano l’accesso. Usiamo lo stesso decoder, SDPA, posizioni RoPE originali, decoding greedy fino a EOS o 128 token, score TextVQA arrotondato a dieci decimali. Per la replica usiamo solo lo score della generazione. Ripetiamo la ricerca in FP32 e FP16, con controllo diretto dei logit e della maschera.
    
    ## Esito e decisione
    
    Un’immagine ha un ripristino se esiste **uno stesso insieme di ID**, minimo in K0, che perde la minimalità al K1 ordinario e la recupera al K1 bloccato, in entrambe le precisioni. L’esito principale è la quota su tutte le 100 immagini. L’esito condizionale usa le immagini con almeno un gruppo minimo K0 identico nelle due precisioni. Un denominatore condizionale vuoto lascia la quota indefinita. Riportiamo intervalli Wilson al 95% per immagine, anche in presenza di zero eventi, e il numero di gruppi come descrizione secondaria. La concordanza delle precisioni è un controllo numerico e ogni immagine entra una sola volta. Eventi concordi documentano la riproducibilità su nuovi esempi. Zero eventi delimitano la frequenza osservabile con questi candidati. Entrambi gli esiti lasciano aperta la localizzazione di un orizzonte in profondità.
    
    ## Esecuzione
    
    Dal root, con i dati ufficiali, le immagini, i pesi locali e i manifest dei precedenti studi disponibili, `python3 experiments/window_interactions/restoration_replica/design_replica.py` verifica o ricrea la coorte. Per ricreare il pool preesistente di 500 immagini si usa `experiments/measurement_confirmation/prepare.py` nell’ambiente del progetto. Il job PBS esegue otto shard della medesima coorte. Un checkpoint atomico per immagine e precisione consente la ripresa di uno shard. L’analisi finale verifica i certificati di esclusione K0, gli score e l’esaustività dei confronti al layer 1 prima di calcolare i denominatori.
    ✓ • 1.18s

## Activity

    $ rg --files experiments | rg 'md$' | sort; git rev-parse --short HEAD; git status --short; find third_party artifacts -name '*.pdf' -not -path '*/site-packages/*'
    experiments/contextual_removal/PROTOCOL.md
    experiments/contextual_removal/README.md
    experiments/contextual_removal/RESULTS.md
    experiments/group_interactions/README.md
    experiments/group_interactions/RESULTS.md
    experiments/group_interactions/STATUS.md
    experiments/group_interactions/analysis/README.md
    experiments/joint_coding/PROTOCOL.md
    experiments/joint_coding/README.md
    experiments/joint_coding/STATUS.md
    experiments/joint_coding/case_followup/ORIGINAL_FINDINGS.md
    experiments/joint_coding/case_followup/PROTOCOL.md
    experiments/joint_coding/case_followup/README.md
    experiments/joint_coding/case_followup/STATUS.md
    experiments/measurement_confirmation/ABLATIONS.md
    experiments/measurement_confirmation/NUMERICAL_CHECKS.md
    experiments/measurement_confirmation/PROTOCOL.md
    experiments/measurement_confirmation/README.md
    experiments/measurement_confirmation/RESULTS.md
    experiments/measurement_confirmation/ROBUSTNESS_PROTOCOL.md
    experiments/measurement_confirmation/STATUS.md
    experiments/measurement_confirmation/STUDY_SUMMARY.md
    experiments/measurement_validity/README.md
    experiments/measurement_validity/RESULTS.md
    experiments/measurement_validity/STATUS.md
    experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md
    experiments/representation_groups/README.md
    experiments/representation_groups/RESULTS.md
    experiments/representation_groups/STATUS.md
    experiments/representation_groups_ocr/README.md
    experiments/representation_groups_ocr/RESULTS.md
    experiments/representation_groups_ocr/STATUS.md
    experiments/semantic_groups/README.md
    experiments/semantic_groups/RESULTS.md
    experiments/semantic_groups/STATUS.md
    experiments/textvqa20/DATA_DOWNLOAD.md
    experiments/textvqa20/README.md
    experiments/textvqa20/RESULTS.md
    experiments/textvqa20/results/2026-11-13/README.md
    experiments/textvqa200/GPU_DIAGNOSIS.md
    experiments/textvqa200/HPC_SUPPORT.md
    experiments/textvqa200/README.md
    experiments/textvqa200/RESULTS.md
    experiments/textvqa200/STATUS.md
    experiments/textvqa200/results/2026-11-15/README.md
    experiments/textvqa400/README.md
    experiments/textvqa400/results/2026-11-18/README.md
    experiments/token_interactions/README.md
    experiments/token_interactions/RESULTS.md
    experiments/token_interactions/STATUS.md
    experiments/visual_access_confirmation/PROTOCOL.md
    experiments/visual_access_confirmation/results/RESULTS.md
    experiments/window_interactions/PROTOCOL.md
    experiments/window_interactions/RESULTS.md
    experiments/window_interactions/first_block/PROTOCOL.md
    experiments/window_interactions/first_block/results/RESULTS.md
    experiments/window_interactions/minimal_subsets/PROTOCOL.md
    experiments/window_interactions/minimal_subsets/results/RESULTS.md
    experiments/window_interactions/minimality_restoration/PROTOCOL.md
    experiments/window_interactions/minimality_restoration/results/RESULTS.md
    experiments/window_interactions/prompt_read/PROTOCOL.md
    experiments/window_interactions/prompt_read/results/RESULTS.md
    experiments/window_interactions/restoration_replica/PROTOCOL.md
    experiments/window_interactions/restoration_replica/results/RESULTS.md
    experiments/window_interactions/visual_access/PROTOCOL.md
    experiments/window_interactions/visual_access/results/RESULTS.md
    f13a8af
    M  EXPERIMENTS_SUMMARY.md
     M README.md
     M experiments/textvqa200/README.md
    M  experiments/visual_access_confirmation/analyze_replica.py
    M  experiments/visual_access_confirmation/results/RESULTS.md
    M  experiments/visual_access_confirmation/results/summary.json
    A  experiments/window_interactions/minimality_restoration/PROTOCOL.md
    A  experiments/window_interactions/minimality_restoration/analyze_restoration.py
    A  experiments/window_interactions/minimality_restoration/results/RESULTS.md
    A  experiments/window_interactions/minimality_restoration/results/conditions.csv
    A  experiments/window_interactions/minimality_restoration/results/contrasts.csv
    A  experiments/window_interactions/minimality_restoration/results/summary.json
    A  experiments/window_interactions/minimality_restoration/run.pbs
    A  experiments/window_interactions/minimality_restoration/run_study.py
    A  experiments/window_interactions/restoration_replica/PROTOCOL.md
    A  experiments/window_interactions/restoration_replica/aggregate.pbs
    A  experiments/window_interactions/restoration_replica/analyze_replica.py
    A  experiments/window_interactions/restoration_replica/cohort.json
    A  experiments/window_interactions/restoration_replica/design_replica.py
    A  experiments/window_interactions/restoration_replica/results/RESULTS.md
    A  experiments/window_interactions/restoration_replica/results/contrasts.csv
    A  experiments/window_interactions/restoration_replica/results/images.csv
    A  experiments/window_interactions/restoration_replica/results/summary.json
    A  experiments/window_interactions/restoration_replica/run.pbs
    A  experiments/window_interactions/restoration_replica/run_replica.py
    A  experiments/window_interactions/restoration_replica/test_search.py
    ?? PROJECT_REVIEW_2026-11-16.json
    ?? PROJECT_REVIEW_2026-11-16.md
    ?? RESEARCH_PLAN.md
    ?? experiments/joint_coding/SHA256SUMS
    ?? experiments/joint_coding/case_followup/SHA256SUMS
    ?? experiments/joint_coding/case_followup/readiness.json
    ?? experiments/joint_coding/case_followup/submission.json
    ?? experiments/joint_coding/probe_results/
    ?? experiments/joint_coding/readiness.json
    ?? experiments/joint_coding/submission.json
    ?? experiments/measurement_confirmation/STATUS.md
    ?? experiments/measurement_confirmation/ablations_results/SHA256SUMS
    ?? experiments/measurement_confirmation/ablations_results/provenance.json
    ?? experiments/measurement_confirmation/ablations_results/selections.jsonl
    ?? experiments/measurement_confirmation/input500.json
    ?? experiments/measurement_confirmation/preflight.json
    ?? experiments/measurement_confirmation/probe_results/
    ?? experiments/measurement_confirmation/readiness200.json
    ?? experiments/measurement_confirmation/readiness500.json
    ?? experiments/measurement_confirmation/robustness_results/SHA256SUMS
    ?? experiments/measurement_confirmation/robustness_results/environment.txt
    ?? experiments/measurement_confirmation/robustness_results/fp16-eager-audit.json
    ?? experiments/measurement_confirmation/robustness_results/fp16-eager-complete.json
    ?? experiments/measurement_confirmation/robustness_results/fp16-eager-config.json
    ?? experiments/measurement_confirmation/robustness_results/fp16-eager-validations.json
    ?? experiments/measurement_confirmation/robustness_results/fp16-flash-audit.json
    ?? experiments/measurement_confirmation/robustness_results/fp16-flash-complete.json
    ?? experiments/measurement_confirmation/robustness_results/fp16-flash-config.json
    ?? experiments/measurement_confirmation/robustness_results/fp16-flash-validations.json
    ?? experiments/measurement_confirmation/robustness_results/fp32-eager-audit.json
    ?? experiments/measurement_confirmation/robustness_results/fp32-eager-complete.json
    ?? experiments/measurement_confirmation/robustness_results/fp32-eager-config.json
    ?? experiments/measurement_confirmation/robustness_results/fp32-eager-validations.json
    ?? experiments/measurement_confirmation/robustness_results/manifest.json
    ?? experiments/measurement_confirmation/robustness_results/selections.jsonl
    ?? experiments/measurement_confirmation/submission.json
    ?? experiments/measurement_validity/README.md
    ?? experiments/measurement_validity/STATUS.md
    ?? experiments/measurement_validity/analyze.py
    ?? experiments/measurement_validity/calibration.pbs
    ?? experiments/measurement_validity/calibration_results/SHA256SUMS
    ?? experiments/measurement_validity/calibration_results/analysis_environment.json
    ?? experiments/measurement_validity/calibration_results/audit.json
    ?? experiments/measurement_validity/calibration_results/complete.json
    ?? experiments/measurement_validity/calibration_results/depth_profiles.pdf
    ?? experiments/measurement_validity/calibration_results/depth_profiles.png
    ?? experiments/measurement_validity/calibration_results/depth_profiles.svg
    ?? experiments/measurement_validity/calibration_results/group_effects.jsonl
    ?? experiments/measurement_validity/calibration_results/scheduler.json
    ?? experiments/measurement_validity/calibration_results/selected_answers.jsonl
    ?? experiments/measurement_validity/calibration_results/validations.json
    ?? experiments/measurement_validity/check_probe.py
    ?? experiments/measurement_validity/compare_precision.py
    ?? experiments/measurement_validity/launch.sh
    ?? experiments/measurement_validity/prepare.py
    ?? experiments/measurement_validity/probe.pbs
    ?? experiments/measurement_validity/probe_results/
    ?? experiments/representation_groups/README.md
    ?? experiments/representation_groups/RESULTS.md
    ?? experiments/representation_groups/SHA256SUMS
    ?? experiments/representation_groups/STATUS.md
    ?? experiments/representation_groups/analysis.json
    ?? experiments/representation_groups/analyze.py
    ?? experiments/representation_groups/audit.json
    ?? experiments/representation_groups/build_manifest.py
    ?? experiments/representation_groups/explore.pbs
    ?? experiments/representation_groups/launch.sh
    ?? experiments/representation_groups/probe.pbs
    ?? experiments/representation_groups/run_config.json
    ?? experiments/representation_groups/selected_manifest.json
    ?? experiments/representation_groups/test_selection.py
    ?? experiments/representation_groups_ocr/
    ?? experiments/semantic_groups/README.md
    ?? experiments/semantic_groups/RESULTS.md
    ?? experiments/semantic_groups/SHA256SUMS
    ?? experiments/semantic_groups/STATUS.md
    ?? experiments/semantic_groups/analysis.json
    ?? experiments/semantic_groups/analyze.py
    ?? experiments/semantic_groups/audit.json
    ?? experiments/semantic_groups/audit_targets.py
    ?? experiments/semantic_groups/event_conditions.json
    ?? experiments/semantic_groups/explore.pbs
    ?? experiments/semantic_groups/input_manifest.json
    ?? experiments/semantic_groups/launch.sh
    ?? experiments/semantic_groups/prepare.py
    ?? experiments/semantic_groups/probe.pbs
    ?? experiments/semantic_groups/run_config.json
    ?? experiments/semantic_groups/selected_groups.json
    ?? experiments/semantic_groups/selection-audit.json
    ?? experiments/semantic_groups/test_policies.py
    ?? experiments/semantic_groups/tokenization_audit.json
    ?? experiments/semantic_groups/verify_selection.py
    ?? experiments/textvqa200/GPU_DIAGNOSIS.md
    ?? experiments/textvqa200/HPC_SUPPORT.md
    ?? experiments/textvqa200/STATUS.md
    ?? experiments/textvqa200/gpu_diagnose.pbs
    ?? experiments/textvqa200/gpu_probe.pbs
    ?? experiments/textvqa200/gpu_probe.py
    ?? experiments/token_interactions/README.md
    ?? experiments/token_interactions/STATUS.md
    ?? experiments/token_interactions/explore.pbs
    ?? experiments/token_interactions/prepare.py
    ?? experiments/token_interactions/probe.pbs
    ?? experiments/token_interactions/protocol.py
    ?? experiments/token_interactions/run.py
    ?? experiments/token_interactions/summarize.py
    ?? experiments/token_interactions/test_protocol.py
    ?? experiments/token_interactions/verify.py
    artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/size_analysis/size_depth.pdf
    artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/size_analysis/distribution_sensitivity.pdf
    artifacts/measurement-confirmation-probe-538444.hpc3-head1.unitn.it/source/measurement_validity/calibration_results/depth_profiles.pdf
    artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it/source/measurement_validity/calibration_results/depth_profiles.pdf
    artifacts/window-study/analysis/size_depth.pdf
    artifacts/window-study/analysis/primary_horizon.pdf
    ✓ • 44.80s

## Activity

    $ rg '\.(py|csv|pdf|pbs)$' /tmp/pruk-files-review | sort; cat experiments/measurement_confirmation/RESULTS.md; cat experiments/semantic_groups/RESULTS.md | head -90; rg -n 'seed|Seed|seme|pilot|probe' experiments/{window_interactions/prepare.py,measurement_confirmation/prepare.py,token_interactions/prepare.py,group_interactions/prepare.py,representation_groups/prepare.py,semantic_groups/prepare.py,contextual_removal/PROTOCOL.md}; ls artifacts/window-study; rg 'AGENTS.md' /tmp/pruk-files-review
    experiments/contextual_removal/analyze.py
    experiments/contextual_removal/budget.py
    experiments/contextual_removal/design.py
    experiments/contextual_removal/run.pbs
    experiments/contextual_removal/select_contexts.py
    experiments/group_interactions/analysis/distribution_sensitivity.pdf
    experiments/group_interactions/analysis/size_depth.pdf
    experiments/group_interactions/analysis/size_metrics.csv
    experiments/group_interactions/analyze_sizes.py
    experiments/group_interactions/explore.pbs
    experiments/group_interactions/prepare.py
    experiments/group_interactions/probe.pbs
    experiments/group_interactions/protocol.py
    experiments/group_interactions/run.py
    experiments/group_interactions/summarize.py
    experiments/group_interactions/test_protocol.py
    experiments/group_interactions/test_sizes.py
    experiments/group_interactions/verify.py
    experiments/joint_coding/after_probe.pbs
    experiments/joint_coding/analyze.py
    experiments/joint_coding/case_followup/analysis.py
    experiments/joint_coding/case_followup/check.py
    experiments/joint_coding/case_followup/prepare.py
    experiments/joint_coding/case_followup/run.pbs
    experiments/joint_coding/case_followup/test_analysis.py
    experiments/joint_coding/check_probe.py
    experiments/joint_coding/compare_numerics.py
    experiments/joint_coding/effects.py
    experiments/joint_coding/main.pbs
    experiments/joint_coding/prepare.py
    experiments/joint_coding/probe.pbs
    experiments/joint_coding/submit_after_probe.py
    experiments/joint_coding/test_effects.py
    experiments/measurement_confirmation/ablations.py
    experiments/measurement_confirmation/analyze.py
    experiments/measurement_confirmation/check_probe.py
    experiments/measurement_confirmation/export_results.py
    experiments/measurement_confirmation/main200.pbs
    experiments/measurement_confirmation/main500.pbs
    experiments/measurement_confirmation/preflight.py
    experiments/measurement_confirmation/prepare.py
    experiments/measurement_confirmation/prepare_robustness.py
    experiments/measurement_confirmation/probe.pbs
    experiments/measurement_confirmation/results200/oracle_comparison.pdf
    experiments/measurement_confirmation/robustness.pbs
    experiments/measurement_confirmation/robustness_analysis.py
    experiments/measurement_confirmation/test_variants.py
    experiments/measurement_confirmation/variants.py
    experiments/measurement_validity/analyze.py
    experiments/measurement_validity/calibration.pbs
    experiments/measurement_validity/calibration_results/depth_profiles.pdf
    experiments/measurement_validity/check_probe.py
    experiments/measurement_validity/compare_precision.py
    experiments/measurement_validity/engine.py
    experiments/measurement_validity/prepare.py
    experiments/measurement_validity/probe.pbs
    experiments/measurement_validity/protocol.py
    experiments/measurement_validity/run.py
    experiments/measurement_validity/test_protocol.py
    experiments/measurement_validity/verify.py
    experiments/representation_groups/analyze.py
    experiments/representation_groups/build_manifest.py
    experiments/representation_groups/explore.pbs
    experiments/representation_groups/probe.pbs
    experiments/representation_groups/selection.py
    experiments/representation_groups/test_selection.py
    experiments/representation_groups_ocr/compare.py
    experiments/representation_groups_ocr/explore.pbs
    experiments/representation_groups_ocr/prepare.py
    experiments/representation_groups_ocr/probe.pbs
    experiments/representation_groups_ocr/test_prepare.py
    experiments/semantic_groups/analyze.py
    experiments/semantic_groups/audit_targets.py
    experiments/semantic_groups/build_manifest.py
    experiments/semantic_groups/explore.pbs
    experiments/semantic_groups/policies.py
    experiments/semantic_groups/prepare.py
    experiments/semantic_groups/probe.pbs
    experiments/semantic_groups/test_policies.py
    experiments/semantic_groups/verify_selection.py
    experiments/textvqa20/baseline.pbs
    experiments/textvqa20/download_models.py
    experiments/textvqa20/prepare.py
    experiments/textvqa20/probe.pbs
    experiments/textvqa20/results/2026-11-13/run.py
    experiments/textvqa20/run.py
    experiments/textvqa20/summarize.py
    experiments/textvqa200/baseline.pbs
    experiments/textvqa200/gpu_diagnose.pbs
    experiments/textvqa200/gpu_guard.py
    experiments/textvqa200/gpu_probe.pbs
    experiments/textvqa200/gpu_probe.py
    experiments/textvqa200/prepare.py
    experiments/textvqa200/run.py
    experiments/textvqa200/summarize.py
    experiments/textvqa200/test_gpu_guard.py
    experiments/textvqa400/baseline.pbs
    experiments/textvqa400/prepare.py
    experiments/textvqa400/results/2026-11-18/gpu-candidates.csv
    experiments/textvqa400/run.py
    experiments/textvqa400/select_examples.py
    experiments/token_interactions/explore.pbs
    experiments/token_interactions/prepare.py
    experiments/token_interactions/probe.pbs
    experiments/token_interactions/protocol.py
    experiments/token_interactions/run.py
    experiments/token_interactions/summarize.py
    experiments/token_interactions/test_protocol.py
    experiments/token_interactions/verify.py
    experiments/visual_access_confirmation/analyze_replica.py
    experiments/visual_access_confirmation/design_replica.py
    experiments/visual_access_confirmation/results/cases.csv
    experiments/visual_access_confirmation/run.pbs
    experiments/window_interactions/analyze.py
    experiments/window_interactions/design.py
    experiments/window_interactions/first_block/aggregate.pbs
    experiments/window_interactions/first_block/analyze.py
    experiments/window_interactions/first_block/design_cases.py
    experiments/window_interactions/first_block/results/contrasts.csv
    experiments/window_interactions/first_block/run.pbs
    experiments/window_interactions/minimal_subsets/aggregate.pbs
    experiments/window_interactions/minimal_subsets/analyze_cases.py
    experiments/window_interactions/minimal_subsets/prepare_cases.py
    experiments/window_interactions/minimal_subsets/results/cases.csv
    experiments/window_interactions/minimal_subsets/run.pbs
    experiments/window_interactions/minimality_restoration/analyze_restoration.py
    experiments/window_interactions/minimality_restoration/results/conditions.csv
    experiments/window_interactions/minimality_restoration/results/contrasts.csv
    experiments/window_interactions/minimality_restoration/run.pbs
    experiments/window_interactions/minimality_restoration/run_study.py
    experiments/window_interactions/pilot.py
    experiments/window_interactions/prepare.py
    experiments/window_interactions/prompt_read/aggregate.pbs
    experiments/window_interactions/prompt_read/analyze_read.py
    experiments/window_interactions/prompt_read/design_mask.py
    experiments/window_interactions/prompt_read/experiment.py
    experiments/window_interactions/prompt_read/masking.py
    experiments/window_interactions/prompt_read/results/arms.csv
    experiments/window_interactions/prompt_read/run.pbs
    experiments/window_interactions/restoration_replica/aggregate.pbs
    experiments/window_interactions/restoration_replica/analyze_replica.py
    experiments/window_interactions/restoration_replica/design_replica.py
    experiments/window_interactions/restoration_replica/results/contrasts.csv
    experiments/window_interactions/restoration_replica/results/images.csv
    experiments/window_interactions/restoration_replica/run.pbs
    experiments/window_interactions/restoration_replica/run_replica.py
    experiments/window_interactions/restoration_replica/test_search.py
    experiments/window_interactions/results/curves.csv
    experiments/window_interactions/results/paired_controls.csv
    experiments/window_interactions/results/primary_horizon.pdf
    experiments/window_interactions/results/simultaneous_band.csv
    experiments/window_interactions/results/size_depth.pdf
    experiments/window_interactions/run.pbs
    experiments/window_interactions/test_windows.py
    experiments/window_interactions/upstream_check.py
    experiments/window_interactions/visual_access/analyze_access.py
    experiments/window_interactions/visual_access/measure.py
    experiments/window_interactions/visual_access/results/cases.csv
    experiments/window_interactions/visual_access/routes.py
    experiments/window_interactions/visual_access/run.pbs
    # Fresh-image confirmation — 17 November 2026
    
    The frozen primary contrast favors **finite-set, TextVQA-weighted answer likelihood**
    over first canonical-token probability when choosing among six visual quartets:
    **+5.85 percentage points in generated TextVQA score**, paired image bootstrap
    95% interval **[+2.85, +9.30] pp**. Of 200 new images, 13 improve, 187 have the
    same score, and none deteriorate. This is the prespecified comparison at boundary
    0, with 10,000 bootstrap draws and seed 2026111703; other contrasts are exploratory.
    
    ## Execution and integrity
    
    Job **538449.hpc3-head1.unitn.it**, shortGPUQ, exited successfully at
    **03:37:14 CET on 17 November**, after starting at 23:43:52 on 16 November.
    PBS reports **3h53m20s** elapsed, using one H100 NVL on `hpc3-g05-n01` with
    exclusive placement. All **88,230 unique conditions**, 1,000 image/depth units
    and **46,760 variant passes** completed. No generation hit the 128-token limit;
    the longest observed output has 41 tokens including EOS.
    
    The cohort contains 200 unique images disjoint from all prior baseline/exploratory
    images. The fixed 500-image request remained queued and was cancelled before
    execution; the nested 200-image fallback was chosen by scheduling, before its
    outcomes were examined. There are 39 initial-boundary references and 161 other
    references. Variants average 5.845 per image (maximum 27).
    
    Configuration: LLaVA-1.5-7B revision `4481d270cc22fd5c4d1bb5df129622006ccd9234`,
    CLIP revision `ce19dc912ca5cd21c8a653c79e251e808ccabcd1`, FP16 without
    quantization, PyTorch 2.1.2/CUDA 12.1, Transformers 4.37.2,
    FlashAttention 2.5.9.post1. Official OCR prompts, visual offset 35 and original
    RoPE positions are preserved. Candidate IDs are fixed across depth.
    
    The job's CPU audit passed frozen-target/prompt, completeness, arithmetic,
    variant-weight and official per-condition scoring checks. Full-retention metrics,
    variant likelihoods and generated token sequences are identical across all five
    boundaries for every image. A post-run re-execution of the audit and frozen
    analysis accompanies these exports; raw data and source hashes remain available.
    
    ## Primary comparison
    
    For each image, each measurement chooses one of the same six retained quartets
    (two uniform, two representation-diverse, two question-top), with the fixed tie
    rule in [PROTOCOL.md](PROTOCOL.md). The selected group's generated answer is
    then scored against all ten annotations using the official evaluator.
    
    | Boundary-0 condition/selector | Mean TextVQA score |
    |---|---:|
    | Empty visual set | 31.45% |
    | Quartet chosen by first canonical-token probability | 41.10% |
    | Quartet chosen by canonical mean log likelihood | 43.95% |
    | Quartet chosen by unweighted variant likelihood | 45.90% |
    | Quartet chosen by score-weighted variant likelihood (primary) | **46.95%** |
    | Best available quartet according to actual generated score | 47.60% |
    | Full 576 visual tokens | 64.05% |
    
    The last-but-one row is an additional descriptive upper bound within the six
    candidates. The weighted measure comes within 0.65 pp of it on this cohort;
    this does not establish that it is optimal on other candidates or data.
    The full-model score concerns a different retention budget and remains much higher.
    
    Weighted-variant selection chooses a different quartet from first-token selection
    on 132/200 images. All six candidates have identical generated scores on 153/200
    images, leaving limited opportunity to improve the practical endpoint. Equal score
    does not imply equal generated text, equal likelihood, or equivalent information.
    
    The improvements are not confined to boundary-piece targets:
    
    | Reference stratum | Images | Improved / unchanged / worse | Mean difference |
    |---|---:|---:|---:|
    | Starts with standalone piece 29871 | 39 | 3 / 36 / 0 | +7.69 pp |
    | Other initial token | 161 | 10 / 151 / 0 | +5.40 pp |
    
    These stratum estimates are descriptive secondary analyses, with different
    content and answer-length distributions; they do not isolate tokenizer causality.
    
    Examples from the complete list of 13 score-changing cases:
    
    | Question ID | First-token selector's answer | Weighted-variant selector's answer | Score change |
    |---|---|---|---:|
    | 37951 | Glass | Borosilicate | 0 → 1 |
    | 38367 | White | Black | 0 → 1 |
    | 38506 | 1990 | 2005 | 0 → 1 |
    | 37009 | 16 | 1 | 0 → 1 |
    | 35081 | Toilet | Toto | 0 → 1 |
    | 35809 | 1989 | 1895 | 0 → 1 |
    
    The selected groups produce these already recorded answers; the metric does not
    edit their text. All 13 cases, including the two partial-credit improvements,
    are in `results200/diagnostics.json`, with prompts, annotations, group IDs and margins.
    
    ## Depth and secondary measurements
    
    | Intervention boundary | First-token selector | Weighted-variant selector | Difference, 95% pointwise interval (pp) |
    |---|---:|---:|---:|
    | **0 — primary** | 41.10% | 46.95% | **+5.85 [2.85, 9.30]** |
    | 8 | 53.40% | 55.50% | +2.10 [0.50, 4.10] |
    | 16 | 56.90% | 58.75% | +1.85 [0.40, 3.70] |
    | 24 | 63.35% | 63.35% | 0.00 [0.00, 0.00] |
    | 28 | 62.55% | 62.90% | +0.35 [0.00, 1.05] |
    
    Depths beyond 0 are exploratory, without multiple-comparison correction. At 24,
    198/200 images give the same score across all six groups; at 28, 199/200 do.
    A zero empirical bootstrap interval can reflect score ties in a finite sample;
    it is not proof of population equivalence or literal absence of information.
    Deep empty conditions preserve image-conditioned text and earlier-layer caches.
    
    At boundary 0, the secondary unweighted-variant contrast is +4.80 pp
    ([+1.55, +8.45]), while canonical mean log likelihood gives +2.85 pp
    ([+0.70, +5.50]). The weighted measure's primary gain cannot be attributed solely
    to score weights: there is also a favorable secondary signal without weights.
    These comparisons do not separately identify effects of EOS, capitalization,
    answer aliases, sequence length, log aggregation or score weighting.
    
    For context, averaging both quartets per policy gives boundary-0 scores of
    32.20% (uniform), 39.30% (diverse), and 41.45% (question-top). These descriptive
    policy means do not replace the frozen, paired measurement-ranking contrast.
    
    ## Numerical and statistical limits
    
    The primary comparison was fixed before new-image inference and uses image-level
    pairing. It gives evidence for better answer-utility ranking **within this specific
    candidate/intervention protocol**. It does not prove the first-token measure has
    no useful signal: its selected score exceeds the empty condition, and its behavior
    can correlate with other measures. It does not by itself demonstrate joint coding.
    
    Both selectors use ground-truth references. The weighted measure also uses the
    same scoring rule as the endpoint, intentionally aligning it with the task.
    This is an informative diagnostic oracle comparison, not a deployable pruning
    method or a causal isolation of why the original measurement underperforms.
    Retaining four of 576 tokens at boundary 0 is a severe intervention, and one
    model/dataset/prompt/candidate regime limits generalization. The paper's own
    sequence diagnostic has different implementation details; this is not its exact
    replication or a refutation of the information horizon.
    
    Finite-set likelihood includes EOS-terminated, deduplicated annotation-derived
    spellings. It omits other valid strings/token paths and includes no model-output-
    derived variants. Because whole sequence probabilities are accumulated in log
    space, tiny values remain comparable; this does not remove all formatting bias.
    
    Main-run full-retention structural checks have no probability warnings. Prefill
    versus parallel teacher first-probability differences nevertheless reach
    **0.47324 pp** across pruned conditions. The old-image numerical probe observed
    FP32-eager versus FP16-eager finite-set log-mass differences up to **0.03286 nats**
    on only 12 matched finite-set conditions. This is not an error bound. Three of
    the 13 improved cases have winner-versus-runner-up weighted-metric margins below
    that observed difference (37939, 38506, 39400). Margins alone do not establish
    instability or stability: **FP32 rank and generation robustness on the fresh
    cohort has not been measured**. A suitable follow-up must report both selectors,
    not selectively validate only the winning metric.
    
    Generated-prefix coverage is incomplete in 11,649/88,230 conditions. The primary
    comparison uses full teacher-forced EOS-terminated variants and actual generation,
    so it does not depend on that partially covered secondary prefix metric.
    
    ## Assessment and next steps
    
    This is the strongest result obtained so far for the measurement-validity direction:
    a prespecified task-utility contrast on new images favors accounting for accepted
    answer variants over a single reference token. The most defensible project claim
    is conditional and concrete: **visual-token utility rankings depend on how answer
    probability is defined, and task-aligned reference sets can improve those rankings**.
    It is premature to claim that the paper's central horizon result is wrong or that
    shared visual coding has been established.
    
    Next, freeze a numerical robustness check on an outcome-blind subset of this
    cohort, with all score-changing cases as a separately labelled diagnostic, and
    compare both selectors under FP16/FP32. Add controlled ablations that isolate
    canonical EOS likelihood, case variants, annotation aliases and score weights.
    These can use the existing recorded variant token probabilities where available,
    but must be labelled post-run exploratory. Further inference or expansion to the
    remaining 300 images needs a new fixed purpose; do not pool adaptive extension
    with the original confirmatory estimate as though sample size were fixed at 500.
    No additional job was submitted during this analysis.
    
    ## Cost and reproduction
    
    | Component | Measured time |
    |---|---:|
    | Model loading | 3.489s |
    | Canonical teacher-forcing passes | 2,663.407s (44m23s) |
    | Greedy generation, decoding and official scoring | 9,542.463s (2h39m02s) |
    | Answer-variant likelihood passes | 1,479.345s (24m39s) |
    | Total measured condition work | 13,685.214s (3h48m05s) |
    | PBS job elapsed | 3h53m20s |
    
    Warm-up and structural validation are excluded from condition times. Peak GPU
    allocated memory including weights is **13.887 GiB**. Observed work averages
    **68.426s/image**; extrapolating the same protocol to 500 images gives **9.50h**
    plus setup/validation/queue time. The earlier conservative 12.12h forecast included
    probe validation overhead in each variant-pass cost. These are elapsed execution
    estimates; exclusive placement can reserve a whole node.
    
    The frozen primary script is `analyze.py`. `export_results.py` adds clearly labelled
    descriptive diagnostics and plots. The raw run remains under ignored
    `artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it/`; compact
    evidence and hashes are in [results200/](results200/).
    
    ```bash
    module load Python/3.11.3-GCCcore-12.3.0 CUDA/12.1.1
    .venv/bin/python experiments/measurement_validity/verify.py \
      --manifest artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it/manifest.json \
      artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it/results
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python \
      experiments/measurement_confirmation/analyze.py \
      artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 artifacts/analysis-env/bin/python \
      experiments/measurement_confirmation/export_results.py \
      artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it \
      --output experiments/measurement_confirmation/results200
    ```
    
    No commit or push; pre-existing changes preserved.
    # Semantic candidate results — verified 2026-11-16
    
    **Completed successfully.** Job `533941.hpc3-head1.unitn.it`, PBS exit 0,
    44m14s on one H100 NVL under exclusive node placement, `hpc3-g05-n01`.
    Start 12:15:50 CET, completion registered 13:00:05 on November 16.
    No further GPU job, commit or push was performed.
    
    ## Verification
    
    All **181,200 unique conditions**, **12,890 quartet/depth observations** and
    1,000 full-retention checks are present. Observed full-retention logit/probability
    discrepancy is exactly zero. Candidate audit passed for all 200 questions;
    the independent output audit was repeated and passed. Probe `533584` also passed
    (1m16s, 1,008 conditions, 70 group/depth records, uncached/cached checks).
    Environment/model revisions and official OCR prompts match the preceding run.
    
    The original first-target-token probability measurement and thresholds are kept.
    Candidates are selected before interventions, without target answers or utility
    scores. The result below must be interpreted with the tokenization caveat.
    
    ## Early utility: full 200-question comparison
    
    Equal-image weighting over 199 images; average repeats/questions within image.
    All values below are **probability points**, not generated-answer accuracy.
    
    | Criterion, boundary 0 | Joint gain over empty visual set | Additive excess |
    |---|---:|---:|
    | Uniform | +1.375 | +0.037 |
    | Local | +1.290 | -1.355 |
    | Similar | +1.563 | -0.589 |
    | Diverse | +4.294 | -1.378 |
    | Question top | **+5.785** | **-4.711** |
    | Question diverse | **+5.054** | **-2.042** |
    
    Question-top minus uniform gain is +4.410 pp, paired exploratory 95% interval
    [+2.531, +6.596] pp; question-diverse minus uniform is +3.679 pp,
    [+2.040, +5.644] pp. This shows a utility advantage under the measured response,
    not average superadditivity. Question-top excess is -4.711 pp,
    [-7.467, -2.310] pp; question-diverse excess -2.042 pp, [-3.397, -0.897] pp.
    
    ## Same-word comparison on the identical eligible subset
    
    Only 89 questions (89 images) admit two distinct same-word quartets according
    to the predefined geometry rule. Restrict every criterion to these images.
    
    | Criterion, boundary 0 | Joint gain | Additive excess |
    |---|---:|---:|
    | Uniform | +1.535 | -0.026 |
    | Local | +1.436 | -1.369 |
    | Similar | +1.436 | -0.505 |
    | Diverse | +4.993 | -0.933 |
    | Question top | +6.269 | -4.546 |
    | Question diverse | +5.045 | -1.890 |
    | Same word | **+1.642** | **-0.054** |
    
    Same-word minus uniform joint gain is +0.107 pp, interval [-1.096, +1.436] pp.
    No clear average advantage is established; this does not establish equivalence
    or absence of word-level joint coding. Coverage, detector boxes and selecting
    only four patches constrain this test.
    
    ## Depth profiles for the new criteria
    
    | Boundary | Question top (200 questions) | Question diverse (200) | Same word (89) |
    |---|---:|---:|---:|
    | 0 | +5.7852 | +5.0537 | +1.6418 |
    | 8 | -0.0389 | -0.0022 | -0.0585 |
    | 16 | -0.0040 | +0.0124 | +0.0076 |
    | 24 | -0.0045 | -0.0073 | -0.0054 |
    | 28 | +0.0000 | -0.0038 | -0.0011 |
    
    No large late-layer mean benefit emerges under these policies. Small signed
    effects require caution about FP16, response scale and preserved text states.
    The same-word column has a different image population; use the matched numeric
    export for cross-criterion comparisons at each depth.
    
    ## Two flagged quartets, one image
    
    The unchanged low-singleton/high-joint event occurs **2/400 times for question_top
    at boundary 0, both on question 38048 / image 803e0332090b144f**. This is **one
    image out of 199**, not two independent confirmations. One is ranks 1–4; the
    other ranks 5–8. No such event occurs for any other policy or boundary.
    The stricter event requiring negligible effects for every proper subset occurs
    zero times throughout the experiment.
    
    Question: “What pages are they reading?” Reference: `88 89`.
    
    | Rank band | Maximum absolute singleton gain | Joint gain | Excess | H4 | Maximum proper-subset gain magnitude |
    |---|---:|---:|---:|---:|---:|
    | 1–4 | 0.051 pp | +5.169 pp | +5.337 pp | +1.472 pp | 2.429 pp |
    | 5–8 | 0.122 pp | +9.932 pp | +9.846 pp | +3.029 pp | 3.451 pp |
    rg: experiments/representation_groups/prepare.py: IO error for operation on experiments/representation_groups/prepare.py: No such file or directory (os error 2)
    experiments/window_interactions/prepare.py:1:"""Materialize outcome-blind manifests for the pilot and twenty main shards."""
    experiments/window_interactions/prepare.py:43:    return dict(examples=rows, diagnostic_examples=[], seed=SEED, layers=layers,
    experiments/window_interactions/prepare.py:46:                window_probe=profile=='pilot', validate_variant_subsets=precision,
    experiments/window_interactions/prepare.py:56:    pilot_rows = random.Random(SEED).sample(old, 10)
    experiments/window_interactions/prepare.py:63:    for name, rows, profile in [('pilot',pilot_rows,'pilot'),('precision',pilot_rows[:2],'precision')]:
    experiments/window_interactions/prepare.py:70:        pilot_image_ids=[e['image_id'] for e in pilot_rows],
    experiments/window_interactions/prepare.py:73:    print(f'Frozen 10 pilot and 200 fresh images in {DESIGN}')
    experiments/measurement_confirmation/prepare.py:81:    metadata=dict(seed=SEED,layers=[0,8,16,24,28],ocr=True,kinds=['uniform','diverse','question_top'],
    experiments/measurement_confirmation/prepare.py:89:    oldprobe=json.loads((ROOT/'experiments/measurement_validity/manifest.json').read_text())['examples'][:5]
    experiments/measurement_confirmation/prepare.py:90:    probe=[]
    experiments/measurement_confirmation/prepare.py:91:    for original in oldprobe:
    experiments/measurement_confirmation/prepare.py:93:        probe.append(targets(e,annid[e['question_id']]))
    experiments/measurement_confirmation/prepare.py:94:    save(HERE/'probe_manifest.json',dict(metadata,examples=probe,sampling='Five previously explored calibration images, excluded from new confirmation'))
    experiments/measurement_confirmation/prepare.py:95:    summary=dict(seed=SEED,eligible_images=len(byimage),excluded_images=len(excluded),empty_reference_exclusions=len(empty_targets),
    experiments/measurement_confirmation/prepare.py:100:        variants_probe=[len(e['answer_variants']) for e in probe])
    experiments/token_interactions/prepare.py:24:protocol=dict(seed=SEED,layers=LAYERS,population=200,examples=examples,
    experiments/token_interactions/prepare.py:30:    probe=dict(indices=list(range(5)),layers=[0,24],pairs_per_kind=2),
    experiments/group_interactions/prepare.py:14:manifest=dict(seed=SEED,layers=LAYERS,population=200,examples=examples,ocr=False,group_size=4,
    experiments/group_interactions/prepare.py:18:    probe=dict(indices=list(range(5)),layers=[0,24],groups_per_kind=1),
    experiments/semantic_groups/prepare.py:28:    m['probe_kinds']=['uniform','local_2x2','similar','diverse','question_top','question_diverse','same_word']
    experiments/semantic_groups/prepare.py:29:    m['seed']=SEED
    experiments/semantic_groups/prepare.py:31:    m['semantic_selection']=dict(seed=SEED,word_eligible_questions=len(eligible),
    experiments/contextual_removal/PROTOCOL.md:1:# Contextual removal pilot
    experiments/contextual_removal/PROTOCOL.md:3:This pilot tests whether low individual contribution can coexist with a harmful
    experiments/contextual_removal/PROTOCOL.md:5:from joint pilot 541535 in the same order, including all of its positive and zero
    experiments/contextual_removal/PROTOCOL.md:7:image-disjoint study. See the joint pilot and case follow-up for previous evidence.
    experiments/contextual_removal/PROTOCOL.md:13:Draw 24 of those 72 patches without replacement using Python Random and seed
    experiments/contextual_removal/PROTOCOL.md:60:weights and 5,000 pointwise paired bootstrap draws, seed 2026111802. Twenty
    experiments/contextual_removal/PROTOCOL.md:69:For this FP16 probe, record target probability discrepancies above 0.002 in
    experiments/contextual_removal/PROTOCOL.md:71:and the token, layer and scoring checks remain required. The V100/eager probe
    experiments/contextual_removal/PROTOCOL.md:73:of 0.015625. This probe policy preserves the discrepancy for review.
    analysis
    analysis-554751.hpc3-head1.unitn.it.log
    analysis-job-id.txt
    design
    main-00-554731.hpc3-head1.unitn.it
    main-01-554732.hpc3-head1.unitn.it
    main-02-554733.hpc3-head1.unitn.it
    main-03-554734.hpc3-head1.unitn.it
    main-04-554735.hpc3-head1.unitn.it
    main-05-554736.hpc3-head1.unitn.it
    main-06-554737.hpc3-head1.unitn.it
    main-07-554738.hpc3-head1.unitn.it
    main-08-554739.hpc3-head1.unitn.it
    main-09-554740.hpc3-head1.unitn.it
    main-10-554741.hpc3-head1.unitn.it
    main-11-554742.hpc3-head1.unitn.it
    main-12-554743.hpc3-head1.unitn.it
    main-13-554744.hpc3-head1.unitn.it
    main-14-554745.hpc3-head1.unitn.it
    main-15-554746.hpc3-head1.unitn.it
    main-16-554747.hpc3-head1.unitn.it
    main-17-554748.hpc3-head1.unitn.it
    main-18-554749.hpc3-head1.unitn.it
    main-19-554750.hpc3-head1.unitn.it
    main-analysis.pbs
    main-submissions.tsv
    main-submissions.tsv.lock
    pilot-554555.hpc3-head1.unitn.it
    ✗ (1) • 882ms

## Assistant

Ho trovato una baseline su 400 domande che manca dal riepilogo principale. È importante anche per verificare quali immagini fossero davvero nuove. Sto controllando le sovrapposizioni e il confronto con la Tabella 2 del paper, dove il budget è espresso come media dei token conservati per layer.

## Activity

    $ ls experiments/{measurement_confirmation/results200,window_interactions,visual_access_confirmation,window_interactions/restoration_replica}; ls artifacts/window-study/{design,pilot-*}; ls experiments/semantic_groups; cat experiments/window_interactions/results/simultaneous_band.csv; head -c 480 experiments/textvqa400/subset.json; head -c 300 experiments/window_interactions/restoration_replica/cohort.json; rg 'overlap|sovrapp|400' experiments/window_interactions/{first_block,restoration_replica,minimality_restoration}/results/summary.json | cut -c1-330; cat experiments/group_interactions/analysis/README.md | head -60; cat experiments/measurement_confirmation/prepare.py | head -110; cat experiments/window_interactions/design.py | head -40; head -60 experiments/window_interactions/visual_access/PROTOCOL.md
    experiments/measurement_confirmation/results200:
    SHA256SUMS
    analysis.json
    audit.json
    complete.json
    config.json
    diagnostics.json
    environment.txt
    oracle_comparison.pdf
    oracle_comparison.png
    oracle_comparison.svg
    oracle_selections.jsonl
    provenance.json
    scheduler.json
    selected_answers.jsonl
    selection_margins.json
    source-hashes.json
    validations.json
    
    experiments/visual_access_confirmation:
    PROTOCOL.md
    __pycache__
    analyze_replica.py
    cohort.json
    design_replica.py
    results
    run.pbs
    
    experiments/window_interactions:
    PROTOCOL.md
    RESULTS.md
    __pycache__
    analyze.py
    cohorts.json
    design.py
    first_block
    minimal_subsets
    minimality_restoration
    pilot.py
    prepare.py
    prompt_read
    restoration_replica
    results
    run.pbs
    test_windows.py
    upstream_check.py
    visual_access
    
    experiments/window_interactions/restoration_replica:
    PROTOCOL.md
    __pycache__
    aggregate.pbs
    analyze_replica.py
    cohort.json
    design_replica.py
    results
    run.pbs
    run_replica.py
    test_search.py
    artifacts/window-study/design:
    main-00.json
    main-01.json
    main-02.json
    main-03.json
    main-04.json
    main-05.json
    main-06.json
    main-07.json
    main-08.json
    main-09.json
    main-10.json
    main-11.json
    main-12.json
    main-13.json
    main-14.json
    main-15.json
    main-16.json
    main-17.json
    main-18.json
    main-19.json
    pilot.json
    precision.json
    
    artifacts/window-study/pilot-554555.hpc3-head1.unitn.it:
    eager16
    eager32
    git-head.txt
    gpu.env
    gpu.json
    job.log
    pilot-report.json
    results
    source-hashes.json
    stage
    README.md
    RESULTS.md
    SHA256SUMS
    STATUS.md
    __pycache__
    analysis.json
    analyze.py
    audit.json
    audit_targets.py
    build_manifest.py
    event_conditions.json
    explore.pbs
    input_manifest.json
    launch.sh
    policies.py
    prepare.py
    probe.pbs
    run_config.json
    selected_groups.json
    selection-audit.json
    test_policies.py
    tokenization_audit.json
    verify_selection.py
    layer,positive_excess,excess_lo,excess_hi,positive_single,single_lo,single_hi
    0,0.005398151035257399,-0.0002404916784634857,0.011036793748978284,0.021371702374881917,0.015733059661161033,0.0270103450886028
    1,0.001070429586157459,-0.004568213127563426,0.0067090722998783435,0.007646851678310601,0.0020082089645897163,0.013285494392031486
    2,0.001585636927335899,-0.004053005786384986,0.007224279641056783,0.007946606895210047,0.0023079641814891623,0.01358524960893093
    4,0.001774651643821845,-0.0038639910698990395,0.00741329435754273,0.008538942138300708,0.002900299424579824,0.014177584852021592
    8,0.0015442341447391124,-0.004094408568981772,0.007182876858459997,0.007732093290787108,0.002093450577066223,0.013370736004507992
    16,0.0003709882677222645,-0.00526765444599862,0.006009630981443149,0.0013777544392117838,-0.0042608882745091,0.007016397152932669
    20,0.0003867728228569217,-0.005251869890863963,0.006025415536577807,0.0005980647731536483,-0.005040577940567236,0.006236707486874533
    {
      "count": 400,
      "seed": 20261114,
      "population": 5000,
      "criterion": "random.Random(seed).sample(range(population), count), sorted source indices; no filtering by outcomes; first 200 draws equal the textvqa200 sample",
      "source_sha256": "9f60db6fb89e369263ed676dc26b48d00d4a462e73f0930c09d23394e9dcf3a3",
      "annotation_sha256": "4ceb5aadc1a41719d0a3e4dfdf06838bcfee1db569a9a65ee67d31c99893081d",
      "subset_sha256": "a54db2f2905981508209d74f99a6ff4fd84ba635a2d219e2fae90bf2e{"seed":2026112103,"available":2286,"excluded":880,"source_sha256":"9f60db6fb89e369263ed676dc26b48d00d4a462e73f0930c09d23394e9dcf3a3","annotation_sha256":"4ceb5aadc1a41719d0a3e4dfdf06838bcfee1db569a9a65ee67d31c99893081d","prior_sha256":{"textvqa20/subset.json":"18a77eba9549b820c81ec8d98a42bd9745da41experiments/window_interactions/first_block/results/summary.json:  "overlap": {
    experiments/window_interactions/first_block/results/summary.json:        0.09400643133852812
    # Matched comparison of subset sizes 1–4
    
    Post-hoc CPU analysis of the completed no-OCR run `530826`; no new model inference.
    The same quartet members, target, image, prompt and original positions are used
    for all sizes. Every subset is included: 4 singletons, 6 pairs, 4 triples and
    1 quartet per parent group. No best-subset selection is performed.
    
    ## Main conclusion
    
    **Increasing group size does not reveal an average superadditive gain in this
    sample.** Some early groups have useful nonadditivity, but the original pattern
    of all-negligible singleton contributions and a large joint contribution is not
    observed at the fixed thresholds. Late effects are small and do not provide
    convincing evidence of a hidden group-level benefit under this intervention.
    This is an exploratory, protocol-specific conclusion, not a universal absence
    of joint coding or a measurement of zero correlation.
    
    The table shows equal-image-weighted mean gains in **probability points** relative
    to retaining no visual tokens at that boundary. These are not answer accuracies.
    
    | Boundary | 1 token | 2 tokens | 3 tokens | 4 tokens |
    |---|---:|---:|---:|---:|
    | 0 | +0.4390 | +0.8305 | +1.2156 | +1.5740 |
    | 8 | +0.0224 | +0.0264 | +0.0244 | +0.0222 |
    | 16 | -0.0027 | -0.0067 | -0.0114 | -0.0157 |
    | 24 | -0.0055 | -0.0101 | -0.0144 | -0.0181 |
    | 28 | -0.0023 | -0.0043 | -0.0061 | -0.0084 |
    
    At boundary 0, four times the average singleton gain predicts **+1.7560 pp**,
    compared with the observed +1.5740 pp. The average additive excess is **-0.1819 pp**
    with a pointwise exploratory 95% image-cluster bootstrap interval of
    **[-0.4291, +0.0342] pp**. This does not establish an average positive excess.
    For pairs, the average excess is -0.0475 pp; for triples -0.1013 pp. Growth of
    joint gain with group size alone is therefore not evidence of complementarity.
    
    ![Matched subset-size depth profiles](size_depth.png)
    
    The right panel is the mean magnitude of the inclusion-exclusion coefficient
    of order n. For n=1 it is the singleton effect. It is not total group utility;
    a large fourth-order coefficient can coexist with negative additive excess.
    Higher-order coefficients at late layers can also amplify numerical errors.
    
    ## How frequent are appreciable effects?
    
    The following additional filters are **post-hoc descriptive diagnostics**, not
    new preregistered discovery criteria. The original event remains unchanged.
    
    | Boundary | Groups with joint gain >5 pp and additive excess >2 pp | Images represented | Groups with absolute H4 >1 pp | Images represented |
    |---|---:|---:|---:|---:|
    | 0 | 21 / 1,600 | 11 / 199 | 51 / 1,600 | 22 / 199 |
    | 8 | 1 / 1,600 | 1 / 199 | 3 / 1,600 | 2 / 199 |
    | 16 | 0 / 1,600 | 0 / 199 | 0 / 1,600 | 0 / 199 |
    | 24 | 0 / 1,600 | 0 / 199 | 1 / 1,600 | 1 / 199 |
    | 28 | 0 / 1,600 | 0 / 199 | 0 / 1,600 | 0 / 199 |
    
    Thus nonadditivity is not just one isolated example, but large useful effects
    are uncommon and concentrated early. Absolute H4 includes **negative** terms;
    it is not a count of beneficial group effects. The two columns answer different
    questions and must not be conflated.
    
    """Freeze new image-disjoint samples and answer variants without model outputs."""
    from collections import Counter
    import hashlib
    import importlib.util
    import json
    from pathlib import Path
    import random
    import zipfile
    import sentencepiece as spm
    
    ROOT=Path(__file__).resolve().parents[2]
    HERE=Path(__file__).resolve().parent
    SEED=2026111702
    
    
    def save(path,value):
        if path.exists(): assert json.loads(path.read_text())==value,'Refuse to replace frozen input'
        path.write_text(json.dumps(value,indent=2)+'\n')
    
    
    def main():
        spec=importlib.util.spec_from_file_location('official',ROOT/'third_party/information-horizon/llava/eval/m4c_evaluator.py')
        official=importlib.util.module_from_spec(spec);spec.loader.exec_module(official)
        normalize=official.EvalAIAnswerProcessor();evaluator=official.TextVQAAccuracyEvaluator()
        models=json.loads((ROOT/'artifacts/models.json').read_text())
        sp=spm.SentencePieceProcessor(model_file=str(Path(models['liuhaotian/llava-v1.5-7b']['path'])/'tokenizer.model'))
        annpath=ROOT/'artifacts/TextVQA_0.5.1_val.json'
        anns=json.loads(annpath.read_text())['data'];lookup={(e['image_id'],e['question'].lower()):e for e in anns}
        annid={e['question_id']:e for e in anns}
        source=ROOT/'artifacts/questions.jsonl';rows=[json.loads(s) for s in source.read_text().splitlines()]
        old=[ROOT/'experiments/textvqa20/subset.json',ROOT/'experiments/textvqa200/subset.json']
        excluded={e['image_id'] for path in old for e in json.loads(path.read_text())['examples']}
        byimage={}
        for index,row in enumerate(rows):
            gt=lookup[row['question_id'],row['text'].split('\n')[0].lower()]
            if gt['image_id'] in excluded:continue
            if gt['image_id'] not in byimage or gt['question_id']<byimage[gt['image_id']][2]['question_id']:
                byimage[gt['image_id']]=(index,row,gt)
        empty_targets=[]
        for imageid,(_,_,gt) in list(byimage.items()):
            counts=Counter(normalize(x) for x in gt['answers'])
            if not sorted(counts,key=lambda x:(-counts[x],x))[0]:
                empty_targets.append(dict(image_id=imageid,question_id=gt['question_id']))
                del byimage[imageid]
        picked=random.Random(SEED).sample(sorted(byimage),500)
        def targets(e,gt):
            counts=Counter(normalize(x) for x in gt['answers'])
            target=sorted(counts,key=lambda x:(-counts[x],x))[0];assert target
            variants=set()
            for answer in gt['answers']:
                normalized=normalize(answer)
                variants.update([answer.strip(),normalized,normalized[:1].upper()+normalized[1:]])
            bytokens={}
            for text in sorted(variants):
                if not text:continue
                ids=sp.encode(text);assert ids and sp.eos_id() not in ids
                score=evaluator.eval_pred_list([dict(pred_answer=text,gt_answers=gt['answers'])])
                assert score>0
                key=tuple(ids+[sp.eos_id()])
                if key in bytokens:
                    assert bytokens[key]['textvqa_weight']==score
                    bytokens[key]['aliases'].append(text)
                else:bytokens[key]=dict(text=text,aliases=[text],token_ids=list(key),textvqa_weight=score)
            e.update(target_answer=target,reference_token_ids=sp.encode(target),
                     initial_boundary=sp.encode(target)[0]==29871,reference_answers=gt['answers'],
                     diagnostic_only=False,answer_variants=list(bytokens.values()))
            assert tuple(e['reference_token_ids']+[sp.eos_id()]) in bytokens
            return e
        image_dir=ROOT/'artifacts/measurement-confirmation/images';image_dir.mkdir(parents=True,exist_ok=True)
        examples=[]
        with zipfile.ZipFile(ROOT/'artifacts/train_val_images.zip') as archive:
            names={Path(n).name:n for n in archive.namelist() if n.endswith('.jpg')}
            for imageid in picked:
                index,row,gt=byimage[imageid];data=archive.read(names[row['image']])
                path=image_dir/row['image']
                if path.exists():assert path.read_bytes()==data
                else:path.write_bytes(data)
                e=dict(source_index=index,question_id=gt['question_id'],image_id=imageid,
                    image_path=str(path.relative_to(ROOT)),image_sha256=hashlib.sha256(data).hexdigest(),prompt=row['text'],groups=[])
                examples.append(targets(e,gt))
        metadata=dict(seed=SEED,layers=[0,8,16,24,28],ocr=True,kinds=['uniform','diverse','question_top'],
            diagnostic_examples=[],max_new_tokens=128,variants=True,
            variant_scope='Empty, full and six complete quartets; original metrics/generation on every subset',
            sampling='Uniform without replacement over remaining images, lowest question ID per image; unsorted RNG order; first 200 of 500 is a nested uniform sample.',
            excluded_images=sorted(excluded),empty_canonical_reference_exclusions=empty_targets,eligible_images=len(byimage),
            source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),annotation_sha256=hashlib.sha256(annpath.read_bytes()).hexdigest(),
            variant_rule='All original stripped annotation strings + official-normalized forms + normalized forms with first character uppercase; unique token sequences, append EOS; retain official positive soft-score weights. No model-output-derived variants.')
        for count in [200,500]:save(HERE/f'input{count}.json',dict(metadata,examples=examples[:count]))
        oldprobe=json.loads((ROOT/'experiments/measurement_validity/manifest.json').read_text())['examples'][:5]
        probe=[]
        for original in oldprobe:
            e=dict(original);e['image_path']='artifacts/textvqa200/images/'+e['image_id']+'.jpg'
            probe.append(targets(e,annid[e['question_id']]))
        save(HERE/'probe_manifest.json',dict(metadata,examples=probe,sampling='Five previously explored calibration images, excluded from new confirmation'))
        summary=dict(seed=SEED,eligible_images=len(byimage),excluded_images=len(excluded),empty_reference_exclusions=len(empty_targets),
            sample500=len(examples),sample200=200,
            initial_boundary500=sum(e['initial_boundary'] for e in examples),
            initial_boundary200=sum(e['initial_boundary'] for e in examples[:200]),
            variants500=dict(mean=sum(len(e['answer_variants']) for e in examples)/500,max=max(len(e['answer_variants']) for e in examples)),
            variants_probe=[len(e['answer_variants']) for e in probe])
        save(HERE/'preparation.json',summary);print(json.dumps(summary,indent=2))
    
    
    if __name__=='__main__':main()
    """Spatial interventions on the 12 by 12 grid of disjoint 2 by 2 windows."""
    import random
    
    LAYERS = (0, 1, 2, 4, 8, 16, 20)
    CONTEXT_LAYERS = (0, 4, 8)
    SEED = 2026111901
    FULL = tuple(range(576))
    
    
    def patches(windows):
        tokens = []
        for window in windows:
            row, col = divmod(window, 12)
            if not 0 <= window < 144:
                raise ValueError(window)
            start = 48 * row + 2 * col
            tokens.extend((start, start + 1, start + 24, start + 25))
        if len(tokens) != len(set(tokens)):
            raise ValueError("Overlapping windows")
        return tuple(sorted(tokens))
    
    
    def neighbors(window):
        row, col = divmod(window, 12)
        return [12 * r + c for r, c in ((row-1, col), (row+1, col), (row, col-1), (row, col+1))
                if 0 <= r < 12 and 0 <= c < 12]
    
    
    def candidates(qid):
        rng = random.Random(f"{SEED}:{qid}")
        orders = [rng.sample(range(144), 8) for _ in range(2)]
        adjacent = [rng.choice(neighbors(order[0])) for order in orders]
        used = set(orders[0] + orders[1] + adjacent)
        context = rng.sample(sorted(set(range(144)) - used), 4)
        return dict(orders=orders, adjacent=adjacent, context=context)
    
    
    def contrasts(design, layer):
        for repeat, order in enumerate(design['orders']):
            for size in (2, 4, 8):
    # Quale accesso all’immagine sostiene la risposta dopo il primo blocco?
    
    Manteniamo le sette immagini, il prompt OCR, il modello e i parametri del precedente esperimento. Ogni immagine ha una domanda e pesa ugualmente. Le tre domande 34809, 34983 e 35678 sono evidenziate perché il vuoto al layer 1 aveva raggiunto credito pieno migliorando sul vuoto al layer 0. Il confronto riguarda casi già selezionati.
    
    Dopo il primo blocco rimuoviamo tutti i 576 token visivi. Nel primo blocco incrociamo due fattori per tutte le teste: permettere o impedire alle query del prompt post-immagine di leggere le 576 chiavi visive, e permettere o impedire la stessa lettura alle query della risposta (cache in generazione, posizioni della continuazione in teacher forcing). Il primo token è predetto dall’ultima posizione del prompt. Prevediamo logit del primo passo identici per i due bracci che differiscono solo per l’accesso della risposta. Come quinto braccio rimuoviamo fisicamente l’immagine prima del primo blocco, conservando OCR e posizioni originarie.
    
    Per ogni braccio riportiamo risposta greedy, score TextVQA e massa pesata delle varianti con EOS. Confronti principali in FP32, ripetizione in FP16 sullo stesso backend. Per ogni metrica riportiamo perdita bloccando solo il prompt o solo la risposta rispetto all’accesso ordinario, perdita bloccandoli entrambi e interazione fattoriale. La chiusura del divario è valutata anche caso per caso rispetto alla rimozione fisica al layer 0, su score, token e differenza di massa. I confronti singoli distinguono la dipendenza dai due percorsi; il loro effetto congiunto può essere non additivo.
    
    Controlliamo l’intervento sia sul prompt sia sulla continuazione, i pesi di attenzione espliciti e le query non toccate, l’accordo con SDPA e i logit tra cache e passaggio completo indipendente. Per il confronto storico FP32 devono coincidere le sequenze e le masse dei due bracci ordinari con le condizioni vuote già auditate (tolleranza assoluta sulla massa 1e-6). Registriamo differenze di precisione nel confronto fra maschera e rimozione fisica. Le chiavi restano nella cache in tutti i bracci al layer 1.
    
    Dal root inviare `qsub experiments/window_interactions/visual_access/run.pbs`. Il run produce misure, audit e analisi sotto `artifacts/window-visual-access/run-<job>`.
    ✓ • 1.18s

## Activity

    $ python3 - <<'PY'
        import json, pathlib
        from pathlib import Path
        files=['experiments/textvqa400/subset.json','experiments/measurement_confirmation/input500.json','experiments/visual_access_confirmation/cohort.json','experiments/window_interactions/restoration_replica/cohort.json','experiments/window_interactions/cohorts.json','experiments/window_interactions/first_block/results/summary.json','artifacts/window-study/pilot-554555.hpc3-head1.unitn.it/pilot-report.json']
        for f in files:
         if not Path(f).exists(): print(f,'missing'); continue
         d=json.load(open(f)); print(f,list(d)[:40], {k:str(v)[:400] for k,v in d.items() if k in ['overlap','passed','status','precision','checks']})
        for f in ['experiments/measurement_confirmation/results200/oracle_selections.jsonl','experiments/window_interactions/restoration_replica/results/images.csv','experiments/visual_access_confirmation/results/cases.csv']:
         print(f,open(f).readline()[:1400])
        PY
        ls experiments/measurement_confirmation | head -55; head -35 experiments/token_interactions/prepare.py; cat experiments/window_interactions/first_block/results/summary.json | head -65; rg -in 'padding|50.4|24.5' experiments/semantic_groups/*md PROJECT_REVIEW_2026-11-16.md; ls artifacts/contextual-removal-550{028,401,415}.*/; tail -4 artifacts/contextual-removal-550{028,401,415}.*/job.log
    experiments/textvqa400/subset.json ['count', 'seed', 'population', 'criterion', 'source_sha256', 'annotation_sha256', 'subset_sha256', 'textvqa200_subset_sha256', 'unique_images', 'overlap_textvqa20_question_ids', 'examples'] {}
    experiments/measurement_confirmation/input500.json ['seed', 'layers', 'ocr', 'kinds', 'diagnostic_examples', 'max_new_tokens', 'variants', 'variant_scope', 'sampling', 'excluded_images', 'empty_canonical_reference_exclusions', 'eligible_images', 'source_sha256', 'annotation_sha256', 'variant_rule', 'examples'] {}
    experiments/visual_access_confirmation/cohort.json ['parent_sha256', 'manifest_sha256', 'excluded_prior_images', 'questions', 'images'] {}
    experiments/window_interactions/restoration_replica/cohort.json ['seed', 'available', 'excluded', 'source_sha256', 'annotation_sha256', 'prior_sha256', 'examples'] {}
    experiments/window_interactions/cohorts.json ['parent_sha256', 'pilot_image_ids', 'main_image_ids', 'manifests'] {}
    experiments/window_interactions/first_block/results/summary.json ['job', 'overlap', 'questions', 'profiles', 'robust'] {'overlap': "{'fp16_K0': {'count': 156, 'score_changes': 0, 'token_changes': 0, 'max_mass_difference': 0.0}, 'fp16_K1': {'count': 52, 'score_changes': 0, 'token_changes': 0, 'max_mass_difference': 0.0}, 'fp32_K0': {'count': 156, 'score_changes': 0, 'token_changes': 0, 'max_mass_difference': 0.0}}"}
    artifacts/window-study/pilot-554555.hpc3-head1.unitn.it/pilot-report.json ['resolution_passed', 'threshold', 'max_observed_pair_discrepancy', 'matched_interactions', 'pilot_timings', 'upstream_prefill_checks', 'main_shards', 'source_hashes', 'export_recovery'] {}
    experiments/measurement_confirmation/results200/oracle_selections.jsonl {"question_id": 37770, "image_id": "4e91b1f5869a3a7e", "initial_boundary": false, "layer": 0, "metric": "first_probability", "kind": "question_top", "repeat": 0, "tokens": [4, 373, 430, 467], "generated_text": "J. E. Taylor", "textvqa_score": 0.6, "metric_value": 9.058238121937178e-05}
    
    experiments/window_interactions/restoration_replica/results/images.csv question,image,fp32_k0,fp32_restored,fp16_k0,fp16_restored,common_k0,common_restored
    
    experiments/visual_access_confirmation/results/cases.csv question,image,precision,arm,text,score,mass,generated_token_ids,truncated
    
    ABLATIONS.md
    NUMERICAL_CHECKS.md
    PROTOCOL.md
    README.md
    RESULTS.md
    ROBUSTNESS_PROTOCOL.md
    STATUS.md
    STUDY_SUMMARY.md
    __pycache__
    ablations.py
    ablations_results
    analyze.py
    check_probe.py
    export_results.py
    input200.json
    input500.json
    launch.sh
    main200.pbs
    main500.pbs
    preflight.json
    preflight.py
    preparation.json
    prepare.py
    prepare_robustness.py
    probe.pbs
    probe_manifest.json
    probe_results
    readiness200.json
    readiness500.json
    results200
    robustness.pbs
    robustness_analysis.py
    robustness_launch.sh
    robustness_manifest.json
    robustness_results
    selected_groups200.json
    selection_audit.json
    submission.json
    test_variants.py
    variants.py
    """Freeze candidate pairs independently of interaction measurements."""
    from collections import Counter
    import hashlib
    import json
    from pathlib import Path
    from protocol import LAYERS, SEED, pairs_for
    
    root=Path(__file__).resolve().parents[2]
    source=root/'experiments/textvqa200/subset.json'
    manifest=json.loads(source.read_text())
    annotations=json.loads((root/'artifacts/TextVQA_0.5.1_val.json').read_text())['data']
    lookup={x['question_id']:x for x in annotations}
    # Normalization is the repository's official answer processor, imported without model dependencies.
    import importlib.util
    spec=importlib.util.spec_from_file_location('official',root/'third_party/information-horizon/llava/eval/m4c_evaluator.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    normalize=mod.EvalAIAnswerProcessor()
    examples=[]
    for item in manifest['examples']:
        counts=Counter(normalize(x) for x in lookup[item['question_id']]['answers'])
        target=sorted(counts,key=lambda x:(-counts[x],x))[0]
        assert target, 'Empty reference answer'
        examples.append(dict(**item,target_answer=target,pairs=pairs_for(item['question_id'])))
    protocol=dict(seed=SEED,layers=LAYERS,population=200,examples=examples,
        target_rule='Most frequent official-normalized annotation answer; lexical tie-break',
        position_policy='Preserve original RoPE positions; delete visual rows at boundary k before layer k',
        metric='First reference answer token probability; FP32 softmax over FP16 logits',
        source_manifest_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        annotation_sha256=manifest['annotation_sha256'],
        probe=dict(indices=list(range(5)),layers=[0,24],pairs_per_kind=2),
        thresholds=dict(singleton_abs=0.01,joint_gain=0.05,interaction=0.02),
        threshold_note='Descriptive fixed probability-point thresholds; not tuned on interaction outcomes; export continuous values')
    p=root/'experiments/token_interactions/manifest.json'
    if p.exists(): assert json.loads(p.read_text())==protocol,'Different frozen protocol'
    p.write_text(json.dumps(protocol,indent=2)+'\n')
    {
      "job": "run-560938.hpc3-head1.unitn.it",
      "overlap": {
        "fp16_K0": {
          "count": 156,
          "score_changes": 0,
          "token_changes": 0,
          "max_mass_difference": 0.0
        },
        "fp16_K1": {
          "count": 52,
          "score_changes": 0,
          "token_changes": 0,
          "max_mass_difference": 0.0
        },
        "fp32_K0": {
          "count": 156,
          "score_changes": 0,
          "token_changes": 0,
          "max_mass_difference": 0.0
        }
      },
      "questions": {
        "34809": {
          "size": 4,
          "sets": 2,
          "robust": 0,
          "gain_both": 0,
          "fp16": {
            "empty": [
              0.6,
              1.0
            ],
            "empty_text": [
              "Same",
              "Same same"
            ],
            "minimal": 0,
            "improving": 0,
            "proper_improves": 0
          },
          "fp32": {
            "empty": [
              0.6,
              1.0
            ],
            "empty_text": [
              "Same",
              "Same same"
            ],
            "minimal": 0,
            "improving": 0,
            "proper_improves": 0
          }
        },
        "34983": {
          "size": 5,
          "sets": 1,
          "robust": 0,
          "gain_both": 0,
          "fp16": {
            "empty": [
              0.0,
              1.0
            ],
    experiments/semantic_groups/README.md:56:preprocessing: square padding with integer floor offsets, resize to 336, grid
    experiments/semantic_groups/RESULTS.md:115:### Padding caveat
    experiments/semantic_groups/RESULTS.md:117:Each flagged quartet contains **three patches entirely in square padding** and
    experiments/semantic_groups/RESULTS.md:119:vertical padding is 128 pixels on each side before square resizing. The two
    experiments/semantic_groups/RESULTS.md:122:Across all images, the question-top policy selects about **50.4%** patch centers
    experiments/semantic_groups/RESULTS.md:123:in padding, versus **24.5%** for uniform and **26.9%** for question-diverse.
    experiments/semantic_groups/RESULTS.md:126:image content. However, CLIP patch representations are contextual: padding-region
    experiments/semantic_groups/RESULTS.md:127:tokens can carry information from the image, so geometric padding is not proof
    experiments/semantic_groups/STATUS.md:23:  29871 and each containing three padding-region patches. No strict event or
    PROJECT_REVIEW_2026-11-16.md:27:   both concern that token, on one image, with three padding patches per quartet.
    PROJECT_REVIEW_2026-11-16.md:71:| 200-question pruning pilot | 524559 | OCR | 1,000 generated answers | 7m20s |
    PROJECT_REVIEW_2026-11-16.md:298:- **Each has three patches entirely in padding.** This prevents a direct
    PROJECT_REVIEW_2026-11-16.md:309:Question-top selects about **50.4% padding-centered patches**, versus 24.5%
    PROJECT_REVIEW_2026-11-16.md:357:| Padding explains the discovered effects mechanistically | Not established |
    PROJECT_REVIEW_2026-11-16.md:362:generated-answer checks for intervention groups, padding-matched ablations,
    PROJECT_REVIEW_2026-11-16.md:409:baseline (1 min), matched candidate/depth findings (4 min), the tokenizer/padding
    artifacts/contextual-removal-550028.hpc3-head1.unitn.it/:
    divprune-source.sha256
    git-head.txt
    gpu-assignment.json
    job.log
    source
    source-hashes.txt
    source.patch
    
    artifacts/contextual-removal-550401.hpc3-head1.unitn.it/:
    divprune-source.sha256
    git-head.txt
    gpu-assignment.json
    job.log
    source
    source-hashes.txt
    source.patch
    
    artifacts/contextual-removal-550415.hpc3-head1.unitn.it/:
    divprune-source.sha256
    environment.txt
    git-head.txt
    gpu-assignment.json
    gpu.env
    job.log
    manifest.json
    probe
    probe_manifest.json
    source
    source-hashes.txt
    source.patch
    tail: option used in invalid context -- 4
    ✗ (1) • 1.39s

## Activity

    $ python3 - <<'PY'
        import json,csv,statistics as s
        from pathlib import Path as P
        def d(f):return json.load(open('experiments/'+f))
        b=d('textvqa400/subset.json')['examples']; e=d('measurement_confirmation/input500.json')['examples']; r=d('window_interactions/restoration_replica/cohort.json')['examples']; print('b400',len(set(x['image_id'] for x in b)))
        for sample in [e[:200],e[200:400],e[400:],r]:
         print([len({x[k] for x in sample}&{x[k] for x in b}) for k in ['image_id','question_id']])
        a=[json.loads(l) for l in open('experiments/measurement_confirmation/results200/oracle_selections.jsonl') if json.loads(l)['layer']==0]
        for m in sorted(set(x['metric'] for x in a)):
         print(m,s.mean(x['textvqa_score'] for x in a if x['metric']==m))
        rr=list(csv.DictReader(open('experiments/window_interactions/restoration_replica/results/images.csv')));print([x for x in rr if int(x['common_restored'])],sum(int(x['common_k0']) for x in rr))
        t=json.load(open(next(P('artifacts/window-study').glob('pilot-*/pilot-report.json')))); print({k:v for k,v in t.items() if k in ['resolution_passed','threshold','max_observed_pair_discrepancy','export_recovery']})
        PY
        for f in artifacts/contextual-removal-550{028,401,415}.*/job.log; do tail -n 5 "$f"; done
        cat experiments/window_interactions/minimal_subsets/PROTOCOL.md | head -12; cat experiments/measurement_confirmation/ABLATIONS.md | head -45; head -35 experiments/contextual_removal/PROTOCOL.md; rg --files -g AGENTS.md --hidden -g '!artifacts' -g '!.venv'; cat experiments/joint_coding/PROTOCOL.md | head -35
    Traceback (most recent call last):
      File "<stdin>", line 10, in <module>
    b400 393
    [9, 6]
    [11, 9]
    [7, 4]
    [0, 0]
    first_probability 0.411
    mean_reference_log_probability 0.4395
    variant_log_mass 0.459
    variant_log_weighted_mass 0.4695
      File "<stdin>", line 10, in <listcomp>
    ValueError: invalid literal for int() with base 10: '[]'
        assigned_uuid = scheduler_device_uuid(report['inherited_cuda_visible_devices'])
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/jacopo.grassi/advCV/PruKen/experiments/textvqa200/gpu_guard.py", line 32, in scheduler_device_uuid
        raise RuntimeError("Shared node requires a single CUDA device identified by the PBS job environment")
    RuntimeError: Shared node requires a single CUDA device identified by the PBS job environment
        assigned_uuid = isolated_device_uuid(job, report)
                        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/jacopo.grassi/advCV/PruKen/experiments/textvqa200/gpu_guard.py", line 82, in isolated_device_uuid
        raise RuntimeError("Shared allocation has neither a PBS CUDA device assignment nor verifiable isolation to one GPU")
    RuntimeError: Shared allocation has neither a PBS CUDA device assignment nor verifiable isolation to one GPU
                      ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "/home/jacopo.grassi/advCV/PruKen/experiments/measurement_validity/run.py", line 81, in close
        assert error<=logit_tol and (prob<=prob_tol or not strict_probability),(label,error,prob)
                                     ^^^^^^^^^^^^^^
    AssertionError: ('variant_eos_parallel_vs_independent', 0.015625, 0.005741477012634277)
    # Dimensione minima dei sottoinsiemi di otto finestre
    
    Nel campione precedente di 200 immagini, selezioniamo tutti i gruppi casuali di otto finestre al layer 0 per cui lo score TextVQA della risposta greedy supera quello del controllo vuoto e nessuna finestra singola migliora sul vuoto. Il criterio individua 15 gruppi su 14 immagini. [Studio di origine](../RESULTS.md) · [Identificativi e hash dei manifest](selection.json)
    
    Per ogni gruppo valutiamo i 256 sottoinsiemi delle sue otto finestre, mantenendo insieme le quattro patch di ciascuna finestra. Deduplicando per domanda otteniamo 3.839 sottoinsiemi. Aggiungiamo un controllo con tutti i 576 token per ciascuna delle 14 immagini. Ripetiamo i 180 sottoinsiemi comuni allo studio precedente e confrontiamo token generati, score e massa pesata. Usiamo lo stesso modello, prompt OCR, limite di generazione e ordinamento spaziale del lavoro di origine.
    
    Per ogni gruppo misuriamo due cardinalità minime. La prima richiede uno score strettamente superiore al vuoto, la seconda uno score almeno pari al gruppo di otto, purché questo abbia migliorato sul vuoto. Riportiamo tutti gli ex aequo. Arrotondiamo lo score ufficiale alla decima cifra decimale prima dei confronti per eliminare differenze d'aritmetica floating point. Le due misure riguardano il credito ottenuto, che può essere uguale anche per risposte scritte diversamente.
    
    Misuriamo l'intera famiglia di sottoinsiemi sia in FP16 con FlashAttention 2 sia in FP32 con attenzione eager, su H100. Il secondo profilo converte in FP32 i pesi già caricati. Il confronto valuta la stabilità congiunta rispetto a precisione di calcolo e backend. Ogni profilo deve superare l'audit delle condizioni, dei logit, delle varianti e dello score ufficiale. Registriamo eventuali rigenerazioni discordanti rispetto allo studio padre e generazioni troncate.
    
    Dal root del repository, `python3 experiments/window_interactions/minimal_subsets/prepare_cases.py` congela i manifest locali partendo dai risultati originari. Ciascuno dei quattro job `run.pbs` riceve `PART=part-0` fino a `part-3`. La tabella locale `artifacts/window-subsets/submissions.tsv` associa ogni partizione al job completato. Dopo i quattro audit per ciascun profilo, `analyze_cases.py` genera le frequenze descrittive, la tabella dei casi e i minimi per gruppo.
    
    # Measurement components — exploratory analysis, 17 November 2026
    
    All results below reuse the saved 200-image confirmation outputs; no new GPU
    inference or outcome-based sample selection is involved. The original primary
    +5.85 pp contrast is unchanged. These analyses were specified after that result
    was known and must not be presented as a second independent confirmation.
    
    Each metric chooses among the same six quartets; the table reports official
    TextVQA score of the chosen quartet's existing greedy answer at boundary 0.
    
    | Selection metric | Selected-answer score |
    |---|---:|
    | First canonical token | 41.10% |
    | Canonical mean/sum log likelihood, no EOS | 43.95% |
    | Canonical sequence likelihood, including EOS | 44.95% |
    | Canonical + first-character uppercase spelling, including EOS | 46.80% |
    | All normalized annotation aliases, no added case variants, including EOS | 43.90% |
    | Normalized aliases + first-character uppercase spellings, including EOS | 45.90% |
    | All frozen spellings, unweighted | 45.90% |
    | All frozen spellings, weighted by official score | 46.95% |
    
    Both mean and sum canonical log likelihood choose exactly the same group for
    every image/depth, as required because target length is constant across a given
    image's candidates. EOS/no-EOS controls use probabilities from the same saved
    EOS-terminated forward pass, avoiding a separate FP16 pass-shape difference.
    Token paths are deduplicated when different spellings share a tokenization.
    
    Selected paired component contrasts at boundary 0, in score percentage points:
    
    | Addition/change | Difference | Exploratory pointwise 95% interval |
    |---|---:|---:|
    | Canonical sequence: add EOS | +1.00 | [0.00, 2.50] |
    | Canonical EOS sequence: add capitalized form | +1.85 | [0.35, 3.85] |
    | Canonical EOS sequence: add normalized aliases | −1.05 | [−2.85, 0.30] |
    | Normalized aliases: add capitalized forms | +2.00 | [−0.20, 4.65] |
    | Canonical + case: add normalized aliases | −0.90 | [−2.30, 0.15] |
    | Normalized aliases + case: add original spellings | 0.00 | [0.00, 0.00] |
    | All spellings: apply official score weights | +1.05 | [0.00, 2.45] |
    
    Intervals use 10,000 paired image-bootstrap draws, seed 2026111704, without
    multiple-comparison correction. They are not evidence of equivalence when they
    span zero. These are conditional component contrasts, not an additive causal
    decomposition of +5.85 pp: components interact, and metrics can pick the same
    answer despite different ranks. A zero score difference does not imply identical
    selected groups or identical answer strings.
    # Contextual removal pilot
    
    This pilot tests whether low individual contribution can coexist with a harmful
    joint deletion when many visual tokens remain. It uses the 20 explored images
    from joint pilot 541535 in the same order, including all of its positive and zero
    cases without further outcome filtering. It provides calibration for a later
    image-disjoint study. See the joint pilot and case follow-up for previous evidence.
    
    ## Interventions
    
    For each image, call the vendored DivPrune selector on the 576 projected visual
    embeddings and save its ordered top 144. The first 72 define the smaller context.
    Draw 24 of those 72 patches without replacement using Python Random and seed
    `2026111801:<question_id>`. Partition the draw, in draw order, into six quartets.
    These candidate deletion groups are fixed before scoring and shared between both
    contexts and both boundaries. Only this set of candidates is compared. This is a
    test of removing four more tokens, so final budgets are 68 and 140 respectively.
    
    Evaluate before decoder blocks 0 and 20. At each boundary run the intact prefix,
    preserve the original text states and positions, then retain the DivPrune context
    or its exact difference with each deletion subset. The context is imposed at the
    intervention boundary. This deliberately controls prefix states; it is different
    from an early DivPrune pass followed by a second pruning step. The deep empty
    control can already have image evidence in text states. Keep the official OCR
    prompt, pinned LLaVA-1.5-7B/CLIP, FP16 without quantization, greedy generation and
    official TextVQA evaluation. Full, empty and standalone singleton controls are
    shared at each boundary. Evaluate every deletion subset for every quartet in
    each context. Measure the first canonical token and all existing weighted EOS
    answer variants, including for contextual singleton deletions.
    
    ## Frozen descriptive comparisons
    
    With context B and scalar response F, a removal loss is
    `L_B(D) = F(B) - F(B without D)`. Positive loss means a reduction in the
    response. The excess `L_B(G) - sum_i L_B({i})` measures nonadditivity in that
    # Joint visual contributions with answer-set measurements
    
    Version 1, frozen 17 November 2026 before new coalition-variant outcomes.
    This is a small **calibration on explored images**, not held-out confirmation.
    The original research question motivates a retain-only intervention study of
    functional nonadditivity, not an estimator of Shannon/PID shared information.
    
    ## Cohort, candidates and controls
    
    From the completed 200-image confirmation manifest, sort native question IDs and
    sample 20 with `random.Random(2026111706).sample(ids,20)`. Use IDs only, without
    filtering on first-token flags, score gains, correctness or numerical margins.
    Reuse all six fixed quartets (two uniform, two diverse, two question-top) and
    their exact patch IDs at boundaries **0, 8, 16, 24, 28**. Keep the official OCR
    prompts, all text states, original RoPE positions, pinned LLaVA/CLIP revisions,
    FP16/no quantization and deterministic generation (EOS or 128 tokens).
    Select no new candidates from response outcomes. Empty/full controls are shared;
    all 16 subsets per quartet are evaluated, with repeated coalitions deduplicated.
    
    On every coalition, measure original first-token probability, original canonical
    sequence diagnostics, every already frozen annotation-derived variant including
    EOS, weighted/unweighted finite-set mass, actual generated answer and official
    TextVQA soft score. This fills the missing singleton/pair/triple **variant**
    measurements; the earlier primary +5.85 pp analysis remains unchanged.
    
    Outcome-blind numerical subset: choose two initial-boundary and two other-target
    images from those 20 using RNG seed 2026111707, based only on reference token IDs.
    Evaluate every coalition of the same six groups at boundaries 0/24 under
    FP16 eager and FP32 eager, alongside the main FP16 FlashAttention results.
    If a stratum has fewer than two, include it fully and fill remaining slots by ID
    sampling without outcomes. Report subset membership and avoid universal bounds.
    FP32 casts loaded weights/vision encoder; no new checkpoint precision is inferred.
    
    ## Fixed estimands
    
    ✓ • 2.06s

## Activity

    $ python3 - <<'PY'
        import json,csv,collections
        from pathlib import Path as P
        rr=list(csv.DictReader(open('experiments/window_interactions/restoration_replica/results/images.csv')));print([x for x in rr if json.loads(x['common_restored'])],sum(len(json.loads(x['common_k0'])) for x in rr))
        t=json.load(open(next(P('artifacts/window-study').glob('pilot-*/pilot-report.json')))); print({k:v for k,v in t.items() if k in ['resolution_passed','threshold','max_observed_pair_discrepancy','export_recovery']})
        cc=list(csv.DictReader(open('experiments/visual_access_confirmation/results/cases.csv')));print({r['arm'] for r in cc});print({r['arm']:sum(float(i['mass']) for i in cc if i['precision']=='fp32' and i['arm']==r['arm']) for r in cc})
        PY
        rg -i 'fail|abort|cancel|repair|error|rejected' experiments/{token_interactions,group_interactions,measurement_confirmation,measurement_validity}/STATUS.md | tail -30; rg -n 'qsub|re-run|rerun' experiments/measurement_confirmation/README.md; ls artifacts/window-{prompt-read,visual-access,restoration,first-block,subsets}; cat experiments/token_interactions/protocol.py | head -44; cat experiments/representation_groups_ocr/RESULTS.md | sed -n '25,65p'; ls experiments/window_interactions/results; git ls-files 'experiments/measurement_confirmation/input*' 'experiments/textvqa400/results/*/selection.json'
    Traceback (most recent call last):
      File "<stdin>", line 3, in <module>
      File "<stdin>", line 3, in <listcomp>
      File "/usr/lib64/python3.9/json/__init__.py", line 346, in loads
        return _default_decoder.decode(s)
      File "/usr/lib64/python3.9/json/decoder.py", line 337, in decode
        obj, end = self.raw_decode(s, idx=_w(s, 0).end())
      File "/usr/lib64/python3.9/json/decoder.py", line 355, in raw_decode
        raise JSONDecodeError("Expecting value", s, err.value) from None
    json.decoder.JSONDecodeError: Expecting value: line 1 column 2 (char 1)
    experiments/token_interactions/STATUS.md:pair checks, also matched exactly (max logit and target-probability error 0).
    experiments/group_interactions/STATUS.md:  0–4, and ten repeated-quartet checks: maximum logit/probability error **0**.
    experiments/measurement_confirmation/STATUS.md:  It was cancelled at 23:43:33 CET, before starting, and cancellation was verified
    experiments/measurement_validity/STATUS.md:  0.015625). No completed main or semantic comparison produced. Failure retained.
    experiments/measurement_validity/STATUS.md:  FP32 has none. Strict FP32 cache/parallel max errors: 4.1962e-5 logits and
    experiments/measurement_validity/STATUS.md:  are local observations, not a universal error bound; do not hide them as zero.
    30:qsub experiments/measurement_confirmation/probe.pbs
    41:qsub -v CONFIRMATION_PROBE_RUN=artifacts/measurement-confirmation-probe-PROBE_JOB_ID \
    45:qsub -v CONFIRMATION_PROBE_RUN=artifacts/measurement-confirmation-probe-PROBE_JOB_ID \
    artifacts/window-first-block:
    manifest.json
    run-560938.hpc3-head1.unitn.it
    
    artifacts/window-prompt-read:
    run-561069.hpc3-head1.unitn.it
    run-561085.hpc3-head1.unitn.it
    
    artifacts/window-restoration:
    run-563522.hpc3-head1.unitn.it
    
    artifacts/window-subsets:
    analysis
    analysis-job.txt
    overlap.json
    part-0-558976.hpc3-head1.unitn.it
    part-0.json
    part-1-558977.hpc3-head1.unitn.it
    part-1.json
    part-2-558978.hpc3-head1.unitn.it
    part-2.json
    part-3-558979.hpc3-head1.unitn.it
    part-3.json
    submissions.tsv
    
    artifacts/window-visual-access:
    run-561138.hpc3-head1.unitn.it
    """Pure CPU utilities for the frozen pair experiment."""
    import random
    
    LAYERS = [0, 8, 16, 24, 28]
    SEED = 20261115
    
    def pairs_for(question_id):
        rng = random.Random(f'{SEED}:{question_id}')
        used, result = set(), []
        for kind in ['adjacent', 'separated']:
            while sum(x['kind']==kind for x in result) < 8:
                i,j = rng.sample(range(576),2)
                distance = abs(i//24-j//24)+abs(i%24-j%24)
                if (kind=='adjacent' and distance!=1) or (kind=='separated' and distance<12): continue
                if i in used or j in used: continue
                used.update([i,j]); result.append(dict(kind=kind,tokens=sorted([i,j])))
        return result
    
    def interaction(f0, fi, fj, fij):
        return fij-fi-fj+f0
    
    def positions_to_keep(length, offset, count, selected):
        assert len(selected)==len(set(selected)) and all(0<=i<count for i in selected)
        return list(range(offset))+[offset+i for i in sorted(selected)]+list(range(offset+count,length))
    equally. The joint gain is relative to removing all visual tokens at that boundary.
    
    | Criterion, boundary 0 | Joint gain without OCR | Joint gain with OCR | Additive excess with OCR |
    |---|---:|---:|---:|
    | Uniform | +1.578 | +1.375 | +0.037 |
    | Local 2x2 | +1.282 | +1.290 | -1.355 |
    | Similar | +1.481 | +1.563 | -0.589 |
    | Diverse | +4.628 | **+4.294** | **-1.378** |
    
    With OCR, diverse minus uniform joint gain is **+2.919 pp**, paired image-bootstrap
    95% interval **[+1.432, +4.741] pp**. The early selection advantage remains.
    Its negative additive excess has interval **[-2.162, -0.683] pp**: individual
    gains sum to +5.672 pp, exceeding the quartet's joint +4.294 pp. This does not
    support a mean superadditive benefit. Uniform excess is +0.037 pp, interval
    [-0.154, +0.268] pp. Local/similar excess means are also negative.
    
    The OCR-minus-no-OCR early joint-gain differences are -0.203 pp (uniform),
    +0.008 pp (local), +0.081 pp (similar), -0.333 pp (diverse). All four exploratory
    intervals include zero. This does not establish equivalence between OCR modes.
    
    ## All measured depths with OCR
    
    | Boundary | Uniform joint gain | Local joint gain | Similar joint gain | Diverse joint gain |
    |---|---:|---:|---:|---:|
    | 0 | +1.3752 | +1.2900 | +1.5627 | +4.2942 |
    | 8 | +0.0450 | -0.0230 | -0.0299 | +0.0861 |
    | 16 | +0.0176 | +0.0065 | +0.0079 | +0.0112 |
    | 24 | +0.0019 | -0.0033 | -0.0017 | -0.0084 |
    | 28 | +0.0019 | +0.0000 | +0.0019 | +0.0020 |
    
    No large late-layer benefit appears. At boundary 8, diverse joint gain decreases
    from +0.3718 to +0.0861 pp, paired difference **-0.2858 pp**, interval
    [-0.5056, -0.0950] pp. Uniform and local also decrease with pointwise intervals
    below zero there; similar's interval crosses zero. These are exploratory contrasts,
    not corrected confirmatory tests or evidence of a universal horizon.
    
    ## Interaction events
    
    The original event — all |singleton gains| <1 pp, joint gain >5 pp and additive
    excess >2 pp — occurs **zero times for every criterion at every depth**. The
    stricter event requiring negligible effects for every proper subset is also zero.
    curves.csv
    paired_controls.csv
    primary_horizon.pdf
    simultaneous_band.csv
    size_depth.pdf
    summary.json
    experiments/measurement_confirmation/input200.json
    experiments/textvqa400/results/2026-11-18/selection.json
    ✓ • 1.02s

## Activity

    $ python3 - <<'PY'
        import csv,ast,json,statistics
        from pathlib import Path as P
        rr=list(csv.DictReader(open('experiments/window_interactions/restoration_replica/results/images.csv')));print([x for x in rr if ast.literal_eval(x['common_restored'])],sum(len(ast.literal_eval(x['common_k0'])) for x in rr))
        t=json.load(open(next(P('artifacts/window-study').glob('pilot-*/pilot-report.json')))); print({k:v for k,v in t.items() if k in ['resolution_passed','threshold','max_observed_pair_discrepancy','export_recovery']})
        cc=list(csv.DictReader(open('experiments/visual_access_confirmation/results/cases.csv')));print({r['arm'] for r in cc});print({r['arm']: [statistics.mean(float(i[z]) for i in cc if i['precision']=='fp32' and i['arm']==r['arm']) for z in ['mass','score']] for r in cc[:10]})
        PY
        ls artifacts/window-prompt-read/run-561069*; tail -n 3 artifacts/window-prompt-read/run-561069.*/job.log; head -15 experiments/group_interactions/protocol.py; cat experiments/measurement_confirmation/submission.json | head -20; ls artifacts/measurement-robustness-539987.*/; tail -n 4 artifacts/measurement-robustness-539987.*/job.log; cat experiments/window_interactions/restoration_replica/results/images.csv | rg -v ',\[\]$' | head -4
    [{'question': '39090', 'image': 'd62492cee124713e', 'fp32_k0': '12', 'fp32_restored': '1', 'fp16_k0': '12', 'fp16_restored': '1', 'common_k0': '[(0, 6, 120), (0, 7, 58, 120), (0, 15, 120), (0, 36, 120), (6, 7, 36, 120), (15, 36, 120), (15, 45, 123), (15, 59, 123), (15, 66, 123), (45, 59, 123), (45, 66, 123), (59, 66, 123)]', 'common_restored': '[(59, 66, 123)]'}] 35
    {'resolution_passed': True, 'threshold': 0.01, 'max_observed_pair_discrepancy': 0.003026860282408006, 'export_recovery': {'job': '554555', 'pbs_exit': 1, 'original_snapshot': 'source-hashes.json', 'changed_file': 'experiments/window_interactions/pilot.py', 'original_sha256': '7b803bf2bce70bbe6b4a5e16fee1aadd05ee388f5572783fd2b4ae63d9f12c30', 'export_sha256': '0918f5fdad909e42efdd89885eb1641b0448b8e80df939ffbc50a8cc99b90094', 'change': 'Convert NumPy scalar to Python float before JSON export. All original inputs and three audited profiles verified.'}}
    {'both_blocked', 'prompt_blocked', 'physical_k0', 'answer_blocked', 'ordinary'}
    {'ordinary': [0.21136588212228588, 0.346], 'prompt_blocked': [0.1251791418328537, 0.318], 'answer_blocked': [0.21055918638543492, 0.346], 'both_blocked': [0.1246211180285001, 0.318], 'physical_k0': [0.12462099165874306, 0.318]}
    fp32
    gpu.env
    gpu.json
    job.log
    source-hashes.txt
        assert type(attention).__name__=='LlamaAttention'
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError
    """Quartet geometry, OCR removal and exact coalition interaction arithmetic."""
    from itertools import combinations
    import random
    
    LAYERS=[0,8,16,24,28]
    SEED=2026111504
    
    def without_ocr(prompt):
        lines=prompt.split('\n')
        assert len(lines)==3 and lines[1].startswith('Reference OCR token: ')
        assert lines[2]=='Answer the question using a single word or phrase.'
        return '\n'.join([lines[0],lines[2]])
    
    def expected_prompt(example, ocr=False):
        source=example['source_prompt_with_ocr']
    {
      "long_attempt": {
        "job": "538448.hpc3-head1.unitn.it",
        "state": "Q",
        "queue": "commonGPUQ",
        "comment": "Not Running: Insufficient amount of resource: queuelist ",
        "resources": {
          "mem": "64gb",
          "ncpus": 4,
          "ngpus": 1,
          "nodect": 1,
          "place": "excl",
          "select": "1:ncpus=4:mem=64gb:ngpus=1:gpu_type=H100",
          "walltime": "20:00:00"
        }
      },
      "long_last_queued_check": {
        "job": "538448.hpc3-head1.unitn.it",
        "state": "Q",
        "ctime": "Mon Nov 16 23:41:53 2026",
    SOURCE_SHA256SUMS
    git-head.txt
    gpu-assignment.json
    gpu.env
    job.log
    manifest.json
    source
    source.patch
    experiments/measurement_confirmation/robustness_launch.sh: line 19: artifacts/measurement-robustness-539987.hpc3-head1.unitn.it/gpu.env+nvidia-smi: No such file or directory
    question,image,fp32_k0,fp32_restored,fp16_k0,fp16_restored,common_k0,common_restored
    39090,d62492cee124713e,12,1,12,1,"[(0, 6, 120), (0, 7, 58, 120), (0, 15, 120), (0, 36, 120), (6, 7, 36, 120), (15, 36, 120), (15, 45, 123), (15, 59, 123), (15, 66, 123), (45, 59, 123), (45, 66, 123), (59, 66, 123)]","[(59, 66, 123)]"
    ✓ • 1.09s

## Activity

    $ cat experiments/window_interactions/restoration_replica/results/summary.json | head -105; rg -n 'seed|SEED|bootstrap' experiments/{group_interactions/analysis/README.md,representation_groups/README.md,semantic_groups/README.md,window_interactions/analyze.py} | head -35; cat experiments/window_interactions/restoration_replica/results/contrasts.csv | rg '39090' | head -1 | cut -c1-600; rg 'images|excluding|smoke|overlap' experiments/textvqa200/subset.json | head -4
    {
      "primary": {
        "events": 1,
        "images": 100,
        "proportion": 0.01,
        "wilson95": [
          0.0017674320641406435,
          0.054486196178705294
        ]
      },
      "conditional": {
        "events": 1,
        "images": 8,
        "proportion": 0.125,
        "wilson95": [
          0.02241749145005667,
          0.47088818221285345
        ]
      },
      "common_k0_groups": 35,
      "restored_groups": 1,
      "per_precision": {
        "fp32": {
          "conditions": 30894,
          "truncated": 1,
          "k0_measured": 30320,
          "k0_family": 51030,
          "max_logit_error": 3.2782554626464844e-05
        },
        "fp16": {
          "conditions": 30890,
          "truncated": 0,
          "k0_measured": 30280,
          "k0_family": 51030,
          "max_logit_error": 0.0283203125
        }
      },
      "jobs": [
        "563549.hpc3-head1.unitn.it",
        "563550.hpc3-head1.unitn.it",
        "563551.hpc3-head1.unitn.it",
        "563552.hpc3-head1.unitn.it",
        "563553.hpc3-head1.unitn.it",
        "563554.hpc3-head1.unitn.it",
        "563555.hpc3-head1.unitn.it",
        "563556.hpc3-head1.unitn.it"
      ],
      "method": {
        "experiments/window_interactions/restoration_replica/cohort.json": "37f8a018cf88b61904e443228c360b414f72b61488b0b054b5c1d1fc81819157",
        "experiments/window_interactions/restoration_replica/PROTOCOL.md": "2b9ef0e62826beb92eb01eae6cceaf7c93259242e7d29fc5af7a472d0051137f",
        "experiments/window_interactions/restoration_replica/run_replica.py": "17c454b36705c939f02650ce9f762e78038eb97284c6e2dac1c6557c89c58564",
        "experiments/window_interactions/restoration_replica/design_replica.py": "45f04e63a0ccd96c4e02977cd79d359d1a89da924eb1c322af58eb1456166da5",
        "experiments/window_interactions/visual_access/routes.py": "52fbdf8af0226f9b66cd2a794802119c6390759442b2423b456b7977aeb4a8da",
        "experiments/window_interactions/prompt_read/experiment.py": "e1c3a695a1425d625363c699e451285cfe2ec6578c5411264aab3dbf531cf319",
        "experiments/measurement_validity/engine.py": "ee54ffbbd3fcaccc6d36b4be20337cf2df6621aec1fd0453ac14d59718c95277",
        "experiments/window_interactions/design.py": "06e680fb1ce0f99e1f7ff647a0f5a8f4d06690a04848e1de33f9d11e27575bf2",
        "third_party/information-horizon/llava/eval/m4c_evaluator.py": "aa1d450ac2717da6c41dd86cd5fdafb0b1f3fd49fbd7c4bb6482e857f4e479c2"
      }
    }
    experiments/group_interactions/analysis/README.md:31:with a pointwise exploratory 95% image-cluster bootstrap interval of
    experiments/group_interactions/analysis/README.md:64:The bootstrap is not used to report a misleading [0,0] population interval for
    experiments/group_interactions/analysis/README.md:131:4. Use 5,000 image-cluster bootstrap replicates, seed 20261116. The same image
    experiments/group_interactions/analysis/README.md:167:  --bootstrap 5000 --seed 20261116
    experiments/representation_groups/README.md:28:Draw two distinct anchors with Python Random seeded by `2026111601:question_id`.
    experiments/semantic_groups/README.md:27:  with seed `2026111603:word:question_id`, select two distinct quartets, without
    experiments/semantic_groups/README.md:108:No formal independence of quartets/conditions; bootstrap intervals exploratory,
    experiments/window_interactions/analyze.py:12:from design import LAYERS, SEED, candidates, contrasts, patches, retained
    experiments/window_interactions/analyze.py:86:    # One value per image before bootstrapping. The same resamples are used
    experiments/window_interactions/analyze.py:89:    weights = np.random.default_rng(SEED+1).multinomial(len(images),np.full(len(images),1/len(images)),size=10000)/len(images)
    39090,d62492cee124713e,fp32,"[0, 6, 120]",k0,Jersey,B,0.0,1.0,0.0,True
      "unique_images": 199,
      "overlap_textvqa20_question_ids": [],
    ✓ • 279ms

## Activity

    $ python3 - <<'PY'
        from pathlib import Path
        import subprocess
        for p in Path('experiments').rglob('SHA256SUMS'):
         q=subprocess.run(['sha256sum','--check','--quiet','SHA256SUMS'],cwd=p.parent,capture_output=True,text=True)
         print(str(p.parent),q.returncode,(q.stdout+q.stderr)[:180])
        PY
    experiments/textvqa20/results/2026-11-13 0
    experiments/textvqa200/results/2026-11-15 0
    experiments/group_interactions/analysis 0
    experiments/representation_groups 0
    experiments/representation_groups_ocr 0
    experiments/semantic_groups 0
    experiments/measurement_validity/probe_results 0
    experiments/measurement_validity/calibration_results 0
    experiments/measurement_confirmation/probe_results 0
    experiments/measurement_confirmation/results200 0
    experiments/measurement_confirmation/ablations_results 0
    experiments/measurement_confirmation/robustness_results 0
    experiments/joint_coding 1 README.md: FAILED
    STATUS.md: FAILED
    compare_numerics.py: FAILED
    sha256sum: WARNING: 3 computed checksums did NOT match
    
    experiments/joint_coding/probe_results 0
    experiments/joint_coding/results 0
    experiments/joint_coding/case_followup 1 STATUS.md: FAILED
    sha256sum: WARNING: 1 computed checksum did NOT match
    
    experiments/joint_coding/case_followup/original_analysis 0
    experiments/joint_coding/case_followup/results 0
    experiments/contextual_removal/results 0
    experiments/textvqa400/results/2026-11-18 0
    ✓ • 9.42s

## Activity

    $ rg '39090.*\[59, 66, 123\]' experiments/window_interactions/restoration_replica/results/contrasts.csv; cat artifacts/measurement-confirmation/preparation.json 2>/dev/null | head; cat experiments/measurement_confirmation/ROBUSTNESS_PROTOCOL.md | head -20; cat experiments/window_interactions/first_block/PROTOCOL.md | head -10
    39090,d62492cee124713e,fp32,"[59, 66, 123]",k0,Jersey,B,0.0,1.0,0.0,True
    39090,d62492cee124713e,fp32,"[59, 66, 123]",ordinary,B,B,1.0,1.0,1.0,False
    39090,d62492cee124713e,fp32,"[59, 66, 123]",prompt_blocked,Jersey,B,0.0,1.0,0.0,True
    39090,d62492cee124713e,fp16,"[59, 66, 123]",k0,Jersey,B,0.0,1.0,0.0,True
    39090,d62492cee124713e,fp16,"[59, 66, 123]",ordinary,B,B,1.0,1.0,1.0,False
    39090,d62492cee124713e,fp16,"[59, 66, 123]",prompt_blocked,Jersey,B,0.0,1.0,0.0,True
    # Post-confirmation robustness and attribution checks
    
    Frozen before new precision outcomes, 17 November 2026. This follows the completed
    prespecified 200-image comparison; it does not change its endpoint or sample.
    
    ## Numerical robustness
    
    Select 20 question IDs with `random.Random(2026111705).sample(sorted(ids),20)`.
    The selection uses IDs only, without conditioning on measured utility, margins
    or correctness. Separately include all 13 images where the original boundary-0
    weighted-versus-first selection changes the score. The diagnostic selection is
    outcome-dependent and must be reported separately. The sets happen to be disjoint:
    33 images total. No pooled estimate is an unbiased numerical stability estimate.
    
    Reuse original prompts/OCR, images, references, variants, six quartet IDs, greedy
    128-token/EOS policy, original RoPE positions, model revisions and intervention.
    Run boundaries 0 (primary diagnostic) and 24 (late-depth control), measuring empty,
    full and all six complete quartets; no need to repeat all singleton/triple subsets.
    There are at most 528 conditions per profile. All variants are measured on every
    condition, including EOS. Compare:
    # Le combinazioni minime dopo il primo blocco
    
    Seguiamo tutti i sottoinsiemi di cardinalità minima che migliorano lo score TextVQA al layer 0 in entrambi i profili numerici, nelle sette immagini con un minimo di almeno tre finestre. Congeliamo le identità usando soltanto i risultati al layer 0. Un’immagine offre dodici combinazioni e pesa quanto ogni altra immagine nelle medie. [Selezione](selection.json)
    
    Per ogni combinazione S misuriamo la stessa S, tutti i suoi sottoinsiemi (incluso il vuoto) e il controllo a 576 token. Usiamo OCR, modello e generazione originali. Interveniamo all’ingresso del blocco 0 o subito dopo il primo blocco. Ogni profilo (FP16 FlashAttention 2, FP32 eager) valuta tutte le condizioni. Al layer 1 il controllo vuoto ha già avuto accesso all’immagine attraverso il primo blocco.
    
    L’esito principale è il numero di immagini in cui almeno una **stessa combinazione** mantiene la complementarietà in entrambe le precisioni al layer 1. Richiediamo che migliori lo score sul vuoto dello stesso layer e che nessun suo sottoinsieme proprio lo migliori. Riportiamo anche i conteggi su tutte le combinazioni, la sopravvivenza in ciascun profilo e i casi in cui basta un sottoinsieme più piccolo. Il vantaggio sul vuoto e sulla migliore parte, lo score assoluto, la massa pesata delle varianti e lo score del vuoto aiutano a distinguere perdita del guadagno incrementale e miglioramento del controllo. Registriamo il soffitto quando lo score del vuoto è 1. Arrotondiamo lo score ufficiale a dieci decimali per confrontare i valori discreti.
    
    Ripetiamo i controlli già disponibili ai layer 0 e 1 e manteniamo visibili le divergenze. La selezione è condizionata su un miglioramento al layer 0. Un calo su questi casi può riflettere anche questa selezione. Per attribuirlo a uno specifico percorso dal visivo al testo serve un intervento su quel percorso.
    
    ✓ • 25ms

## Activity

    Searched the web

## Activity

    $ ls -la; du -h --max-depth=2 | sort -hr | head -120; rg --files -g 'AGENTS.md' -g '*.pdf' -g 'README*' | head -160
    total 420
    drwxr-xr-x 10 274228 utenti cluster hpc (ada)-(9393) 12288 Nov 21 10:45 .
    drwxr-xr-x  3 274228 utenti cluster hpc (ada)-(9393)  4096 Nov 13 15:29 ..
    dr-xr-xr-x  2 274228 utenti cluster hpc (ada)-(9393)    40 Nov 21 15:42 .agents
    dr-xr-xr-x  2 274228 utenti cluster hpc (ada)-(9393)    40 Nov 21 15:42 .aws
    dr-xr-xr-x  2 274228 utenti cluster hpc (ada)-(9393)    40 Nov 21 15:42 .codex
    drwxr-xr-x  7 274228 utenti cluster hpc (ada)-(9393)  4096 Nov 21 10:55 .git
    -rw-r--r--  1 274228 utenti cluster hpc (ada)-(9393)    74 Nov 21 09:11 .gitignore
    drwxr-xr-x  6 274228 utenti cluster hpc (ada)-(9393)  4096 Nov 13 15:39 .venv
    -rw-r--r--  1 274228 utenti cluster hpc (ada)-(9393) 15398 Nov 21 10:55 EXPERIMENTS_SUMMARY.md
    -rw-r--r--  1 274228 utenti cluster hpc (ada)-(9393)  5419 Nov 16 15:20 PROJECT_REVIEW_2026-11-16.json
    -rw-r--r--  1 274228 utenti cluster hpc (ada)-(9393) 23810 Nov 16 15:20 PROJECT_REVIEW_2026-11-16.md
    -rw-r--r--  1 274228 utenti cluster hpc (ada)-(9393)  5280 Nov 21 09:11 README.md
    -rw-r--r--  1 274228 utenti cluster hpc (ada)-(9393) 17791 Nov 15 16:16 RESEARCH_PLAN.md
    -rw-r--r--  1 274228 utenti cluster hpc (ada)-(9393)  2091 Nov 13 15:44 UPSTREAM.md
    drwxr-xr-x 46 274228 utenti cluster hpc (ada)-(9393) 12288 Nov 21 09:33 artifacts
    drwxr-xr-x 16 274228 utenti cluster hpc (ada)-(9393)  4096 Nov 21 09:11 experiments
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 00:53 pruken-access.o561138
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 01:01 pruken-access100.o561173
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)  1561 Nov 21 00:22 pruken-b01-cpu.o560941
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 13 15:46 pruken-baseline.o514037
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 00:17 pruken-block01.o560938
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 17 22:59 pruken-cases4.o543173
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 16 23:43 pruken-confirm200.o538449
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 18 11:35 pruken-context20.o550028
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 18 11:44 pruken-context20.o550401
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 18 11:48 pruken-context20.o550415
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 18 12:57 pruken-context20.o550693
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)     0 Nov 14 18:08 pruken-gpu-diag.o524520
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)     0 Nov 14 17:53 pruken-gpu-probe.o524228
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)     0 Nov 14 17:54 pruken-gpu-probe.o524233
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)     0 Nov 14 17:54 pruken-gpu-probe.o524245
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)     0 Nov 14 17:56 pruken-gpu-probe.o524257
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 15 17:23 pruken-group-probe.o530822
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 15 17:25 pruken-group200.o530826
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 17 15:31 pruken-joint20.o541535
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)  2941 Nov 17 13:03 pruken-jointgate.o540417
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 17 13:01 pruken-jointprobe.o540406
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 15 19:23 pruken-ocr-probe.o531006
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 15 19:25 pruken-ocr200.o531007
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 15 16:29 pruken-pair-probe.o530750
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 15 16:34 pruken-pair200.o530759
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 14 18:02 pruken-pilot200.o524306
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 15 00:17 pruken-pilot200.o524559
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)     0 Nov 13 15:37 pruken-probe.o513964
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 00:45 pruken-read-cpu.o561086
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 00:36 pruken-read.o561069
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 00:38 pruken-read.o561085
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 09:35 pruken-replica.o563549
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 09:35 pruken-replica.o563550
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 09:49 pruken-replica.o563551
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 09:52 pruken-replica.o563552
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 10:00 pruken-replica.o563553
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 10:05 pruken-replica.o563554
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 10:17 pruken-replica.o563555
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 10:22 pruken-replica.o563556
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 15 18:39 pruken-repr-probe.o530919
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 15 18:40 pruken-repr200.o530920
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 10:44 pruken-restats.o563557
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 21 09:22 pruken-restore.o563522
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)    92 Nov 17 10:47 pruken-robust33.o539977
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 17 10:48 pruken-robust33.o539987
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 17 10:48 pruken-robust33.o539989
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 16 12:14 pruken-sem-probe.o533584
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 16 12:15 pruken-sem200.o533941
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)     0 Nov 20 23:12 pruken-sets-cpu.o558980
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 16 16:11 pruken-valid-probe.o535821
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 16 16:14 pruken-valid-probe.o535843
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 16 17:18 pruken-valid40.o536201
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 16 23:37 pruken-varprobe.o538444
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 13:13 pruken-win-00.o554731
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 13:25 pruken-win-01.o554732
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 13:37 pruken-win-02.o554733
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 13:46 pruken-win-03.o554734
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 13:58 pruken-win-04.o554735
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 14:08 pruken-win-05.o554736
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 14:19 pruken-win-06.o554737
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 14:29 pruken-win-07.o554738
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 14:42 pruken-win-08.o554739
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 14:54 pruken-win-09.o554740
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 15:09 pruken-win-10.o554741
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 15:19 pruken-win-11.o554742
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 15:32 pruken-win-12.o554743
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 15:43 pruken-win-13.o554744
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 15:53 pruken-win-14.o554745
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 16:04 pruken-win-15.o554746
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 16:16 pruken-win-16.o554747
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 16:27 pruken-win-17.o554748
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 16:40 pruken-win-18.o554749
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 16:51 pruken-win-19.o554750
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 17:06 pruken-win-cpu.o554751
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 19 12:43 pruken-windows.o554555
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 20 22:22 pruken-winsets.o558976
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 20 22:38 pruken-winsets.o558977
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 20 22:55 pruken-winsets.o558978
    -rw-------  1 274228 utenti cluster hpc (ada)-(9393)   351 Nov 20 23:03 pruken-winsets.o558979
    drwxr-xr-x  3 274228 utenti cluster hpc (ada)-(9393)  4096 Nov 13 15:31 third_party
    28G    .
    23G    ./artifacts
    15G    ./artifacts/models
    5.3G    ./.venv/lib
    5.3G    ./.venv
    205M    ./artifacts/analysis-env
    192M    ./artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it
    183M    ./artifacts/measurement-confirmation
    182M    ./artifacts/semantic-groups-explore-533941.hpc3-head1.unitn.it
    177M    ./artifacts/window-study
    121M    ./artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it
    114M    ./artifacts/representation-groups-ocr-explore-531007.hpc3-head1.unitn.it
    100M    ./artifacts/representation-groups-explore-530920.hpc3-head1.unitn.it
    58M    ./artifacts/textvqa200
    56M    ./artifacts/contextual-removal-550693.hpc3-head1.unitn.it
    54M    ./artifacts/interactions-explore-530759.hpc3-head1.unitn.it
    53M    ./artifacts/joint-coding-main-541535.hpc3-head1.unitn.it
    48M    ./experiments
    45M    ./.git/objects
    45M    ./.git
    39M    ./artifacts/window-restoration-replica
    34M    ./artifacts/measurement-validity-calibration-536201.hpc3-head1.unitn.it
    28M    ./artifacts/window-subsets
    22M    ./experiments/measurement_confirmation
    14M    ./third_party/information-horizon
    14M    ./third_party
    11M    ./artifacts/contextual-removal-550415.hpc3-head1.unitn.it
    9.9M    ./artifacts/measurement-confirmation-probe-538444.hpc3-head1.unitn.it
    8.4M    ./artifacts/measurement-robustness-539989.hpc3-head1.unitn.it
    7.9M    ./artifacts/pilot200-524559.hpc3-head1.unitn.it
    6.6M    ./experiments/joint_coding
    5.5M    ./experiments/textvqa200
    5.2M    ./artifacts/joint-cases-543173.hpc3-head1.unitn.it
    3.8M    ./artifacts/images
    3.7M    ./experiments/measurement_validity
    2.7M    ./artifacts/representation-groups-ocr-probe-531006.hpc3-head1.unitn.it
    2.2M    ./experiments/semantic_groups
    2.2M    ./artifacts/window-first-block
    2.2M    ./artifacts/visual-access-confirmation
    2.2M    ./artifacts/semantic-groups-probe-533584.hpc3-head1.unitn.it
    2.0M    ./artifacts/joint-coding-probe-540406.hpc3-head1.unitn.it
    1.8M    ./artifacts/measurement-validity-probe-535843.hpc3-head1.unitn.it
    1.7M    ./artifacts/window-prompt-read
    1.7M    ./artifacts/measurement-robustness-539987.hpc3-head1.unitn.it
    1.6M    ./experiments/group_interactions
    1.3M    ./experiments/window_interactions
    1.2M    ./experiments/textvqa400
    1.2M    ./.venv/bin
    1.1M    ./artifacts/representation-groups-probe-530919.hpc3-head1.unitn.it
    912K    ./experiments/contextual_removal
    876K    ./artifacts/window-restoration
    840K    ./experiments/representation_groups_ocr
    800K    ./experiments/representation_groups
    780K    ./artifacts/groups-noocr-probe-530822.hpc3-head1.unitn.it
    732K    ./artifacts/interactions-probe-530750.hpc3-head1.unitn.it
    616K    ./experiments/textvqa20
    600K    ./experiments/token_interactions
    516K    ./artifacts/run-514037.hpc3-head1.unitn.it
    472K    ./artifacts/measurement-validity-probe-535821.hpc3-head1.unitn.it
    188K    ./experiments/visual_access_confirmation
    172K    ./artifacts/window-visual-access
    144K    ./artifacts/pilot200-524306.hpc3-head1.unitn.it
    116K    ./artifacts/contextual-removal-550401.hpc3-head1.unitn.it
    116K    ./artifacts/contextual-removal-550028.hpc3-head1.unitn.it
    68K    ./.git/hooks
    64K    ./artifacts/matplotlib-cache
    44K    ./.git/logs
    36K    ./artifacts/gpu-probes
    20K    ./.venv/share
    20K    ./.git/refs
    12K    ./artifacts/joint-coding-submit-540417.hpc3-head1.unitn.it
    8.0K    ./artifacts/hf-cache
    8.0K    ./.venv/include
    8.0K    ./.git/info
    0    ./.codex
    0    ./.aws
    0    ./.agents
    third_party/information-horizon/README.md
    experiments/textvqa20/README.md
    experiments/textvqa20/results/2026-11-13/README.md
    experiments/textvqa200/README.md
    experiments/textvqa200/results/2026-11-15/README.md
    experiments/token_interactions/README.md
    experiments/group_interactions/README.md
    experiments/group_interactions/analysis/size_depth.pdf
    experiments/group_interactions/analysis/distribution_sensitivity.pdf
    experiments/group_interactions/analysis/README.md
    experiments/representation_groups/README.md
    experiments/representation_groups_ocr/README.md
    experiments/semantic_groups/README.md
    experiments/measurement_validity/README.md
    experiments/measurement_validity/calibration_results/depth_profiles.pdf
    experiments/measurement_confirmation/README.md
    experiments/measurement_confirmation/results200/oracle_comparison.pdf
    experiments/joint_coding/README.md
    experiments/joint_coding/case_followup/README.md
    experiments/contextual_removal/README.md
    experiments/window_interactions/results/primary_horizon.pdf
    experiments/window_interactions/results/size_depth.pdf
    experiments/textvqa400/README.md
    experiments/textvqa400/results/2026-11-18/README.md
    README.md
    ✓ • 3m 53s

## Assistant

## 1. Sintesi in 5 righe

1. **Paper.** Su LLaVA-1.5-7B, il contributo residuo dei singoli token visivi diminuisce con la profondità. Gli autori collocano l’orizzonte intorno al layer 16 su MME e al 24 su TextVQA. [Wang et al., §4.1, Fig. 8](https://arxiv.org/html/2512.07580v2#S4.SS1)
2. **Progetto.** Su 200 immagini TextVQA, a parità di quattro patch conservate, scegliere il gruppo usando le risposte accettate porta lo score dal **41,10% al 46,95%** rispetto alla scelta basata sul primo token. Il guadagno appaiato è **+5,85 punti**, IC 95% **[+2,85, +9,30]**. Entrambi i selettori usano le annotazioni. [Conferma sulla metrica, confronto primario](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md>)
3. **Progetto.** Su altre 200 immagini, otto finestre migliorano la risposta senza che alcuna finestra singola la migliori in **14/200 immagini** al layer 0. L’interazione media positiva delle coppie scende da **0,540 a 0,107 punti di massa** dopo un blocco. Il criterio prespecificato lascia **irrisolto** l’orizzonte delle interazioni. [Studio sulle finestre](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md>)
4. **Progetto.** Bloccare nel primo blocco la lettura visiva del prompt penalizza la massa delle risposte accettate più che bloccare la lettura della risposta. Sullo score generato il contrasto è incerto. In una distinta replica prospettica, il blocco del prompt ripristina la necessità dello stesso gruppo di finestre in **1/100 immagini**. [Replica dei percorsi](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/results/RESULTS.md>) · [Replica della minimalità](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/RESULTS.md>)
5. **Deduzione per l’orale.** La tesi più difendibile è che **l’utilità attribuita a un gruppo di token dipende sia da come si misura la risposta sia da quanta informazione visiva il testo ha già potuto leggere**. I dati sostengono questa tesi diagnostica su LLaVA e TextVQA. Restano aperte la profondità di una transizione distinta e l’utilità per un algoritmo di pruning in produzione. [Protocollo delle finestre](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md>) · [Protocollo sui percorsi](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/PROTOCOL.md>)

## 2. Premesse e domande di ricerca

**Il problema del paper.** Quando il pruning casuale raggiunge i selettori progettati, una spiegazione è che scegliere *quale* token conservare conti sempre meno. Gli autori misurano l’utilità di un token al layer \(K\) confrontando la probabilità del primo token della risposta di riferimento con quel solo token visivo conservato e con tutti i token visivi rimossi. Gli stati testuali fino a \(K\) sono già stati calcolati. Il paper distingue quindi profondità, compito e modello. Esamina anche una metrica di sequenza e un contributo marginale nel contesto completo. [Paper, §3.2, Eq. 6, Fig. 4](https://arxiv.org/html/2512.07580v2#S3.SS2) · [§4.2, Fig. 9](https://arxiv.org/html/2512.07580v2#S4.SS2) · [Appendice 12, Figg. 13–14](https://arxiv.org/html/2512.07580v2#S12)

**L’estensione del progetto.** Se due regioni servono insieme a leggere una risposta, conservarle una per volta può sottostimarne l’utilità. C’è però una seconda difficoltà. Anche quando il gruppo cambia molto la probabilità del riferimento, il modello potrebbe continuare a generare una risposta sbagliata. E al layer 1 il controllo «vuoto» ha già elaborato l’immagine per un blocco. Da qui discendono quattro domande, nell’ordine in cui le presenterei. [Protocollo dei quartetti](</home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/PROTOCOL.md>) · [Protocollo del primo blocco](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/first_block/PROTOCOL.md>)

| Domanda | Confronto che può rispondere |
|---|---|
| **D1. Quale misura individua il gruppo che fa rispondere meglio il modello?** | Stessa immagine, stessi sei quartetti e stesse risposte generate. Cambia soltanto il criterio che sceglie il quartetto. L’esito è il credito ufficiale della risposta scelta. [Protocollo](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/PROTOCOL.md>) |
| **D2. Il guadagno congiunto delle regioni supera la somma dei guadagni individuali? Scompare prima dell’utilità dei singoli?** | Stessi gruppi casuali a più profondità, vuoto e singoli misurati a ciascuna profondità. La transizione richiede bande simultanee e una soglia fissata prima dell’analisi. [Protocollo](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md>) |
| **D3. Chi sfrutta l’immagine nel primo blocco quando i token visivi vengono poi rimossi?** | Bloccare separatamente l’accesso alle chiavi visive delle query del prompt e delle query dei token della risposta. Misurare probabilità e generazione. [Protocollo](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/PROTOCOL.md>) |
| **D4. Quanto spesso la lettura precoce cambia quali gruppi sono necessari?** | Seguire gli stessi ID di finestra e tutti i loro sottoinsiemi, con lettura ordinaria o bloccata. Contare le immagini arruolate prima di conoscerne l’esito. [Protocollo](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/PROTOCOL.md>) |

**Tre quantità da tenere distinte all’esame.** Il *guadagno* è \(F(S)-F(\varnothing)\). Per due finestre, l’*interazione* è \(J=F(AB)-F(A)-F(B)+F(\varnothing)\). La *minimalità* riguarda invece la risposta greedy: il gruppo migliora lo score del vuoto e nessun sottoinsieme proprio lo migliora. Un gruppo può essere utile senza essere superadditivo. Inoltre, per dimostrare che servono almeno tre finestre occorre verificare anche le coppie. [Definizioni e contrasti](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md>) · [Ricerca esaustiva dei minimi](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/minimal_subsets/PROTOCOL.md>)

## 3. Tabella degli esperimenti

**Chiave di lettura.** Mantengo gli ID 1–25 del riepilogo della repository e aggiungo **2b**, la baseline `textvqa400`, che ha una run e risposte archiviate proprie. Tutte le righe riguardano **LLaVA-1.5-7B su TextVQA validation**. Le righe 3–9 riusano le 200 domande su 199 immagini del pilot. Salvo indicazione diversa, l’OCR ufficiale è nel prompt. `K` indica l’ingresso del blocco, quindi `K0` precede l’intero decoder. `K5` nella tabella indica per brevità **le cinque profondità 0, 8, 16, 24, 28**. Una finestra è un quadrato di 2×2 patch. I risultati in punti percentuali, **pp**, si riferiscono alla metrica indicata nella stessa riga. [Inventario originario](</home/jacopo.grassi/advCV/PruKen/EXPERIMENTS_SUMMARY.md>) · [Baseline 400](</home/jacopo.grassi/advCV/PruKen/experiments/textvqa400/README.md>) · [Geometria delle finestre](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/design.py>)

Le categorie sono **deduzioni editoriali** rispetto alle quattro domande sopra. «Di supporto» significa slide di riserva. Conto separatamente le rianalisi e indico quando aggiungono zero inferenze. Una run con più layer, due gruppi casuali per immagine o due precisioni rimane una sola coorte.

| ID | Obiettivo | Setup chiave | Metrica | Risultato con fonte | Categoria | Motivazione |
|---|---|---|---|---|---|---|
| 1 | Verificare la pipeline | Prime 20 domande, full e DivPrune+Random, semi 0/1/2, 4 run, job 514037 | Score, tempi, memoria | Full 41,0%. Pruning 51,5/46,5/46,5%. Verificati 576 → 284 → 38 token. [Run](</home/jacopo.grassi/advCV/PruKen/experiments/textvqa20/RESULTS.md>) | Rimovibile | Valida l’esecuzione. L’ordinamento si inverte sul campione casuale più ampio. |
| 2 | Isolare il costo della seconda rimozione | 200 domande, seed campione 20261114. Full, DivPrune 284, stessi 284 → 38 a K20 con semi 0/1/2. Cinque run, job 524559 | Score appaiato, latenza, picco di memoria | 56,10%, 53,25%, 51,42% medio. Secondo stadio **−1,83 pp**. Full 134,34 ms/domanda, ibrido 132,89–134,48. [Run e confronti per domanda](</home/jacopo.grassi/advCV/PruKen/experiments/textvqa200/RESULTS.md>) | Di supporto | Ottimo controllo del secondo stadio. Per confrontare metodi a pari budget manca il DivPrune da circa 192 token. |
| 2b | Ampliare la baseline e verificare la ripetibilità | 400 domande, 393 immagini, campione annidato, stesso seed, una run full 551315 | Score, risposte identiche, ID generati | 57,08%, 204 risposte a credito pieno. **200/200** risposte condivise identiche. Per 3 dei 204 esempi a credito pieno la ritokenizzazione cambia gli ID. [Evidenza della run](</home/jacopo.grassi/advCV/PruKen/experiments/textvqa400/results/2026-11-18/README.md>) · [Manifest](</home/jacopo.grassi/advCV/PruKen/experiments/textvqa400/subset.json>) | Di supporto | Documenta la ripetibilità della baseline e un problema concreto dei riferimenti. Il campione include il pilot. |
| 3 | Trovare coppie di patch deboli da sole | 16 coppie/domanda, metà adiacenti e metà separate, K5, vuoto e singoli, una run 530759 | Probabilità primo token, \(J\) | **0/16.000** osservazioni coppia/layer superano insieme le soglie. A K0 il massimo \(J\) è +11,28 pp con singoli già utili. [Risultati e soglie](</home/jacopo.grassi/advCV/PruKen/experiments/token_interactions/RESULTS.md>) | Rimovibile | Risponde per coppie campionate e soglie specifiche. La domanda d’esame è coperta meglio con risposte generate e finestre. |
| 4 | Cercare interazioni a quattro patch | Senza OCR, 8 quartetti locali/dispersi per domanda, tutti i 16 sottoinsiemi, K5, una run 530826 | Primo token, eccesso sulla somma, termine di quarto ordine | **0/8.000** eventi a soglia. Nel caso 39315 il gruppo guadagna 12,36 pp, i singoli sommano 4,59 pp. [Risultati](</home/jacopo.grassi/advCV/PruKen/experiments/group_interactions/RESULTS.md>) | Rimovibile | L’esempio estremo fallisce il criterio prefissato. Rispetto alla riga 3 cambiano insieme OCR e geometria. |
| 5 | Separare dimensione ed eccesso additivo | Rianalisi CPU di 4, tutti i singoli, coppie, triple e quartetti, uguale peso per immagine | Guadagno ed eccesso sul primo token | A K0 **0,44 → 0,83 → 1,22 → 1,57 pp**. Eccesso del quartetto −0,18, IC 95% [−0,43, +0,03]. [Analisi per dimensione](</home/jacopo.grassi/advCV/PruKen/experiments/group_interactions/analysis/README.md>) | Di supporto | Illustra perché una curva crescente con il numero di patch, da sola, non dimostra complementarietà. |
| 6 | Verificare il vantaggio della diversità | Senza OCR, 2 quartetti per ciascuno di 4 criteri, uniformi/locali/simili/diversi, K5, run 530920 | Guadagno primo token, eccesso | A K0 diversi 4,63 pp, uniformi 1,58. Differenza +3,05 [1,54, 4,91]. Eccesso dei diversi −1,55 pp. [Risultati](</home/jacopo.grassi/advCV/PruKen/experiments/representation_groups/RESULTS.md>) | Di supporto | Buon esempio di selezione utile con contributi individuali già elevati. |
| 7 | Isolare l’effetto dell’OCR sul confronto di 6 | Identici ID, quartetti e layer, si aggiunge l’OCR, una run 531007 | Stesse metriche di 6 | A K0 diversi 4,29 pp, uniformi 1,38. I quattro IC esplorativi delle differenze con/senza OCR includono zero a K0. [Confronti appaiati](</home/jacopo.grassi/advCV/PruKen/experiments/representation_groups_ocr/RESULTS.md>) | Di supporto | Controllo OCR equo per questo particolare esperimento. Non misura la dipendenza dall’OCR delle repliche successive. |
| 8 | Selezionare per domanda o parola OCR | Attenzione alla domanda, attenzione+diversità, stessa parola e controlli. K5, 89 immagini eleggibili per parola, run 533941 | Primo token ed eventi a soglia | A K0 attenzione 5,79 pp contro 1,38 casuale. Stessa parola 1,64 contro 1,54 sul campione appaiato. I due eventi positivi vengono entrambi dalla domanda 38048. [Risultati](</home/jacopo.grassi/advCV/PruKen/experiments/semantic_groups/RESULTS.md>) | Problematico | Escludere come prova di localizzazione semantica. La selezione usa attenzione da un blocco successivo a K0 e il target dei due eventi è il marcatore `▁`. |
| 9 | Individuare cosa misurava 8 | Audit dei riferimenti e dei centri delle patch di 8, senza nuova inferenza | Frequenze di marcatore e padding | **41/200** riferimenti iniziano con `▁`. Centri nel padding **50,4%** con attenzione, **24,5%** con campionamento uniforme. [Audit geometrico](</home/jacopo.grassi/advCV/PruKen/experiments/semantic_groups/RESULTS.md>) · [Audit dei target](</home/jacopo.grassi/advCV/PruKen/experiments/semantic_groups/tokenization_audit.json>) | Di supporto | Spiega un rischio concreto della metrica. Una patch nel padding può comunque contenere informazione contestualizzata da CLIP. |
| 10 | Calibrare probabilità e generazione | 40 immagini esplorate, 20 per strato di token iniziale, più il caso 38048 separato. Sei quartetti, K5, run 536201 | Primo token, verosimiglianza di sequenza, score greedy | Nello strato `▁`, a K0 l’attenzione guadagna **28,46 pp** sul primo token e **0,00 pp di score**, IC dello score [−20, +20]. Nel caso 38048 entrambi i quartetti generano risposte a zero. [Calibrazione](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_validity/RESULTS.md>) | Di supporto | Motiva D1. La stratificazione intenzionale e l’intervallo largo impediscono una stima di prevalenza. |
| **11** | **Validare quale criterio sceglie il quartetto migliore** | 200 immagini distinte, sei quartetti fissi per immagine, due per criterio, tutti da quattro patch. K0 primario, K5 misurati, run FP16 538449 | **Score TextVQA della risposta del quartetto scelto** | **46,95% contro 41,10%, +5,85 pp [2,85, 9,30]**. Migliori/pari/peggiori **13/187/0**. Full 64,05%, vuoto 31,45%. [Risultati](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md>) · [Scelte per immagine](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/results200/oracle_selections.jsonl>) | **Essenziale** | Togliendolo cade D1 come confronto prospettico sulla risposta generata. |
| 12 | Identificare il ruolo di sequenza, EOS, grafia e pesi | Rianalisi post hoc di 11, stessi output, zero nuove inferenze | Score del quartetto scelto | Primo token 41,10%, sequenza canonica 43,95%, con EOS 44,95%, con iniziale maiuscola 46,80%, tutte le forme pesate 46,95%. Tutte le forme senza pesi 45,90%. [Ablation e IC](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/ABLATIONS.md>) | Di supporto | Mostra quanto contino terminazione e grafia. Gli incrementi dipendono dall’ordine di introduzione dei componenti. |
| 13 | Verificare la sensibilità numerica di 11 | K0/K24, 20 immagini scelte per ID e separatamente i 13 miglioramenti. FP16 FlashAttention, FP16 eager, FP32 eager, job 539989 | Ranking e score generato | Sulle 20 nessuna differenza di score tra selettori nei tre profili. Dei 13 guadagni, **12** persistono in FP32 e uno diventa pari. [Studio numerico](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/STUDY_SUMMARY.md>) | Di supporto | Verifica la stabilità di casi concreti. I 13 sono selezionati sull’esito e mancano i 200 completi in FP32. |
| 14 | Cercare complementarietà nella risposta | 20 immagini di 11 scelte per ID, 6 quartetti, 16 sottoinsiemi, K5. Run 541535, più controllo numerico su 4 immagini | Gruppo migliora lo score del vuoto, nessun singolo migliora | **8/120** quartetti a K0 su **4 immagini**. Nessun evento agli altri layer. Misure e audit completati, export CPU riparato dopo exit PBS 1. [Stato finale](</home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/STATUS.md>) | Di supporto | Stabilisce l’esistenza nel pilot a patch singole. Il campione era già esplorato. |
| 15 | Stabilire quali sottoinsiemi bastano nei casi di 14 | Rianalisi CPU dei sottoinsiemi registrati in FP16 | Dimensione minima per raggiungere lo score del quartetto | Per **6/8** quartetti basta una coppia, per **2/8** serve una tripla. [Analisi originale](</home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/case_followup/ORIGINAL_FINDINGS.md>) | Di supporto | Impedisce di attribuire ai quattro membri una necessità che i dati assegnano a un sottoinsieme. |
| 16 | Controllare i casi di 14–15 | Tutti i sei quartetti sulle quattro immagini positive, K0, 351 condizioni per profilo, FP16/FP32 eager, run 543173 | Persistenza dell’evento e del minimo | **8/8** eventi in FP16 eager, **7/8** in FP32. Per *Absinthe* serve ancora una tripla. [Esito finale](</home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/case_followup/STATUS.md>) | Di supporto | Conferma alcuni casi e individua un evento sensibile alla precisione. Le quattro immagini sono selezionate. |
| 17 | Trasferire la misura isolata alla rimozione in contesto | Stesse 20 immagini, 6 quartetti, contesti DivPrune 72/144, K0/K20, budget finali 68/140. Una run V100 FP16 eager 550693 | Score dopo rimozione e danno congiunto | Primario K20/144, **60,50% per entrambi**, media uniforme 59,33%. Scelte diverse su 14/20, score diversi fra i candidati su appena 1/20. A K0 danno congiunto su 3/20 e 2/20 nei due budget. [Risultati e audit](</home/jacopo.grassi/advCV/PruKen/experiments/contextual_removal/RESULTS.md>) | Problematico | Escludere come prova di equivalenza o validazione pratica. Il confronto primario ha pochissime immagini informative. |
| **18** | **Misurare interazione, dimensione e profondità su immagini nuove** | 200 immagini, due ordini casuali annidati da 2/4/8 finestre, K=0/1/2/4/8/16/20. Vuoto, full, singoli, controllo adiacente e contesto. 20 shard, 42.404 condizioni | Media di \(\max(J,0)\), guadagno, eccesso con segno e score | Da K0 a K1 **0,540 → 0,107 pp** di interazione positiva. A K0, con 2/4/8 finestre, eventi generati su **3/8/14 immagini su 200**. Con otto finestre il guadagno medio di massa è +11,13 pp e l’eccesso medio è **−3,91 pp**. [Risultati](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md>) · [Bande](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/results/simultaneous_band.csv>) | **Essenziale** | Togliendolo cadono la curva prospettica di D2, il suo criterio di orizzonte e il confronto delle dimensioni su una coorte non selezionata per esito. |
| 19 | Misurare la cardinalità minima dentro i gruppi di otto | 15 gruppi positivi di 18 su 14 immagini, tutti i 256 sottoinsiemi, K0, quattro shard, due profili | Minimo per migliorare il vuoto e minimo per eguagliare le otto finestre | Su **7 immagini** servono almeno tre finestre in entrambi i profili. Il minimo è 3 in quattro casi, 4 in due, 5 in uno. [Casi e definizioni](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/minimal_subsets/results/RESULTS.md>) | Di supporto | Prova esaustiva nei casi selezionati. Ottima riserva per la domanda «bastava una coppia?». |
| 20 | Seguire gli stessi minimi prima e dopo un blocco | 22 combinazioni da 19 su 7 immagini, tutti i sottoinsiemi a K0/K1, due profili | Minimalità e score del vuoto | **0/22** restano minime a K1. Tre migliorano ancora, ma migliora anche un sottoinsieme. Il vuoto raggiunge credito pieno su 3/7 immagini. [Risultati per domanda](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/first_block/results/RESULTS.md>) | Di supporto | Spiega perché occorre intervenire sul prompt. La selezione su un successo a K0 favorisce un calo osservato. |
| 21 | Testare se conta la lettura di quelle precise regioni | Stesse 7 immagini e 22 gruppi, maschera sulle finestre bersaglio, su controllo traslato o nessuna maschera, due profili | Minimalità e differenza di guadagno di massa | **0/22** ripristini. Bersaglio meno controllo **−0,057 pp** in FP32. [Risultati](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/prompt_read/results/RESULTS.md>) | Rimovibile | Delimita una spiegazione spaziale molto specifica su sette immagini. Per il ruolo generale del prompt risponde meglio 23. |
| 22 | Separare accesso visivo del prompt e della risposta | Stesse 7 immagini, rimozione di tutte le patch a K1, disegno fattoriale più rimozione fisica K0, due profili | Score, massa, sequenza | Bloccare il prompt porta lo score da **42,86% a 8,57%**. Bloccare solo la risposta conserva la sequenza ordinaria su **7/7**. [Risultati](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/visual_access/results/RESULTS.md>) | Di supporto | Motiva il fattoriale. Usare questi sette casi per stimare l’effetto medio sovrastimerebbe quanto osservato nella replica. |
| **23** | **Verificare i due percorsi senza selezione sull’esito** | 100 immagini prefissate, 5 condizioni/immagine, FP32 primario e FP16 di controllo, run 561173 | Due esiti coprimari, perdita da blocco del prompt meno perdita da blocco della risposta | **Massa +8,54 pp**, IC 97,5% [4,58, 13,01]. **Score +2,80 pp**, IC 97,5% [−5,70, 11,60]. Sullo score 11 favoriscono il prompt, 7 la risposta, 82 pareggiano. **Criterio congiunto non soddisfatto.** [Risultati](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/results/RESULTS.md>) | **Essenziale** | Togliendolo D3 dipende da sette casi selezionati e si perde la distinzione fra evidenza sulla massa e incertezza sul comportamento. |
| 24 | Tentare il ripristino dei minimi osservati | Stesse 22 combinazioni su 7 immagini, sottoinsiemi a K1, lettura del prompt ordinaria o globalmente bloccata nel primo blocco, due precisioni, run 563522 | Ripristino concorde degli stessi ID | **5/22** combinazioni su **2/7** immagini. Quattro ripristini appartengono alla stessa immagine. [Risultati e risposte](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/minimality_restoration/results/RESULTS.md>) | Di supporto | Fornisce esempi leggibili. Il denominatore è condizionato alla precedente scoperta di minimi. |
| **25** | **Stimare il ripristino su immagini arruolate prospetticamente** | 100 immagini disgiunte anche dalla baseline 400, due gruppi casuali di otto finestre per immagine, seme 2026112103, K0/K1, otto shard, FP32 e FP16 | Quota di immagini con lo stesso gruppo ≥3 minimo a K0, perso a K1 ordinario, ripristinato a K1 bloccato | **1/100**, IC Wilson 95% **[0,18%, 5,45%]**. Fra le 8 immagini con minimi comuni a K0, **1/8** [2,24%, 47,09%]. I 35 minimi K0 comuni danno un solo ripristino. [Risultati](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/RESULTS.md>) · [Esiti per immagine](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/images.csv>) | **Essenziale** | Togliendolo cade D4 come stima di frequenza sull’intera coorte. Il 2/7 del pilot risponde a una domanda diversa. |

**Run tecniche.** Le prove di cache, indici, precisione, allocazione GPU ed esportazione sono controlli delle rispettive righe, senza moltiplicare il numero delle repliche scientifiche. In particolare, il pilot delle finestre 554555 ha misurato dieci immagini e confrontato i profili su due. La massima discrepanza osservata fra interazioni appaiate è **0,303 pp**, entro la tolleranza prefissata di 0,5 pp. PBS ha restituito exit 1 durante l’export, poi recuperato dai tre profili auditati. Anche l’exp. 14 ha un export recuperato. Per l’exp. 17 i tentativi 550028 e 550401 si sono fermati ai controlli GPU e il probe 550415 a un controllo numerico. Il risultato scientifico in tabella viene dal successivo **550693**. La conferma da 500 immagini della metrica, invece, è stata cancellata in coda prima dell’inferenza: per l’exp. 11 il denominatore è 200. [Report del pilot finestre](</home/jacopo.grassi/advCV/PruKen/artifacts/window-study/pilot-554555.hpc3-head1.unitn.it/pilot-report.json>) · [Stato della run 541535](</home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/STATUS.md>) · [Log 550028](</home/jacopo.grassi/advCV/PruKen/artifacts/contextual-removal-550028.hpc3-head1.unitn.it/job.log>) · [Log 550401](</home/jacopo.grassi/advCV/PruKen/artifacts/contextual-removal-550401.hpc3-head1.unitn.it/job.log>) · [Log 550415](</home/jacopo.grassi/advCV/PruKen/artifacts/contextual-removal-550415.hpc3-head1.unitn.it/job.log>) · [Scelta del campione di conferma](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/submission.json>)

## 4. Collegamento tra conclusioni e prove

| Conclusione difendibile | Sostegno | Perché e dove fermarsi |
|---|---|---|
| **C1. A K0, fra sei quartetti, la massa delle varianti accettate sceglie risposte mediamente migliori del primo token canonico.** | **Forte**, exp. 11. Supporto 10, 12, 13. | Contrasto primario congelato, campione nuovo rispetto all’esplorazione, IC appaiato sopra zero. Il punteggio cambia soltanto in 13/200 immagini. In 153/200 tutti i candidati hanno lo stesso score. La conclusione riguarda la scelta diagnostica fra quei candidati, con accesso alle etichette. [Conferma](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md>) |
| **C2. A K0 esistono gruppi utili nella generazione anche quando i singoli falliscono. Un gruppo più grande può guadagnare di più pur rendendo meno della somma dei singoli.** | **Forte per l’esistenza**, **moderato per la frequenza**, exp. 18. Supporto 5, 14–16, 19. | Con otto finestre, 14/200 immagini presentano l’evento e il guadagno medio di score è +8,80 pp. Sulla scala della massa, l’eccesso medio rispetto alla somma è −3,91 pp, IC esplorativo [−6,77, −1,44]. Frequenza, segno e ordine dell’interazione dipendono dalla scala e dai gruppi campionati. [Studio per dimensione](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md>) |
| **C3. Già a K1 l’interazione positiva media delle coppie casuali è piccola secondo il margine scelto. La sua scomparsa anticipata rispetto al contributo dei singoli resta irrisolta.** | **Forte per l’esito del criterio prespecificato**, exp. 18. | Il limite superiore simultaneo di \(J_+\) è 1,104 pp a K0 e 0,671 pp a K1, poi rimane sotto 1 pp nei layer misurati. Manca però un layer iniziale con limite inferiore di \(J_+\) sopra 1 pp. A K1 anche il limite inferiore del guadagno dei singoli è sotto soglia. Dichiarare «orizzonte al layer 1» cambierebbe il criterio dopo aver visto i dati. [Bande simultanee, colonne `excess_lo/hi` e `single_lo/hi`](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/results/simultaneous_band.csv>) |
| **C4. Con rimozione totale a K1, la lettura del prompt nel primo blocco sostiene la massa delle risposte accettate. Il vantaggio comparativo sullo score resta incerto.** | **Forte per la massa**, **debole per la superiorità sullo score**, exp. 23. Supporto 20–22. | Fattoriale appaiato e controllo fisico. Il doppio blocco riproduce in FP32 tutte le 100 sequenze della rimozione fisica. L’intervallo dello score comprende sia un danno sia un beneficio apprezzabile. La commissione deve vedere entrambi i coprimari. [Risultati e controllo fisico](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/results/RESULTS.md>) |
| **C5. Bloccare il prompt può rendere nuovamente necessaria una precisa combinazione di finestre. Il rilevamento è raro con due gruppi casuali per immagine.** | **Forte per l’esistenza del caso**, **moderato per la frequenza con questo protocollo**, exp. 25. Supporto 19, 20, 24. | Nel caso prospettico **39090**, le finestre **59, 66, 123** danno `B` a credito pieno. A K0 il vuoto dà `Jersey` e ogni sottoinsieme ha score zero. A K1 ordinario anche il vuoto dà `B`. Bloccando la lettura del prompt, il vuoto torna a `Jersey` e servono di nuovo tutte e tre. Stesso esito in FP16 e FP32. Questo esempio rende concreto il significato del denominatore 1/100. [Contrasti, domanda 39090 e gruppo 59/66/123](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/contrasts.csv>) |

**Scaletta orale proposta, 8 minuti e 40 secondi.** Userei quattro esperimenti, un solo esempio di risposta e tre figure già disponibili o direttamente leggibili dai risultati.

| Tempo | Contenuto da dire o mostrare |
|---|---|
| 0:00–1:00 | **Domanda iniziale.** «Se una patch da sola cambia poco la risposta, possiamo eliminarla?» Mostrare i due passaggi *solo quella patch* e *vuoto* della Fig. 4. Introdurre il fatto che il vuoto a K1 ha già visto l’immagine. [Paper, Fig. 4](https://arxiv.org/html/2512.07580v2#S3) |
| 1:00–2:45 | **Prima misurare la cosa giusta.** Exp. 11, stessi sei quartetti, cambia solo il criterio. Mostrare 41,10%, 46,95% e l’intervallo della differenza. Pronunciare la parola *oracolo* e spiegare perché. [Figura delle selezioni](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/results200/oracle_comparison.pdf>) |
| 2:45–5:00 | **Poi misurare i gruppi.** Exp. 18. Spiegare \(J\) con due finestre, leggere K0 e K1 dalla banda, mostrare il risultato 14/200 per otto finestre. Chiudere la slide con «orizzonte irrisolto». [Figura primaria](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/results/primary_horizon.pdf>) · [Figura per dimensione](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/results/size_depth.pdf>) |
| 5:00–6:35 | **Intervenire sul percorso.** Exp. 23. Mostrare i due intervalli, massa e score, sulla stessa slide con le rispettive unità. Spiegare il mancato superamento del criterio congiunto. [Tabella dei coprimari](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/results/RESULTS.md>) |
| 6:35–8:10 | **Un caso e il suo denominatore.** Exp. 25. Usare `Jersey`/`B` per spiegare come cambia il vuoto. Accanto al caso scrivere **1/100**, con l’IC. [Risposte per gruppo](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/contrasts.csv>) |
| 8:10–8:40 | **Conclusione.** «Per attribuire utilità visiva bisogna specificare quale risposta misuriamo, quali altri token conserviamo e che cosa il testo ha già potuto leggere». Fermarsi qui. |

## 5. Difendibilità, domande previste e risposte

**«Avete riprodotto i numeri del paper?»** Solo parzialmente. Il confronto pertinente è la colonna TextVQA della Tabella 2, LLaVA-1.5-7B, blocco da **192 token medi per layer**. L’ibrido locale conserva una media effettiva di \((20×284+12×38)/32=191,75\). Il DivPrune locale conserva invece **284** token per tutti i layer. [Paper, Tab. 2](https://arxiv.org/html/2512.07580v2#S4.SS3) · [Appendice 7, Tab. 5](https://arxiv.org/html/2512.07580v2#S7) · [Trace e risultati locali](</home/jacopo.grassi/advCV/PruKen/experiments/textvqa200/RESULTS.md>)

| TextVQA | Paper | Repository | Scarto locale − paper |
|---|---:|---:|---|
| Full | 58,30% | 56,10% su 200 domande | **−2,20 pp**. Sulle 400 annidate lo scarto è **−1,22 pp**. |
| DivPrune+Random, budget medio ≈192 | 55,90% | 51,42% medio su 3 semi | **−4,48 pp**. Il calo rispetto al rispettivo full è −2,40 pp nel paper e −4,68 pp nel pilot. |
| DivPrune solo | 56,60% a budget 192 | 53,25% a budget 284 | Scarto aritmetico **−3,35 pp**, con budget diversi. Per lo stesso motivo il −0,70 pp fra metodi nel paper e il −1,83 pp locale stimano contrasti differenti. |

Questi scarti sono descrittivi. Il pilot è un sottocampione e manca una replica locale completa a pari budget. Anche il verso del confronto dipende dalla colonna del paper: su TextVQA, nel blocco da 192, DivPrune+Random è sotto DivPrune. La conclusione aggregata degli autori su più benchmark non implica un miglioramento in questa singola colonna. [Paper, Tab. 2](https://arxiv.org/html/2512.07580v2#S4.SS3) · [Baseline 400](</home/jacopo.grassi/advCV/PruKen/experiments/textvqa400/results/2026-11-18/README.md>)

**«Il vostro +5,85 confuta la Fig. 14?»** No. Gli autori riferiscono che il primo token supera la loro media delle probabilità dei token di riferimento lungo la generazione. L’exp. 11 cambia l’oggetto valutato: più risposte accettate, probabilità di sequenze terminate con EOS, pesi ufficiali e scelta tra sei quartetti. Lo scarto locale di +5,85 pp è misurato direttamente. Uno scarto numerico *rispetto alla Fig. 14* non è identificabile con questi output. L’audit del codice importato trova il percorso del primo token, ma lascia irrisolti dettagli del percorso di sequenza degli autori. [Paper, Appendice 12, Fig. 14](https://arxiv.org/html/2512.07580v2#S12) · [Audit dell’implementazione](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md>)

**«I confronti essenziali sono equi?»** Nell’exp. 11 sì per il ranking: stessi ID, prompt OCR, preprocessing, candidati, budget di quattro patch e risposte già generate. Calcolare le probabilità di più varianti richiede lavoro aggiuntivo. Nell’exp. 18 gli ID sono fissi attraverso i layer e i gruppi di dimensioni diverse sono annidati. Passare da 2 a 8 finestre quadruplica anche le patch, da 8 a 32: il guadagno assoluto incorpora questo aumento di budget. Negli exp. 23 e 25 si confrontano bracci appaiati sulla stessa immagine, con identici OCR e decoding; il costo totale di un algoritmo di selezione non è un endpoint di questi studi. [Setup e tempi dell’exp. 11](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md>) · [Disegno dell’exp. 18](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md>) · [Maschere dell’exp. 23](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/PROTOCOL.md>) · [Ricerca dell’exp. 25](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/PROTOCOL.md>)

**«Qual è l’unità indipendente? Avete stimato la varianza?»** L’unità delle quattro analisi principali è l’immagine. L’exp. 11 usa 10.000 bootstrap appaiati e un primario a K0. L’exp. 18 usa 10.000 ricampionamenti appaiati e una banda simultanea sulle due curve e sui sette layer. L’exp. 23 usa 20.000 bootstrap e IC individuali al 97,5% per i due coprimari. L’exp. 25 usa un IC Wilson sulla quota di immagini. Questi intervalli descrivono l’incertezza fra immagini per il disegno fissato. Restano scarsamente misurate la variabilità tra nuove estrazioni dei gruppi e quella tra checkpoint. FP16/FP32, shard e repliche bootstrap non moltiplicano le immagini disponibili. [Exp. 11](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md>) · [Exp. 18](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md>) · [Exp. 23](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/PROTOCOL.md>) · [Exp. 25](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/PROTOCOL.md>)

**«State usando le risposte vere per scegliere le patch?»** Sì, nell’exp. 11. Entrambi i selettori accedono alle annotazioni e quello pesato incorpora direttamente i crediti dell’evaluatore. È un disegno legittimo per chiedere quale misura rifletta meglio il compito, ma sarebbe leakage usare quel numero come prestazione di un selettore disponibile in inferenza. La massa copre un insieme finito di grafie deduplicate. Lo score ufficiale sulla risposta greedy resta l’esito comportamentale, e può pareggiare anche quando le probabilità cambiano molto. Nell’exp. 18 gli ordini delle finestre sono invece estratti senza consultare le risposte. [Costruzione delle varianti](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/prepare.py>) · [Campionamento delle finestre](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/design.py>)

**«Quanto sono nuove le coorti?»** Ho incrociato i manifest per `image_id` e `question_id`. Le tre porzioni da 200, 200 e 100 del manifest usato per gli exp. 11, 18 e 23 sono distinte fra loro. Con la baseline 400 condividono rispettivamente **9, 11 e 7 immagini**, e **6, 9 e 4 domande**. La baseline 400 è successiva alla conferma sulla metrica. La sovrapposizione documenta esposizione in una baseline e da sola non dimostra selezione sui risultati. Per l’exp. 23 esiste una sensibilità sulle 93 immagini residue: massa **+8,30 pp [4,17, 12,76]**, score **+0,97 pp [−7,63, 9,35]**. L’exp. 25 esclude esplicitamente anche la baseline 400. Tutte le coorti provengono comunque dallo stesso split validation. [Manifest campione 500](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/input500.json>) · [Manifest baseline 400](</home/jacopo.grassi/advCV/PruKen/experiments/textvqa400/subset.json>) · [Sensibilità sulle 93 immagini](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/results/RESULTS.md>) · [Coorte finale](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/cohort.json>)

**«Avete trovato dove sparisce l’informazione visiva?»** Si misura quanto serve *continuare a conservare* certe regioni dopo \(K\), dato ciò che il modello ha già elaborato. Le patch sono già contestualizzate dall’encoder visivo, l’OCR resta disponibile e gli stati testuali profondi hanno avuto accesso all’immagine. Inoltre il primo token della risposta è predetto dall’ultima posizione del prompt: bloccare le sole query dei token generati lascia intatto quel primo passo. Perciò gli exp. 23–25 identificano una dipendenza da un percorso preciso nel primo blocco. Estendere il risultato a tutto il decoder o a modelli privi di OCR richiede nuove misure. [Protocollo dei percorsi](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/visual_access/PROTOCOL.md>) · [Controlli di generazione e cache](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md>)

## 6. Esperimenti proposti

**Proposte, non risultati.** L’ordine in ciascun gruppo riflette il rapporto impatto/costo che assegnerei al prossimo esperimento. Gli esiti attesi sono ipotesi falsificabili.

### Per chiudere la ricerca

| Priorità e costo | Ipotesi e setup minimo | Metrica, esito atteso e conseguenza |
|---|---|---|
| **1 · Basso — Separare l’allineamento al compito dal riuso degli stessi giudizi umani** | Sui dati dell’exp. 11 dividere ripetutamente, con regola congelata, le dieci annotazioni in due metà. Costruire **entrambi** i selettori sulla prima metà e valutare le generazioni con il consenso della seconda. Usare gli output salvati per le varianti già disponibili, dichiarare la copertura e adattare esplicitamente il calcolo del credito a cinque giudizi. [Varianti e annotazioni di partenza](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/input200.json>) | Differenza appaiata di credito su annotazioni indipendenti, aggregando prima per immagine. **Atteso:** segno positivo ma effetto attenuato. Se si annulla, C1 resta valida per l’evaluatore condiviso e va ridimensionata come misura dell’accordo umano fuori campione. |
| **2 · Medio — Chiudere il confronto di pruning con il paper** | Sull’intera validation, stesso checkpoint, prompt e preprocessing, eseguire full, DivPrune da circa 192 token, ibrido 284→38 e un secondo stadio strutturato con gli stessi 38 superstiti in numero. Congelare più semi per le scelte casuali, verificare i conteggi reali e misurare il costo della selezione. [Budget degli autori, Tab. 5](https://arxiv.org/html/2512.07580v2#S7) · [Pilot riutilizzabile](</home/jacopo.grassi/advCV/PruKen/experiments/textvqa200/RESULTS.md>) | Score ufficiale, differenze appaiate per immagine, dispersione fra semi e latenza ripetuta a lunghezza controllata. **Atteso:** parte dello scarto del pilot si riduce cambiando campione. Uno scarto persistente richiederebbe un audit di prompt, versioni e valutazione prima di attribuirlo al metodo. |
| **3 · Medio — Dare potenza al confronto sullo score generato** | Ripetere l’exp. 23 su immagini disgiunte, stesso fattoriale e stessi coprimari. Fissare prima il minimo effetto di score interessante e dimensionare il campione usando la distribuzione appaiata del pilot, compresi i molti pareggi. [Casi originali](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/results/cases.csv>) | IC simultanei per massa e score. **Atteso:** effetto più netto sulla massa. Un IC dello score interamente positivo estenderebbe C4 al comportamento. Un IC stretto entro un margine di irrilevanza preregistrato sosterrebbe una dissociazione quantitativa. |

### Per estendere la ricerca

| Priorità e costo | Ipotesi e setup minimo | Metrica, esito atteso e conseguenza |
|---|---|---|
| **1 · Medio — Ripetere l’intervento sui percorsi con e senza OCR** | Su una nuova coorte usare la stessa immagine, domanda, finestre e maschere. Variare solo la riga OCR. Prespecificare l’interazione fra OCR e blocco del prompt. L’ablation già disponibile riguarda soltanto quartetti e primo token. [Controllo OCR esistente](</home/jacopo.grassi/advCV/PruKen/experiments/representation_groups_ocr/RESULTS.md>) | Differenza delle differenze appaiata su massa e score. **Atteso:** togliere l’OCR modifica la dipendenza dalle chiavi visive. Un effetto stabile nei due prompt allargherebbe la portata di C4. |
| **2 · Medio — Misurare quanto la frequenza dipenda dal numero di gruppi cercati** | Congelare più ordinamenti casuali per immagine e confrontare prefissi annidati dello stesso elenco, mantenendo K0/K1, regola di minimalità e conferma in entrambe le precisioni. [Disegno prospettico originale](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/PROTOCOL.md>) | Probabilità per immagine di trovare almeno un ripristino in funzione dei gruppi esaminati, con IC per immagine e costo misurato. **Atteso:** la rilevazione cresce con la copertura. Una crescita forte mostrerebbe che l’1% descrive soprattutto un budget di ricerca limitato. |
| **3 · Alto — Trasferire l’esperimento delle finestre a un secondo VLLM** | Ripetere D2 su Qwen2.5-VL, stesse domande, finestre definite sul reticolo effettivo, frazione di area conservata comparabile e profondità riportata anche come frazione del decoder. Congelare margine e criterio prima delle inferenze. [Confronto tra architetture nel paper, §4.2](https://arxiv.org/html/2512.07580v2#S4.SS2) | Bande simultanee per \(J_+\) e singoli, più score generato. **Atteso:** il profilo può spostarsi più in profondità, come accade nel paper per l’utilità visiva. Un esito diverso distinguerebbe la dipendenza architetturale dei singoli da quella delle interazioni. |

## 7. Assunzioni e lacune

- **Versioni e riproducibilità.** Ho usato il paper **arXiv v2** per numerazione di sezioni, figure e tabelle, e il checkout locale `f13a8af`. L’upstream è fissato a `75909b2`; la repository documenta una modifica locale per consentire l’inferenza full. Ho verificato gli export locali, ricalcolato le medie di selezione dell’exp. 11, i livelli dei bracci FP32 dell’exp. 23, i conteggi dell’exp. 25 e le sovrapposizioni tra coorti. Questa revisione non ha rieseguito l’inferenza GPU. [Provenienza upstream](</home/jacopo.grassi/advCV/PruKen/UPSTREAM.md>) · [Evidenza exp. 11](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/results200/oracle_selections.jsonl>) · [Evidenza exp. 23](</home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/results/cases.csv>) · [Evidenza exp. 25](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/images.csv>)
- **Integrità degli archivi.** Ho verificato i 20 manifest `SHA256SUMS` presenti sotto `experiments`. Diciotto passano integralmente. In `joint_coding` differiscono `README.md`, `STATUS.md` e `compare_numerics.py`; in `case_followup` differisce `STATUS.md`. I manifest specifici degli export numerici di entrambi i lavori passano. Per riprodurre quei job occorre distinguere lo snapshot di esecuzione dal codice e dallo stato successivi al recupero dell’export. [Manifest del pilot](</home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/SHA256SUMS>) · [Manifest dei risultati](</home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/results/SHA256SUMS>) · [Manifest del follow-up](</home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/case_followup/SHA256SUMS>)
- **Copertura effettiva.** Nell’exp. 18 due generazioni della domanda 38180 raggiungono il limite di 128 token e ricevono score zero. Nell’exp. 25 c’è una generazione troncata in FP32. La ricerca prospettica classifica esaustivamente la minimalità entro i gruppi estratti, ma evita di generare i sovrainsiemi già esclusi per definizione. In FP32, dei 51.030 sottoinsiemi K0 distinti, 30.320 sono generati e 20.710 esclusi logicamente. I loro score individuali restano sconosciuti. [Exp. 18](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md>) · [Exp. 25](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/RESULTS.md>)
- **Confine della tesi.** Il progetto ha evidenza su un checkpoint, un benchmark, prevalentemente con OCR fornito e interventi spesso molto severi. Il risultato pratico mancante è un selettore senza annotazioni che migliori lo score o l’efficienza a budget identico. Il risultato scientifico mancante è una transizione delle interazioni che superi il criterio prefissato rispetto ai singoli. Per l’orale, presenterei entrambi come domande ancora aperte: chiariscono esattamente che cosa hanno stabilito i quattro esperimenti essenziali. [Confronto diagnostico](</home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/STUDY_SUMMARY.md>) · [Decisione sull’orizzonte](</home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md>)
