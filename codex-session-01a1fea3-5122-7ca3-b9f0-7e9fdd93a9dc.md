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

Parto dall’inventario della repository e dal paper. Verificherò quali run hanno prodotto risultati, come sono calcolate le metriche e quali confronti reggono davanti alla commissione.

## Activity

    Searched the web for When Token Pruning is Worse than Random Understanding Visual Token Information in VLLMs paper

## Activity

    $ pwd; ls -la; du -h -d 2 experiments; rg --files -g 'AGENTS.md' -g '*.pdf' -g '*.md' | head -250
    /home/jacopo.grassi/advCV/PruKen
    total 756
    drwxr-xr-x 11 jacopo.grassi utenti cluster hpc (ada)-(9393)  12288 Nov 21 16:03 .
    drwxr-xr-x  3 jacopo.grassi utenti cluster hpc (ada)-(9393)   4096 Nov 13 15:29 ..
    dr-xr-xr-x  2 jacopo.grassi utenti cluster hpc (ada)-(9393)     40 Nov 21 16:05 .agents
    dr-xr-xr-x  2 jacopo.grassi utenti cluster hpc (ada)-(9393)     40 Nov 21 16:05 .aws
    dr-xr-xr-x  2 jacopo.grassi utenti cluster hpc (ada)-(9393)     40 Nov 21 16:05 .codex
    drwxr-xr-x  7 jacopo.grassi utenti cluster hpc (ada)-(9393)   4096 Nov 21 16:03 .git
    -rw-r--r--  1 jacopo.grassi utenti cluster hpc (ada)-(9393)     74 Nov 21 09:11 .gitignore
    drwxr-xr-x  6 jacopo.grassi utenti cluster hpc (ada)-(9393)   4096 Nov 13 15:39 .venv
    -rw-r--r--  1 jacopo.grassi utenti cluster hpc (ada)-(9393)  15398 Nov 21 10:55 EXPERIMENTS_SUMMARY.md
    -rw-r--r--  1 jacopo.grassi utenti cluster hpc (ada)-(9393)   5419 Nov 16 15:20 PROJECT_REVIEW_2026-11-16.json
    -rw-r--r--  1 jacopo.grassi utenti cluster hpc (ada)-(9393)  23810 Nov 16 15:20 PROJECT_REVIEW_2026-11-16.md
    -rw-r--r--  1 jacopo.grassi utenti cluster hpc (ada)-(9393)   5280 Nov 21 09:11 README.md
    -rw-r--r--  1 jacopo.grassi utenti cluster hpc (ada)-(9393)  17791 Nov 15 16:16 RESEARCH_PLAN.md
    -rw-r--r--  1 jacopo.grassi utenti cluster hpc (ada)-(9393)   2091 Nov 13 15:44 UPSTREAM.md
    drwxr-xr-x 46 jacopo.grassi utenti cluster hpc (ada)-(9393)  12288 Nov 21 09:33 artifacts
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393) 332542 Nov 21 15:54 codex-session-01a1fe7c-6f25-7e13-a117-4f9d7bf54d06.md
    drwxr-xr-x  3 jacopo.grassi utenti cluster hpc (ada)-(9393)   4096 Nov 21 16:03 docs
    drwxr-xr-x 17 jacopo.grassi utenti cluster hpc (ada)-(9393)   4096 Nov 21 16:03 experiments
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 00:53 pruken-access.o561138
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 01:01 pruken-access100.o561173
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)   1561 Nov 21 00:22 pruken-b01-cpu.o560941
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 13 15:46 pruken-baseline.o514037
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 00:17 pruken-block01.o560938
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 17 22:59 pruken-cases4.o543173
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 16 23:43 pruken-confirm200.o538449
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 18 11:35 pruken-context20.o550028
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 18 11:44 pruken-context20.o550401
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 18 11:48 pruken-context20.o550415
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 18 12:57 pruken-context20.o550693
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)      0 Nov 14 18:08 pruken-gpu-diag.o524520
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)      0 Nov 14 17:53 pruken-gpu-probe.o524228
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)      0 Nov 14 17:54 pruken-gpu-probe.o524233
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)      0 Nov 14 17:54 pruken-gpu-probe.o524245
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)      0 Nov 14 17:56 pruken-gpu-probe.o524257
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 15 17:23 pruken-group-probe.o530822
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 15 17:25 pruken-group200.o530826
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 17 15:31 pruken-joint20.o541535
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)   2941 Nov 17 13:03 pruken-jointgate.o540417
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 17 13:01 pruken-jointprobe.o540406
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 15 19:23 pruken-ocr-probe.o531006
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 15 19:25 pruken-ocr200.o531007
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 15 16:29 pruken-pair-probe.o530750
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 15 16:34 pruken-pair200.o530759
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 14 18:02 pruken-pilot200.o524306
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 15 00:17 pruken-pilot200.o524559
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)      0 Nov 13 15:37 pruken-probe.o513964
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 00:45 pruken-read-cpu.o561086
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 00:36 pruken-read.o561069
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 00:38 pruken-read.o561085
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 09:35 pruken-replica.o563549
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 09:35 pruken-replica.o563550
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 09:49 pruken-replica.o563551
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 09:52 pruken-replica.o563552
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 10:00 pruken-replica.o563553
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 10:05 pruken-replica.o563554
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 10:17 pruken-replica.o563555
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 10:22 pruken-replica.o563556
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 15 18:39 pruken-repr-probe.o530919
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 15 18:40 pruken-repr200.o530920
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 10:44 pruken-restats.o563557
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 21 09:22 pruken-restore.o563522
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)     92 Nov 17 10:47 pruken-robust33.o539977
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 17 10:48 pruken-robust33.o539987
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 17 10:48 pruken-robust33.o539989
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 16 12:14 pruken-sem-probe.o533584
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 16 12:15 pruken-sem200.o533941
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)      0 Nov 20 23:12 pruken-sets-cpu.o558980
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 16 16:11 pruken-valid-probe.o535821
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 16 16:14 pruken-valid-probe.o535843
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 16 17:18 pruken-valid40.o536201
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 16 23:37 pruken-varprobe.o538444
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 13:13 pruken-win-00.o554731
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 13:25 pruken-win-01.o554732
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 13:37 pruken-win-02.o554733
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 13:46 pruken-win-03.o554734
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 13:58 pruken-win-04.o554735
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 14:08 pruken-win-05.o554736
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 14:19 pruken-win-06.o554737
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 14:29 pruken-win-07.o554738
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 14:42 pruken-win-08.o554739
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 14:54 pruken-win-09.o554740
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 15:09 pruken-win-10.o554741
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 15:19 pruken-win-11.o554742
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 15:32 pruken-win-12.o554743
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 15:43 pruken-win-13.o554744
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 15:53 pruken-win-14.o554745
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 16:04 pruken-win-15.o554746
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 16:16 pruken-win-16.o554747
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 16:27 pruken-win-17.o554748
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 16:40 pruken-win-18.o554749
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 16:51 pruken-win-19.o554750
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 17:06 pruken-win-cpu.o554751
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 19 12:43 pruken-windows.o554555
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 20 22:22 pruken-winsets.o558976
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 20 22:38 pruken-winsets.o558977
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 20 22:55 pruken-winsets.o558978
    -rw-------  1 jacopo.grassi utenti cluster hpc (ada)-(9393)    351 Nov 20 23:03 pruken-winsets.o558979
    drwxr-xr-x  3 jacopo.grassi utenti cluster hpc (ada)-(9393)   4096 Nov 13 15:31 third_party
    28K    experiments/textvqa20/__pycache__
    500K    experiments/textvqa20/results
    616K    experiments/textvqa20
    56K    experiments/textvqa200/__pycache__
    5.2M    experiments/textvqa200/results
    5.5M    experiments/textvqa200
    44K    experiments/token_interactions/__pycache__
    600K    experiments/token_interactions
    168K    experiments/group_interactions/__pycache__
    892K    experiments/group_interactions/analysis
    1.6M    experiments/group_interactions
    44K    experiments/representation_groups/__pycache__
    800K    experiments/representation_groups
    32K    experiments/representation_groups_ocr/__pycache__
    840K    experiments/representation_groups_ocr
    92K    experiments/semantic_groups/__pycache__
    2.2M    experiments/semantic_groups
    168K    experiments/measurement_validity/__pycache__
    172K    experiments/measurement_validity/probe_results
    3.2M    experiments/measurement_validity/calibration_results
    3.7M    experiments/measurement_validity
    84K    experiments/measurement_confirmation/__pycache__
    192K    experiments/measurement_confirmation/probe_results
    16M    experiments/measurement_confirmation/results200
    1.3M    experiments/measurement_confirmation/ablations_results
    1.1M    experiments/measurement_confirmation/robustness_results
    22M    experiments/measurement_confirmation
    72K    experiments/joint_coding/__pycache__
    120K    experiments/joint_coding/probe_results
    3.1M    experiments/joint_coding/results
    2.7M    experiments/joint_coding/case_followup
    6.6M    experiments/joint_coding
    44K    experiments/contextual_removal/__pycache__
    812K    experiments/contextual_removal/results
    912K    experiments/contextual_removal
    132K    experiments/window_interactions/results
    120K    experiments/window_interactions/__pycache__
    132K    experiments/window_interactions/minimal_subsets
    100K    experiments/window_interactions/first_block
    216K    experiments/window_interactions/prompt_read
    116K    experiments/window_interactions/visual_access
    196K    experiments/window_interactions/minimality_restoration
    236K    experiments/window_interactions/restoration_replica
    1.3M    experiments/window_interactions
    124K    experiments/visual_access_confirmation/results
    36K    experiments/visual_access_confirmation/__pycache__
    188K    experiments/visual_access_confirmation
    1012K    experiments/textvqa400/results
    1.2M    experiments/textvqa400
    25M    experiments/window_groups/results
    26M    experiments/window_groups
    73M    experiments
    UPSTREAM.md
    third_party/information-horizon/README.md
    third_party/information-horizon/docs/Customize_Component.md
    third_party/information-horizon/docs/Data.md
    third_party/information-horizon/docs/Evaluation.md
    third_party/information-horizon/docs/Finetune_Custom_Data.md
    third_party/information-horizon/docs/Intel.md
    third_party/information-horizon/docs/LLaVA_Bench.md
    third_party/information-horizon/docs/LLaVA_from_LLaMA2.md
    third_party/information-horizon/docs/LoRA.md
    third_party/information-horizon/docs/MODEL_ZOO.md
    third_party/information-horizon/docs/ScienceQA.md
    third_party/information-horizon/docs/Windows.md
    third_party/information-horizon/docs/macOS.md
    docs/superpowers/plans/2026-11-19-window-groups.md
    experiments/textvqa20/README.md
    experiments/textvqa20/RESULTS.md
    experiments/textvqa20/DATA_DOWNLOAD.md
    experiments/textvqa20/results/2026-11-13/README.md
    experiments/textvqa200/README.md
    experiments/textvqa200/STATUS.md
    experiments/textvqa200/HPC_SUPPORT.md
    experiments/textvqa200/GPU_DIAGNOSIS.md
    experiments/textvqa200/RESULTS.md
    experiments/textvqa200/results/2026-11-15/README.md
    experiments/token_interactions/README.md
    experiments/token_interactions/STATUS.md
    experiments/token_interactions/RESULTS.md
    experiments/group_interactions/README.md
    experiments/group_interactions/STATUS.md
    experiments/group_interactions/RESULTS.md
    experiments/group_interactions/analysis/size_depth.pdf
    experiments/group_interactions/analysis/distribution_sensitivity.pdf
    experiments/group_interactions/analysis/README.md
    experiments/representation_groups/STATUS.md
    experiments/representation_groups/README.md
    experiments/representation_groups/RESULTS.md
    experiments/representation_groups_ocr/README.md
    experiments/representation_groups_ocr/STATUS.md
    experiments/representation_groups_ocr/RESULTS.md
    experiments/semantic_groups/README.md
    experiments/semantic_groups/STATUS.md
    experiments/semantic_groups/RESULTS.md
    experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md
    experiments/measurement_validity/README.md
    experiments/measurement_validity/STATUS.md
    experiments/measurement_validity/calibration_results/depth_profiles.pdf
    experiments/measurement_validity/RESULTS.md
    experiments/measurement_confirmation/PROTOCOL.md
    experiments/measurement_confirmation/README.md
    experiments/measurement_confirmation/STATUS.md
    experiments/measurement_confirmation/NUMERICAL_CHECKS.md
    experiments/measurement_confirmation/results200/oracle_comparison.pdf
    experiments/measurement_confirmation/RESULTS.md
    experiments/measurement_confirmation/ROBUSTNESS_PROTOCOL.md
    experiments/measurement_confirmation/ABLATIONS.md
    experiments/measurement_confirmation/STUDY_SUMMARY.md
    experiments/joint_coding/PROTOCOL.md
    experiments/joint_coding/README.md
    experiments/joint_coding/STATUS.md
    experiments/joint_coding/case_followup/PROTOCOL.md
    experiments/joint_coding/case_followup/README.md
    experiments/joint_coding/case_followup/ORIGINAL_FINDINGS.md
    experiments/joint_coding/case_followup/STATUS.md
    experiments/contextual_removal/PROTOCOL.md
    experiments/contextual_removal/README.md
    experiments/contextual_removal/RESULTS.md
    experiments/window_interactions/results/primary_horizon.pdf
    experiments/window_interactions/results/size_depth.pdf
    experiments/window_interactions/minimal_subsets/PROTOCOL.md
    experiments/window_interactions/minimal_subsets/results/RESULTS.md
    experiments/window_interactions/first_block/results/RESULTS.md
    experiments/window_interactions/first_block/PROTOCOL.md
    experiments/window_interactions/prompt_read/PROTOCOL.md
    experiments/window_interactions/prompt_read/results/RESULTS.md
    experiments/window_interactions/visual_access/results/RESULTS.md
    experiments/window_interactions/visual_access/PROTOCOL.md
    experiments/window_interactions/PROTOCOL.md
    experiments/window_interactions/RESULTS.md
    experiments/window_interactions/minimality_restoration/PROTOCOL.md
    experiments/window_interactions/minimality_restoration/results/RESULTS.md
    experiments/window_interactions/restoration_replica/PROTOCOL.md
    experiments/window_interactions/restoration_replica/results/RESULTS.md
    experiments/visual_access_confirmation/results/RESULTS.md
    experiments/visual_access_confirmation/PROTOCOL.md
    experiments/textvqa400/README.md
    experiments/textvqa400/results/2026-11-18/README.md
    experiments/window_groups/README.md
    experiments/window_groups/results/2026-11-20/README.md
    RESEARCH_PLAN.md
    PROJECT_REVIEW_2026-11-16.md
    README.md
    EXPERIMENTS_SUMMARY.md
    codex-session-01a1fe7c-6f25-7e13-a117-4f9d7bf54d06.md
    ✓ • 3.48s

## Activity

    Opened https://openaccess.thecvf.com/content/CVPR2026/papers/Wang_When_Token_Pruning_is_Worse_than_Random_Understanding_Visual_Token_CVPR_2026_paper.pdf

## Activity

    $ cat EXPERIMENTS_SUMMARY.md experiments/textvqa400/results/*/README.md experiments/window_groups/results/*/README.md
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
    # Window-group pilot: results of the 2026-11-20 run
    
    Validation probe PBS job `558724.hpc3-head1.unitn.it`, then main run PBS job
    `558795.hpc3-head1.unitn.it` (one shard, 1020 records = 204 examples × layers
    0, 1, 2, 4, 8). Both ran on an exclusive NVIDIA H100 NVL with flash-attention 2
    in FP16. The analysis ran as a CPU job (`analyze.pbs`).
    Code: commit `2feffc8`. The uncommitted change in `source.patch` (`place=excl`
    in the PBS files) is committed in `98397a3`. The sources frozen in the run directory
    are identical to `experiments/window_groups` at that commit (`source-hashes.txt`).
    
    | Item | Value |
    | --- | --- |
    | Probe checks passed | 1575 / 1575 (batched vs engine 735, batch invariance 735, engine vs hooks 30, upstream paper path 75) |
    | Probe: context alone has `p_first` > 0.9 | 0 / 15 |
    | Records / groups / summary cells | 1020 / 165 240 / 2700, complete, nothing skipped |
    | Main run duration | 40 min 45 s (11:22:17 to 12:03:02, including model load); walltime requested 01:07:00 from the probe budget |
    
    ## Headline (`p_first`, start = high-gain window)
    
    Primary comparison (group vs no visual token). Groups are **sub-additive**: the
    joint gain stays close to the best single window, while the sum of single gains grows
    with size. At layer 0, size 8: joint 0.36–0.39 vs a sum of singles of 0.91–0.92 for
    spatial and pertinence groups (excess ≈ −0.53, CI excludes 0). Spatial groups are the
    most redundant at every layer. At size 8 their excess is 0.23–0.42 below the
    random-group excess (`excess_vs_random`, layers 0–8). Random groups are also sub-additive, but less so
    (−0.04 to −0.12 at size 8).
    
    Secondary comparison (context + group vs context, context = top 4 windows): the
    gains are an order of magnitude smaller and the excess is ≈ 0, with CIs that include
    0 in almost every cell.
    
    These are the means. See `main/analysis/summary.csv` for every layer × comparison ×
    start × criterion × size × readout cell, with bootstrap 95% intervals.
    
    ## Contents
    
    - `main/`: the main run.
      - `launch.json`, `git-head.txt`, `source.patch`, `source-hashes.txt`: provenance.
      - `shard-0/records.jsonl.gz`: all raw records, gzip-compressed (23 MB, 106 MB
        uncompressed). Their format is in the [experiment guide](../../README.md#record-format-recordsjsonl).
      - `shard-0/config.json`, `complete.json`, `job.log`, `gpu-assignment-*.json`: run
        configuration, completion marker, log and GPU isolation check.
      - `analysis/summary.csv`, `summary.json`, `completeness.json`: aggregate tables.
        `analysis.log` is the analysis job log.
    - `probe/`: the validation probe. `probe/summary.json` (checks and budget),
      `checks.json` (every check with its error), `margins.json` (void/full/context
      `p_first` per probed example-layer), `budget.json`, `config.json`, plus
      `environment.txt` (pip freeze, shared with the main run), `job.log`,
      `gpu-assignment.json`, `git-head.txt`, `source.patch`, `source-hashes.txt`.
    
    Not included:
    - `analysis/group_metrics.csv` (153 MB, one row per group × readout). Regenerate it
      from the records on any machine with Python and numpy; it takes about 1 min and
      1.2 GB RAM, and the bootstrap is seeded, so the output is deterministic:
    
      ```bash
      mkdir -p /tmp/wg/shard-0
      gunzip -c experiments/window_groups/results/2026-11-20/main/shard-0/records.jsonl.gz > /tmp/wg/shard-0/records.jsonl
      python3 experiments/window_groups/analyze.py /tmp/wg --manifest experiments/window_groups/manifest.json --output /tmp/wg/analysis
      ```
    
    - The probe's raw records and smoke run, and the first probe attempt `555476`. That
      attempt stopped in `gpu_guard.py` because a shared allocation could not be isolated
      to one GPU, which led to `place=excl`.
    
    Absolute paths in the configs and logs were made repository-relative. Check the archive
    from the repository root:
    
    ```bash
    (cd experiments/window_groups/results/2026-11-20 && sha256sum --check SHA256SUMS)
    ```
    ✓ • 1.65s

## Activity

    $ cat experiments/{textvqa200,token_interactions,group_interactions,representation_groups,representation_groups_ocr,semantic_groups,measurement_validity}/RESULTS.md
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
    ✓ • 850ms

## Activity

    $ cat experiments/measurement_confirmation/{PROTOCOL,RESULTS,ABLATIONS,NUMERICAL_CHECKS}.md experiments/window_interactions/{RESULTS.md,restoration_replica/results/RESULTS.md} experiments/visual_access_confirmation/results/RESULTS.md
    # Frozen confirmation protocol
    
    Version 1; frozen before viewing any outcome on the new sample. This extends
    the 40-image calibration, not the paper's exact sequence experiment. Primary
    purpose: compare answer-utility measurements under unchanged official OCR prompts
    and retain-only visual interventions. This is not a deployable pruning algorithm.
    
    ## Population and selection
    
    Exclude every image in the previous TextVQA-20 and TextVQA-200 manifests; all
    subsequent explorations used those images. Among remaining validation images,
    choose the lowest native question ID per image. Exclude images where that
    question's canonical normalized reference is empty (there is no first target
    token); record all such exclusions before sampling. This data-only eligibility
    rule was added during preparation when the empty-reference assertion triggered,
    before any new-image inference or sample manifest was frozen. Uniformly sample 500 distinct
    images with Python RNG seed 2026111702, keeping random order. The first 200 form
    a nested uniform fallback sample, chosen only by scheduler/runtime availability,
    never by outcomes. Do not balance target strata or remove difficult examples.
    Five previously explored images are used solely for the technical probe.
    Freeze all IDs, image hashes, OCR prompts, annotations and variants on disk.
    
    Candidates: two uniform, two cosine-diverse, two question-top quartets. Reuse
    the established deterministic selectors unchanged (their existing seeds and
    question-ID rules). Select from unpruned representations before computing any
    intervention outcome. Question-top uses layer-2 question-query attention;
    its use at boundary 0 is diagnostic and has a selection cost. Freeze the same
    six quartet IDs across boundaries 0, 8, 16, 24, 28. Original RoPE positions,
    text states, shallow caches, FP16/no quantization, checkpoint revisions and
    greedy generation (128 tokens/EOS) remain unchanged. Full model and empty
    retained-visual controls are included. Deep empty conditions are not image-free.
    
    ## Fixed measurements and scope
    
    1. Original first canonical reference-token probability, including token 29871
       when present. Canonical reference remains the most frequent official-normalized
       annotation with lexical tie-break. Preserve original no-EOS sequence metrics.
    2. Finite-set answer likelihood: collect all stripped original annotations, their
       official-normalized forms, and each normalized form with its first character
       uppercased. No variants inferred from model predictions. Tokenize without BOS,
       append EOS, deduplicate identical token-ID sequences, retain aliases. Verify
       all variants have positive official TextVQA credit. EOS makes prefix-related
       strings disjoint completed token events. These are a finite set of spellings,
       not the complete semantic/evaluation equivalence class or all tokenizations.
       Report logsumexp of full sequence log probabilities, and logsumexp weighted
       by each variant's official soft TextVQA score. Do not length-normalize this
       probability sum. Also export each variant's log probabilities and weight.
    3. Greedy generated answer scored with the original official evaluator against
       all ten annotations. Keep per-condition answer strings and token IDs.
    
    Original metrics and generation cover all 16 subsets of every quartet (deduplicated).
    The new variant likelihoods cover **empty/full plus all six complete quartets**.
    This scope directly supports the measurement-ranking comparison without multiplying
    the expensive variant passes over every singleton/triple. Do not claim variant-based
    high-order interactions from these incomplete variant coalitions.
    
    ## Primary estimand, fixed before outcomes
    
    At boundary 0, within each image choose one of the six quartets by maximizing
    (A) original first-token probability or (B) finite-set score-weighted log mass.
    Use exact metric values; ties use fixed order uniform, diverse, question_top,
    then repeat 0 before 1. Compute the **paired difference in actual generated
    TextVQA score, B minus A**, averaged equally over images. Report a two-sided
    95% percentile image bootstrap interval (10,000 draws, seed 2026111703).
    This is the single primary contrast. A positive interval excludes zero in favor
    of improved diagnostic ranking; an interval spanning zero is inconclusive,
    not equivalence. These reference-aware selectors are diagnostic oracles and
    cannot be deployed without ground truth. The original metric is not asserted
    to have been designed for this exact oracle task by the authors.
    
    Secondary exploratory contrasts: canonical mean log likelihood, unweighted
    variant log mass, boundaries 8/16/24/28, per-policy gains, marker/nonmarker strata,
    within-image rank disagreements and actual score ties. Report their multiplicity;
    no confirmatory claims based on choosing the best secondary result. Preserve
    continuous effects; do not recycle probability-point thresholds for log mass.
    Report sample composition, variant counts/lengths, full/empty scores, truncation,
    free-prefix coverage and zero-score ties. No outcome-based exclusions, sample
    size changes or early stopping. Partial runs must be labelled incomplete.
    
    ## Verification and scheduling
    
    Reuse the validated engine and check the new EOS-terminated variant pass against
    independent ordinary-model pruning hooks on the old-image probe. Run matched
    FP16 eager / FP32 eager controls on the first two probe images at 0/24; keep
    all numerical differences visible. FP32 casts loaded weights and does not restore
    weight information lost in the stored checkpoint. Main run repeats full-retention
    checks and validates input hashes, token counts, scoring and variant arithmetic.
    Probe checks/timing are completed before submitting main inference. Timers separate
    loading, teacher forcing, autoregressive generation and variant passes; checks in
    probe variant timing make that projection conservative. No login-node GPU work.
    
    Try a 500-image allocation in commonGPUQ only after a measured runtime budget is
    ready. If it remains queued over a short scheduling observation (approximately
    60 seconds), cancel that pending job and submit the fixed 200-image fallback to
    shortGPUQ. Do not leave both jobs queued/running. A long request cannot use H100
    nodes assigned only to shortGPUQ (maximum 7h59). Record actual state/start time;
    submission time is not execution time. Account for increased variant cost: the
    previous 9.76-hour estimate covered the old protocol only. No automatic extension
    to 500 after viewing results. Checkpoint progress and audit only completed runs.
    
    ## Interpretation
    
    Finite-set variants address some formatting and answer-alias mismatch but leave
    unlisted valid answers and alternative token paths uncovered. Variant counts and
    reference lengths vary across images; the primary comparison is within-image.
    Greedy score is discrete and likelihood changes can fail to change decoded text.
    The intervention retains only four visual tokens and may be out of distribution.
    No claim of Shannon/PID synergy or refutation of the information horizon follows
    from the sign of an interaction or a successful diagnostic ranking contrast.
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
    
    The measured gain does not require adding every answer alias or official score
    weights: the canonical-plus-case measure reaches a similar observed score to
    the full weighted measure. That numerical proximity does not establish population
    equivalence or superiority. Adding aliases can favor groups allocating probability
    to low-credit answers; weighting can partly address the mismatch. The result supports studying
    reference formatting, sequence termination and endpoint alignment rather than
    attributing the improvement solely to multi-token semantics or joint visual coding.
    
    All first-token, unweighted-variant and weighted-variant selections reproduced
    the original analysis exactly (3,000 selections across 200 images/five depths).
    All mean/sum no-EOS selection identities were verified. Detailed metrics and
    contrasts at every measured depth are in `ablations_results/analysis.json`, with
    per-image selected groups and answers in `ablations_results/selections.jsonl`.
    
    ```bash
    module load Python/3.11.3-GCCcore-12.3.0
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python \
      experiments/measurement_confirmation/ablations.py \
      artifacts/measurement-confirmation-200-538449.hpc3-head1.unitn.it \
      --output experiments/measurement_confirmation/ablations_results
    ```
    
    The CPU plotting environment lacks `tqdm`, which the original official scorer
    imports. The analysis therefore uses the existing inference virtualenv on CPU;
    no dependency was installed. Numerical robustness on the new cohort remains a
    separate experiment described in [ROBUSTNESS_PROTOCOL.md](ROBUSTNESS_PROTOCOL.md).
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
    # Replica su immagini nuove di TextVQA
    
    Su tutte le immagini arruolate il ripristino concorde riguarda **1/100 (1.0%, IC 95% Wilson [0.18%, 5.45%])**. Tra le immagini con almeno un gruppo minimo K0 comune alle due precisioni riguarda **1/8 (12.5%, IC 95% Wilson [2.24%, 47.09%])**.
    
    Abbiamo identificato 35 gruppi K0 minimi comuni di almeno tre finestre. Il numero di gruppi che perdono la minimalità al K1 ordinario e la recuperano al K1 con lettura visiva del prompt bloccata nel primo blocco, con gli stessi ID in entrambe le precisioni, è 1.
    
    | Precisione | Condizioni generate totali | Sottoinsiemi distinti K0 | Generati K0 | Dedotti non minimi K0 | Generazioni troncate |
    |---|---:|---:|---:|---:|---:|
    | fp32 | 30894 | 51030 | 30320 | 20710 | 1 |
    | fp16 | 30890 | 51030 | 30280 | 20750 | 0 |
    
    Le frequenze riguardano due gruppi casuali di otto finestre per immagine, il decoding greedy di LLaVA-1.5-7B e TextVQA con OCR. I conteggi dei gruppi comprendono più osservazioni sulla stessa immagine.
    
    [Protocollo](../PROTOCOL.md) · [Esito per immagine](images.csv) · [Gruppi e risposte](contrasts.csv) · [Audit](summary.json)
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
    ✓ • 927ms

## Activity

    Searched the web

## Activity

    $ cat experiments/textvqa{20,200}/RESULTS.md experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md; cat experiments/window_interactions/restoration_replica/PROTOCOL.md; ls artifacts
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
    ✓ • 993ms

## Activity

    Searched for 'Table 1:'

## Activity

    $ for f in experiments/{token_interactions,group_interactions,representation_groups,semantic_groups,measurement_confirmation}/RESULTS.md; do head -45 "$f"; done; cat experiments/window_interactions/minimal_subsets/results/RESULTS.md; rg -n 'paper|Paper' experiments/textvqa200/RESULTS.md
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
    123:sample alone warrants general claims about the paper or all TextVQA questions.
    ✓ • 1.89s

## Activity

    $ rg -ni 'seed|seme|soglia|threshold|job |cohort|chosen|gate' experiments/{token_interactions,group_interactions,representation_groups,representation_groups_ocr,semantic_groups,measurement_validity,joint_coding}/*.md | rg '2026[0-9]{4}|0\.0[125]|PBS job|200 distinct|200 image|200 question|thresholds are' | head -110; rg --files experiments | rg 'summary.json|selections.jsonl|images.csv|paired|robustness_results/' | tail -100
    experiments/representation_groups/README.md:28:Draw two distinct anchors with Python Random seeded by `2026111601:question_id`.
    experiments/representation_groups/README.md:46:Original thresholds are unchanged. Probe: five questions, one group per criterion,
    experiments/representation_groups/RESULTS.md:88:5,000 paired image-cluster bootstrap resamples, seed 2026111602. Intervals are
    experiments/representation_groups_ocr/RESULTS.md:92:5,000 paired image-cluster bootstrap replicates, seed 2026111602; pointwise
    experiments/semantic_groups/README.md:27:  with seed `2026111603:word:question_id`, select two distinct quartets, without
    experiments/semantic_groups/RESULTS.md:17:The original first-target-token probability measurement and thresholds are kept.
    experiments/semantic_groups/RESULTS.md:138:5,000 paired image-cluster bootstrap replicates, seed 2026111604; pointwise,
    experiments/measurement_validity/README.md:17:then sample 20 per stratum with Python Random seed 2026111605. Interleave strata
    experiments/joint_coding/PROTOCOL.md:27:images from those 20 using RNG seed 2026111707, based only on reference token IDs.
    experiments/joint_coding/README.md:10:Twenty previously explored images are selected by IDs only, seed 2026111706.
    experiments/joint_coding/STATUS.md:20:  PBS jobs survive logout. Failure of the probe/gate prevents main submission.
    experiments/textvqa20/results/2026-11-13/full/summary.json
    experiments/textvqa20/results/2026-11-13/divprune_random-0/summary.json
    experiments/textvqa20/results/2026-11-13/divprune_random-1/summary.json
    experiments/textvqa20/results/2026-11-13/divprune_random-2/summary.json
    experiments/textvqa200/results/2026-11-15/divprune_random-1/summary.json
    experiments/textvqa200/results/2026-11-15/full/summary.json
    experiments/textvqa200/results/2026-11-15/divprune_random-2/summary.json
    experiments/textvqa200/results/2026-11-15/divprune/summary.json
    experiments/textvqa200/results/2026-11-15/divprune_random-0/summary.json
    experiments/token_interactions/exploration_summary.json
    experiments/group_interactions/exploration_summary.json
    experiments/representation_groups_ocr/paired_analysis.json
    experiments/measurement_confirmation/results200/oracle_selections.jsonl
    experiments/measurement_confirmation/ablations_results/selections.jsonl
    experiments/measurement_confirmation/robustness_results/analysis.json
    experiments/measurement_confirmation/robustness_results/selections.jsonl
    experiments/measurement_confirmation/robustness_results/environment.txt
    experiments/measurement_confirmation/robustness_results/manifest.json
    experiments/measurement_confirmation/robustness_results/fp16-flash-config.json
    experiments/measurement_confirmation/robustness_results/fp16-flash-audit.json
    experiments/measurement_confirmation/robustness_results/fp16-flash-complete.json
    experiments/measurement_confirmation/robustness_results/fp16-flash-validations.json
    experiments/measurement_confirmation/robustness_results/fp16-eager-config.json
    experiments/measurement_confirmation/robustness_results/fp16-eager-audit.json
    experiments/measurement_confirmation/robustness_results/fp16-eager-complete.json
    experiments/measurement_confirmation/robustness_results/fp16-eager-validations.json
    experiments/measurement_confirmation/robustness_results/fp32-eager-config.json
    experiments/measurement_confirmation/robustness_results/fp32-eager-audit.json
    experiments/measurement_confirmation/robustness_results/fp32-eager-complete.json
    experiments/measurement_confirmation/robustness_results/fp32-eager-validations.json
    experiments/measurement_confirmation/robustness_results/SHA256SUMS
    experiments/window_interactions/results/paired_controls.csv
    experiments/window_interactions/results/summary.json
    experiments/window_interactions/first_block/results/summary.json
    experiments/window_interactions/prompt_read/results/summary.json
    experiments/window_interactions/visual_access/results/summary.json
    experiments/window_interactions/minimality_restoration/results/summary.json
    experiments/window_interactions/restoration_replica/results/images.csv
    experiments/window_interactions/restoration_replica/results/summary.json
    experiments/visual_access_confirmation/results/summary.json
    experiments/textvqa400/results/2026-11-18/full/summary.json
    experiments/window_groups/results/2026-11-20/main/analysis/summary.json
    experiments/window_groups/results/2026-11-20/probe/probe/summary.json
    ✓ • 2.17s

## Assistant

Il riepilogo generale omette due studi presenti in `experiments`: la baseline su 400 domande e il pilot sui gruppi di finestre. Ho anche verificato una differenza decisiva per il confronto con il paper: il controllo DivPrune locale conserva 284 patch per tutto il decoder, mentre la tabella del paper confronta metodi a budget medio pareggiato.

## Activity

    $ cat experiments/{joint_coding/STATUS,joint_coding/case_followup/STATUS,contextual_removal/RESULTS,window_interactions/first_block/results/RESULTS,window_interactions/prompt_read/results/RESULTS}.md | tail -157; cat experiments/group_interactions/analysis/README.md | head -100; cat experiments/window_groups/README.md | head -80; head -c 1500 experiments/measurement_confirmation/results200/oracle_selections.jsonl; ls experiments/{measurement_confirmation/results200,semantic_groups}; cat experiments/textvqa400/README.md | head -36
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
    
    For the first event at layer 0, the image-weighted group frequency is about
    1.32%, with exploratory interval [0.57%, 2.20%]. This is a group frequency,
    not the fraction of images with any event. The latter observed count is 11/199.
    The bootstrap is not used to report a misleading [0,0] population interval for
    all-zero observed events.
    
    The early H4 magnitude distribution has a long tail: the largest absolute term
    accounts for about **23.5%** of the sum of absolute H4, and the largest 16 terms
    (1% of groups) account for **56.4%**. The median |H4| at layer 0 is only about
    0.0000083 pp, while the 99th percentile is 2.01 pp. An extreme case is useful for
    implementation/interpretation checks but is not representative of this distribution.
    
    ## Threshold sensitivity
    
    Holding joint gain >5 pp and additive excess >2 pp fixed, vary the maximum
    allowed absolute singleton gain. This grid was chosen during post-hoc analysis;
    it does not redefine or overturn the original criterion.
    
    | Boundary | Singleton limit 0.5 pp | Original limit 1 pp | Limit 2 pp | Limit 5 pp |
    |---|---:|---:|---:|---:|
    | 0 | 0 | 0 | 1 | 8 |
    | 8 | 0 | 0 | 1 | 1 |
    | 16 | 0 | 0 | 0 | 0 |
    | 24 | 0 | 0 | 0 | 0 |
    | 28 | 0 | 0 | 0 | 0 |
    
    The negative result is therefore about a particular definition of negligible
    individual contribution, not a threshold-independent absence of interaction.
    Relaxing 'negligible' admits a few early cases; it does not produce a widespread
    late-layer effect on this sample. The one early 2-pp case corresponds to the
    previously selected example, so this is not independent validation of it.
    
    ![Magnitude distribution and post-hoc threshold sensitivity](distribution_sensitivity.png)
    
    The survival curves treat group/depth records descriptively; they are not
    independent-sample statistical estimates. Values below the display floor are
    clipped for log-axis plotting only; statistics use the original numbers.
    
    ## Depth, geometry and response scale
    
    # Window-group interaction pilot
    
    Do groups of paper windows (2×2 patches) kept at an early decoder layer contribute
    more, or less, than the sum of their single windows? Five selection criteria, three
    group sizes, two comparisons, on the 204 TextVQA-400 examples the full model answers
    with score 1. Plan: [`docs/superpowers/plans/2026-11-19-window-groups.md`](../../docs/superpowers/plans/2026-11-19-window-groups.md).
    
    ## Protocol
    
    | Item | Choice |
    |---|---|
    | Examples | 204 score-1 examples of `textvqa400/results/2026-11-18`; reference = generated token ids |
    | Prompt | Original OCR prompt, `vicuna_v1`, as the paper and the 400 baseline |
    | Unit | Paper window: `w = 12r + c` = patches `48r + 2c + {0, 1, 24, 25}` = upstream `get_token_list(2, c+1, r+1)` |
    | Intervention | Before layer K keep only the visual tokens of the kept windows; all text kept; original RoPE positions |
    | Layers K | 0, 1, 2, 4, 8 |
    | Primary comparison | group vs no visual token (the paper's void) |
    | Secondary comparison | context + group vs context; context = top 4 eligible windows by single gain |
    | Eligible windows | padding fraction ≤ 0.5 (LLaVA pads to square); all 144 singles are still measured |
    | Starts | high, median, low (90th percentile) rank of single gain on `p_first` |
    | Criteria | spatial (nearest), similar (cosine to the start at the boundary), diverse (greedy max-min cosine), pertinence (attention of the last prompt token in layer K), random × 5 |
    | Sizes | 2, 4, 8 windows, nested (prefixes of one order), same start for every criterion |
    | Readouts | `p_first` (paper), `lp_first`, `lp_content` (first non-`▁` token), `lp_seq`, `lp_seq_eos`, `tf_match` (all teacher-forced argmax correct) |
    
    Interaction of a group G over base B (empty or the context), for each readout r:
    `excess = [r(B ∪ G) − r(B)] − Σ_w [r(B ∪ {w}) − r(B)]`; `excess_vs_random` subtracts the
    mean excess of the five random groups with the same example, layer, start and size.
    
    ## Files
    
    | File | Role |
    |---|---|
    | `protocol.py` | windows, padding, ranking, group construction, readouts, interaction (no torch) |
    | `prepare.py` | builds `manifest.json` from the 400 baseline (CPU) |
    | `model.py` | model loading, example tensors, decoder prefix, batched teacher-forced suffix, pertinence |
    | `run.py` | one JSONL record per (example, layer); sharding and resume |
    | `probe.py` | numerical and upstream-reproduction checks, margins, time budget |
    | `analyze.py` | per-group metrics and aggregate tables with bootstrap intervals (CPU) |
    | `probe.pbs`, `run.pbs`, `launch.sh` | cluster jobs |
    
    Tests (CPU, no GPU needed): `python3 -m pytest -q experiments/window_groups`.
    
    ## Run on the cluster (repository root, environment of the earlier baselines)
    
    1. **Probe** (≈ 1 h limit): `qsub experiments/window_groups/probe.pbs`.
       Output in `artifacts/window-groups-probe-<job>/`. Check `probe/summary.json`:
       - `failed: 0`. Checks: batched suffix vs `measurement_validity` engine, batch
         invariance, engine vs hooked model, and our `p_first` vs the upstream code path
         (`pruned_config` K + `SIZE/X/Y`) for the void and four windows;
       - `budget`: seconds per example-layer, projected hours, shards, walltime;
       - `context_above_0_9`: how often the context alone already saturates `p_first`
         (if most, reduce `CONTEXT_SIZE` before the main run).
       The job also runs `run.py --limit 1` and `analyze.py` as an end-to-end smoke.
    2. **Main run**: `bash experiments/window_groups/launch.sh artifacts/window-groups-probe-<job>`.
       Refuses to launch if a probe check failed or the budget does not fit 07:59:00.
       Freezes the sources in `artifacts/window-groups-main-<timestamp>/source/` and submits
       one job per shard. Resubmit unfinished shards (they resume) with
       `bash experiments/window_groups/launch.sh --resume <main_dir> <HH:MM:SS>`.
    3. **Analysis** (CPU): `python3 experiments/window_groups/analyze.py <main_dir> --manifest experiments/window_groups/manifest.json`.
       Writes `group_metrics.csv`, `summary.csv/json`, `completeness.json` and, if
       matplotlib is installed, `excess_by_size.png` to `<main_dir>/analysis/`.
    
    ## Record format (`records.jsonl`)
    
    `question_id, layer, reference_ids, width, height, eligible, gains_p_first[144], ranked,
    attention[144], context, skipped, groups[], conditions[], seconds`. Each condition is
    `{windows, logprobs[T+1], argmax_ok[T+1]}` (reference tokens then EOS); each group is
    `{comparison, start_label, start_rank, start_window, criterion, draw, size, windows}`.
    Every distinct window set is evaluated once and shared by all groups that use it.
    
    ## Caveats
    
    - Groups depend on FP16 single gains; they are stored in the records, never recomputed.
    - Teacher forcing reads the model's own answer; there is no free generation.
    - With the OCR prompt the answer can be copied from text, so visual effects may be
      smaller than without OCR (earlier `group_interactions` runs dropped OCR).
    
    ## Results
    
    The [2026-11-20 run](results/2026-11-20/README.md) (probe `558724`, main run `558795`)
    {"question_id": 37770, "image_id": "4e91b1f5869a3a7e", "initial_boundary": false, "layer": 0, "metric": "first_probability", "kind": "question_top", "repeat": 0, "tokens": [4, 373, 430, 467], "generated_text": "J. E. Taylor", "textvqa_score": 0.6, "metric_value": 9.058238121937178e-05}
    {"question_id": 37770, "image_id": "4e91b1f5869a3a7e", "initial_boundary": false, "layer": 0, "metric": "variant_log_weighted_mass", "kind": "diverse", "repeat": 1, "tokens": [177, 394, 435, 478], "generated_text": "J. E. Taylor", "textvqa_score": 0.6, "metric_value": -5.477546549781472}
    {"question_id": 37770, "image_id": "4e91b1f5869a3a7e", "initial_boundary": false, "layer": 0, "metric": "mean_reference_log_probability", "kind": "uniform", "repeat": 0, "tokens": [185, 190, 202, 376], "generated_text": "J. E. Taylor", "textvqa_score": 0.6, "metric_value": -3.1567892202486596}
    {"question_id": 37770, "image_id": "4e91b1f5869a3a7e", "initial_boundary": false, "layer": 0, "metric": "variant_log_mass", "kind": "diverse", "repeat": 1, "tokens": [177, 394, 435, 478], "generated_text": "J. E. Taylor", "textvqa_score": 0.6, "metric_value": -5.176620473167648}
    {"question_id": 38281, "image_id": "78d0ed73c6a97922", "initial_boundary": false, "layer": 0, "metric": "first_probability", "kind": "diverse", "repeat": 0, "tokens": [58, 216, 251, 454], "generated_text": "D'alsace", "textvqa_score": 0.0, "metric_value": 5.728335686635637e-06}
    {"question_id": 38281, "image_id": "78d0ed73c6a97922", "initial_boundaexperiments/measurement_confirmation/results200:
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
    
    experiments/semantic_groups:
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
    ✓ • 566ms

## Activity

    $ cat experiments/window_interactions/PROTOCOL.md | head -55; cat experiments/measurement_confirmation/RESULTS.md | sed -n '44,66p'; cat experiments/measurement_validity/RESULTS.md | head -65; cat experiments/group_interactions/analysis/README.md | head -50; ls experiments/visual_access_confirmation; head -c 250 experiments/window_interactions/restoration_replica/results/images.csv; rg -n 'seed|seme' experiments/{window_interactions,visual_access_confirmation}/PROTOCOL.md; ls experiments */AGENTS.md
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
    PROTOCOL.md
    __pycache__
    analyze_replica.py
    cohort.json
    design_replica.py
    results
    run.pbs
    question,image,fp32_k0,fp32_restored,fp16_k0,fp16_restored,common_k0,common_restored
    36548,00afcdd80ab1ba76,0,0,0,0,[],[]
    36136,0578555cc80e2ecc,0,0,0,0,[],[]
    34752,927895f465fd2bbf,0,0,0,0,[],[]
    36209,abe4d58ef1071f88,0,0,0,0,[],[]
    39442,00e0422e47cexperiments/window_interactions/PROTOCOL.md:7:The pilot uses ten images selected by fixed seed from the completed 200-image confirmation. The first two are the matched precision controls. The main cohort uses positions 201–400 of the previously shuffled, annotation-only 500-image manifest. Only positions 1–200 received confirmation inference. The earlier baseline images are excluded. Each main image has one question and a nonempty canonical reference. Model correctness plays no role in sampling. Preparing the prior 500-image manifest from the official assets also extracts the images for this study.
    experiments/window_interactions/PROTOCOL.md:9:For each image use two seeded uniform orderings of eight distinct windows. Keep the first 2, 4 or 8 windows, and measure each window alone. At boundaries 0, 1, 2, 4, 8, 16 and 20 use the same candidates, empty and full controls. For each ordering also compare its uniform pair with an edge-adjacent partner sampled uniformly around the same first window. A uniform partner can itself be adjacent. At 0, 4 and 8 repeat the uniform pair comparison conditioned on four other random windows. The context is sampled independently of the annotations, disjoint from both families, fixed across layers. Neither control changes the primary population.
    experiments/visual_access_confirmation/PROTOCOL.md:7:Gli esiti coprimari sono lo score TextVQA generato e la massa pesata delle varianti in FP32. Per ogni immagine calcoliamo la perdita da blocco del prompt meno la perdita da blocco della risposta, ossia valore con la sola risposta bloccata meno valore con il solo prompt bloccato. L'ipotesi prevede valori medi positivi su entrambi. Usiamo 20.000 bootstrap appaiati per immagine, seme 2026112102, e intervalli percentili bilaterali individuali al 97,5% (Bonferroni per due esiti, copertura familiare nominale 95%). L'ipotesi è confermata secondo il protocollo se entrambi i limiti inferiori superano zero. Il confronto FP16 sulle stesse 100 immagini è un controllo numerico descrittivo.
    ls: cannot access '*/AGENTS.md': No such file or directory
    experiments:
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
    window_groups
    window_interactions
    ✗ (2) • 1.40s

## Activity

    $ ls experiments/window_interactions; ls experiments/joint_coding/results; head -15 experiments/measurement_validity/RESULTS.md; cat experiments/visual_access_confirmation/PROTOCOL.md | head -10; head -40 experiments/measurement_confirmation/STUDY_SUMMARY.md; ls -a docs; rg -in 'paper|192|55\.9' experiments/textvqa200/README.md; head -c 400 experiments/window_interactions/cohort.json; head -c 400 experiments/textvqa400/subset.json; head -2 experiments/window_interactions/results/curves.csv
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
    SHA256SUMS
    fp16-eager-analysis.json
    fp16-eager-audit.json
    fp16-eager-complete.json
    fp16-eager-config.json
    fp16-eager-events.json
    fp16-eager-groups.jsonl
    fp32-eager-analysis.json
    fp32-eager-audit.json
    fp32-eager-complete.json
    fp32-eager-config.json
    fp32-eager-events.json
    fp32-eager-groups.jsonl
    main-analysis.json
    main-audit.json
    main-complete.json
    main-config.json
    main-events.json
    main-groups.jsonl
    numerical-comparison.json
    repair.json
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
    # Replica del confronto tra lettura visiva del prompt e della risposta
    
    Usiamo tutte le 100 immagini delle posizioni 401–500 del manifest TextVQA precedentemente mescolato, una domanda per immagine, con OCR. Le prime 200 sono servite alla conferma sulla metrica e le successive 200 allo studio delle finestre. I 214 esempi a livello di immagine esclusi a monte coprono le coorti di baseline ed esplorazione. La regione riservata del manifest era stata preparata con le annotazioni, prima delle inferenze. Includiamo ogni domanda indipendentemente da correttezza del modello, formato della risposta ed esito dei controlli vuoti. Numerosità fissa e nessun arresto anticipato basato sui risultati.
    
    Prima del blocco 1 rimuoviamo tutte le 576 patch e, nel blocco 0, incrociamo la disponibilità delle chiavi visive per il prompt e per i token della risposta. Un quinto braccio rimuove fisicamente tutte le patch prima del blocco 0. Modello, OCR, 128 token massimi di generazione greedy, posizioni RoPE e punteggi pesati delle varianti con EOS seguono il pilot. La misura include anche risposte che ottengono zero. [Protocollo del pilot](../window_interactions/visual_access/PROTOCOL.md)
    
    Gli esiti coprimari sono lo score TextVQA generato e la massa pesata delle varianti in FP32. Per ogni immagine calcoliamo la perdita da blocco del prompt meno la perdita da blocco della risposta, ossia valore con la sola risposta bloccata meno valore con il solo prompt bloccato. L'ipotesi prevede valori medi positivi su entrambi. Usiamo 20.000 bootstrap appaiati per immagine, seme 2026112102, e intervalli percentili bilaterali individuali al 97,5% (Bonferroni per due esiti, copertura familiare nominale 95%). L'ipotesi è confermata secondo il protocollo se entrambi i limiti inferiori superano zero. Il confronto FP16 sulle stesse 100 immagini è un controllo numerico descrittivo.
    
    Riportiamo anche livelli assoluti per tutti i bracci, confronti con il caso ordinario, risposte identiche e chiusura rispetto alla rimozione fisica al layer 0. Le differenze di sequenza e di massa per immagine sono ispezionate, comprese le generazioni troncate. Il run verifica maschere, cache, primo token, completezza delle condizioni, score ufficiale e ricostruzione della massa dalle probabilità salvate. Nessuna esclusione successiva all'inferenza.
    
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
    .
    ..
    superpowers
    head: cannot open 'experiments/window_interactions/cohort.json' for reading: No such file or directory
    {
      "count": 400,
      "seed": 20261114,
      "population": 5000,
      "criterion": "random.Random(seed).sample(range(population), count), sorted source indices; no filtering by outcomes; first 200 draws equal the textvqa200 sample",
      "source_sha256": "9f60db6fb89e369263ed676dc26b48d00d4a462e73f0930c09d23394e9dcf3a3",
      "annotation_sha256": "4ceb5aadc1a41719d0a3e4dfdf06838bcfee1db569a9a65ee67d31c99893081dkind,size,metric,layer,statistic,mean,lo,hi
    adjacent,2,first_probability,0,gain,0.014131380641029588,0.006200514047120639,0.02371934805055504
    ✓ • 495ms

## Activity

    $ python3 - <<'PY'
        import json,csv,collections,pathlib
        P=pathlib.Path('experiments')
        for f in ['window_interactions/cohorts.json','textvqa400/subset.json','visual_access_confirmation/cohort.json','window_interactions/restoration_replica/cohort.json']:
         j=json.load(open(P/f));print(f,[(k,type(v).__name__,len(v) if isinstance(v,(dict,list)) else '') for k,v in j.items()][:35])
         if 'main' in j: print(str(j['main'])[:160])
        d=collections.defaultdict(dict)
        for r in map(json.loads,open(P/'measurement_confirmation/results200/oracle_selections.jsonl')):
         if r['layer']==0:d[r['image_id']][r['metric']]=r['textvqa_score']
        v=[r['variant_log_weighted_mass']-r['first_probability'] for r in d.values()];print(len(v),sum(v)/len(v),[sum(1 for a in v if (a>0)-(a<0)==i) for i in (1,0,-1)])
        PY
        cat experiments/window_interactions/prompt_read/results/RESULTS.md | head -12; rg -n 'failed|abort|partial|incomplete|cancel|fallit' experiments/{contextual_removal,measurement_validity,measurement_confirmation,window_interactions}/*STATUS* | tail -20; rg -n 'padding|41/200' experiments/semantic_groups/RESULTS.md
    window_interactions/cohorts.json [('parent_sha256', 'str', ''), ('pilot_image_ids', 'list', 10), ('main_image_ids', 'list', 200), ('manifests', 'dict', 22)]
    textvqa400/subset.json [('count', 'int', ''), ('seed', 'int', ''), ('population', 'int', ''), ('criterion', 'str', ''), ('source_sha256', 'str', ''), ('annotation_sha256', 'str', ''), ('subset_sha256', 'str', ''), ('textvqa200_subset_sha256', 'str', ''), ('unique_images', 'int', ''), ('overlap_textvqa20_question_ids', 'list', 1), ('examples', 'list', 400)]
    visual_access_confirmation/cohort.json [('parent_sha256', 'str', ''), ('manifest_sha256', 'str', ''), ('excluded_prior_images', 'int', ''), ('questions', 'list', 100), ('images', 'list', 100)]
    window_interactions/restoration_replica/cohort.json [('seed', 'int', ''), ('available', 'int', ''), ('excluded', 'int', ''), ('source_sha256', 'str', ''), ('annotation_sha256', 'str', ''), ('prior_sha256', 'dict', 11), ('examples', 'list', 100)]
    200 0.0585 [13, 187, 0]
    # Lettura del prompt nel primo blocco
    
    Sulle sette immagini selezionate, 0/22 combinazioni in FP32 e 0/22 in FP16 sono minime dopo aver impedito ai token del prompt di leggere le finestre della combinazione. Il gruppo è minimo se migliora lo score TextVQA del vuoto e tutti i sottoinsiemi propri ottengono al massimo lo score del vuoto.
    
    La massa misura la probabilità aggregata delle varianti di risposta pesate con i crediti TextVQA. Il guadagno è la differenza tra massa del gruppo e massa del vuoto nello stesso braccio.
    
    | Precisione | Maschera | Massa nel vuoto (%) | Massa del gruppo (%) | Guadagno (pp) | Eccesso sulla somma (pp) | Gruppi minimi su 22 |
    |---|---|---:|---:|---:|---:|---:|
    | fp32 | Ordinaria | 15.864 | 25.227 | 9.362 | 0.761 | 0 |
    | fp32 | Finestre bersaglio | 15.923 | 25.241 | 9.318 | 0.686 | 0 |
    | fp32 | Finestre di controllo | 15.909 | 25.283 | 9.374 | 0.685 | 0 |
    | fp16 | Ordinaria | 15.857 | 25.236 | 9.380 | 0.725 | 0 |
    rg: experiments/contextual_removal/*STATUS*: IO error for operation on experiments/contextual_removal/*STATUS*: No such file or directory (os error 2)
    rg: experiments/window_interactions/*STATUS*: IO error for operation on experiments/window_interactions/*STATUS*: No such file or directory (os error 2)
    experiments/measurement_confirmation/STATUS.md:20:  It was cancelled at 23:43:33 CET, before starting, and cancellation was verified
    109:A CPU SentencePiece audit of all 200 frozen references finds **41/200** begin
    117:Each flagged quartet contains **three patches entirely in square padding** and
    119:vertical padding is 128 pixels on each side before square resizing. The two
    123:in padding, versus **24.5%** for uniform and **26.9%** for question-diverse.
    126:image content. However, CLIP patch representations are contextual: padding-region
    127:tokens can carry information from the image, so geometric padding is not proof
    ✓ • 226ms

## Activity

    $ python3 - <<'PY'
        import json, pathlib
        p=pathlib.Path('experiments')
        j=json.load(open(p/'textvqa400/subset.json')); print(j['unique_images'],j['examples'][0].keys()); a={x['image_id'] for x in j['examples']}
        for f,k in [('window_interactions/cohorts.json','main_image_ids'),('visual_access_confirmation/cohort.json','images')]:
         s=set(json.load(open(p/f))[k]);print(len(a&s))
        s={json.loads(r)['image_id'] for r in open(p/'measurement_confirmation/results200/oracle_selections.jsonl')};print(len(s&a))
        PY
        cat experiments/measurement_validity/RESULTS.md | sed -n '16,35p'; cat experiments/semantic_groups/RESULTS.md | sed -n '58,78p'; cat experiments/window_interactions/visual_access/results/RESULTS.md | head -20; rg -n 'DivPrune|192' experiments/textvqa200/RESULTS.md | tail -8; rg 'SHA|commit' UPSTREAM.md
    393 dict_keys(['source_index', 'question_id', 'image_id', 'image_sha256', 'prompt', 'in_textvqa200'])
    11
    7
    9
    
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
    90:| Random seed 1 vs DivPrune | 1 | 7 | 192 | -2.65 |
    91:| Random seed 2 vs DivPrune | 4 | 5 | 191 | -0.85 |
    93:For question 35047 the full model answered `TEMPER`, DivPrune answered `Temper`
    95:question 35526 the full/DivPrune answers normalize to `8z62131` (score 1.0), while
    110:- identical first-stage DivPrune indices for the control and three random seeds;
    121:stage introduces a further loss after DivPrune. This differs from the ordering
    126:made. DivPrune-only and two-stage methods also have different compute budgets.
    135:needs about 11.20 minutes of inference; DivPrune about 10.96 minutes; each
    | Upstream commit date | `2026-05-27T21:33:24+08:00` |
    The import copies every tracked file from the commit above, preserving file
    Future PruKen changes should be recorded in separate commits, with modification
    ✓ • 1.07s

## Activity

    $ sed -n '116,131p' experiments/textvqa200/RESULTS.md; head -38 experiments/joint_coding/PROTOCOL.md; head -19 experiments/measurement_confirmation/PROTOCOL.md; ls artifacts/window-{prompt-read,first-block,subsets,restoration,visual-access}; ls experiments/window_interactions/restoration_replica/results; cat experiments/group_interactions/analysis/README.md | tail -35; cat experiments/measurement_validity/STATUS.md | head -35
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
    
    For each group G, let f(S) be a scalar response to retaining subset S of its visual
    tokens from the intervention boundary onward. Export:
    
    # Frozen confirmation protocol
    
    Version 1; frozen before viewing any outcome on the new sample. This extends
    the 40-image calibration, not the paper's exact sequence experiment. Primary
    purpose: compare answer-utility measurements under unchanged official OCR prompts
    and retain-only visual interventions. This is not a deployable pruning algorithm.
    
    ## Population and selection
    
    Exclude every image in the previous TextVQA-20 and TextVQA-200 manifests; all
    subsequent explorations used those images. Among remaining validation images,
    choose the lowest native question ID per image. Exclude images where that
    question's canonical normalized reference is empty (there is no first target
    token); record all such exclusions before sampling. This data-only eligibility
    rule was added during preparation when the empty-reference assertion triggered,
    before any new-image inference or sample manifest was frozen. Uniformly sample 500 distinct
    images with Python RNG seed 2026111702, keeping random order. The first 200 form
    a nested uniform fallback sample, chosen only by scheduler/runtime availability,
    never by outcomes. Do not balance target strata or remove difficult examples.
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
    RESULTS.md
    contrasts.csv
    images.csv
    summary.json
    
    ```bash
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    export MPLCONFIGDIR="$PWD/artifacts/matplotlib-cache"
    artifacts/analysis-env/bin/python experiments/group_interactions/test_sizes.py
    artifacts/analysis-env/bin/python experiments/group_interactions/analyze_sizes.py \
      artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/results \
      --output artifacts/groups-noocr-explore-530826.hpc3-head1.unitn.it/size_analysis \
      --bootstrap 5000 --seed 20261116
    ```
    
    To create an isolated environment on a fresh machine:
    
    ```bash
    python3 -m venv artifacts/analysis-env
    artifacts/analysis-env/bin/python -m pip install -r experiments/group_interactions/analysis/environment.txt
    ```
    
    No new GPU computation, commit or push was performed. The CPU tests check exact
    subset averaging and additive, pair-driven and pure-four-way response functions.
    
    ## Decision
    
    The data justify reporting a **distributional result**: sampled early groups
    sometimes exhibit substantial nonadditivity, but an average superadditive rescue
    from size 1 to 4 is not established, and late probability-scale effects are small.
    They do not presently justify a new group-preserving pruning method.
    
    The next most informative experiment would test sensitivity of the matched
    intervention/response measurement (e.g. full-answer dependence or controlled
    background-token contexts) on a fixed calibration sample, then confirm a specific
    hypothesis on new image-disjoint data. A larger-group experiment remains possible
    but should test a declared hypothesis rather than repeatedly searching for a
    favorable extreme. Inspecting an extreme is useful for checking mechanisms and
    artifacts; it cannot replace the population-level analysis above.
    # Status — 2026-11-16
    
    - Appendix 12 audit completed against imported source: no identifiable sequence
      evaluation implementation found in the pinned snapshot; explicit operational
      metrics documented, no exact sequence-replication claim.
    - Frozen 40-image calibration sample (20 initial-boundary / 20 other) and one
      separate known diagnostic. Same candidates and five depths. Main 17,770 conditions.
    - Three CPU protocol tests passed; Python and shell syntax checks passed.
    - First technical probe `535821`: stopped on FP16 cached-vs-parallel teacher
      probability difference 0.0036915 at `size1_cached_teacher_step1` (max logit
      0.015625). No completed main or semantic comparison produced. Failure retained.
    - Retry probe **535843.hpc3-head1.unitn.it** completed with PBS exit 0, walltime
      3m28s on `hpc3-g05-n02`. FP16 eager and FP32 eager teacher controls: 68 conditions
      each; five-image FP16 generation probe: 458 conditions, all audited.
      FP16 eager has 5 probability-bound warnings, FP16 FlashAttention has 3;
      FP32 has none. Strict FP32 cache/parallel max errors: 4.1962e-5 logits and
      5.1260e-6 target probability (0.000513 pp). No generated probe answer hit the cap.
    - Matched FP32-eager vs FP16-eager first-probability differences reach **1.1497 pp**
      on these 68 conditions; FP16 eager vs FlashAttention reaches 0.2124 pp. These
      are local observations, not a universal error bound; do not hide them as zero.
    - Measured primary probe mean 0.16914 s/condition, linear main-work projection
      3,005.67s (~50min); twice that plus 10min startup is ~110min. Main PBS request
      reduced to **2h**, with an explicit probe-readiness check.
    - Main calibration **536201.hpc3-head1.unitn.it** **completed**, exit 0,
      48m47s on `hpc3-g05-n01` (H100), 40 calibration images plus the separate
      known case, all five depths, 17,770 conditions. CPU audit rerun successfully;
      no truncated generation. Full-retention outputs invariant across boundaries.
    - Post-run image-paired analysis, selected answers, group effects, numerical
      diagnostics and depth plots are in `calibration_results/`; interpretation and
      repeat commands are in [RESULTS.md](RESULTS.md). Large early marker-probability
      gains do not establish answer utility. Nine other-token full-model answers
      differ from the target only by case and receive full TextVQA credit. The known
      case still flags on first-token probability but generates wrong answers.
    - No new GPU experiment submitted during analysis. A new image-disjoint
      confirmation should follow a frozen metric/answer-variant protocol.
    ✓ • 1.85s

## Assistant

## 1. Sintesi in 5 righe

1. **Paper.** Wang et al. misurano quanto una regione visiva, conservata da sola a un dato layer, cambi la probabilità del primo token corretto. Il segnale si attenua in profondità e il pruning casuale diventa competitivo. [Paper, §3.2, Figg. 1, 4, 7–9](https://arxiv.org/html/2512.07580v2)
2. **Repository.** Su 200 immagini nuove, scegliendo fra gli stessi sei quartetti di patch, la probabilità pesata delle risposte accettate porta lo score TextVQA dal **41,10% al 46,95%**, **+5,85 punti** con IC 95% **[+2,85, +9,30]**. Entrambi i selettori conoscono le annotazioni. [Run 538449, confronto primario](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md)
3. **Repository.** Su altre 200 immagini, a K0 otto finestre migliorano la risposta dove nessuna finestra singola la migliora in **14/200 immagini**. Eppure il loro guadagno medio di massa è **3,91 punti sotto** la somma dei guadagni individuali. [Studio finestre, tabella per dimensione](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md)
4. **Repository.** La transizione di profondità prespecificata resta **irrisolta**. In una replica prospettica, bloccare la lettura visiva precoce del prompt ripristina la minimalità dello stesso gruppo in entrambe le precisioni su **1/100 immagini**, IC 95% **[0,18%, 5,45%]**. [Bande simultanee](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/results/simultaneous_band.csv) · [Replica](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/RESULTS.md)
5. **Deduzione per l’orale.** La storia più difendibile è che **la misura scelta cambia quali patch sembrano utili, e alcune risposte richiedono combinazioni di regioni**. La frequenza osservata dipende dai gruppi cercati, dal contesto conservato e dall’esito misurato. [Protocollo di selezione](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/PROTOCOL.md) · [Protocollo delle finestre](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md)

## 2. Premesse e domande di ricerca

**Paper.** Il confronto fondamentale conserva tutto il testo e, da una certa profondità in poi, una sola unità visiva oppure nessuna. La differenza nella probabilità del primo token della risposta di riferimento è la sua *visual token information*. Gli autori associano l’attenuazione del segnale alla competitività del pruning casuale in profondità e mostrano che il profilo varia con task e modello. L’Appendice 12 considera anche una misura lungo la sequenza. Nel codice importato si identifica con precisione il percorso del primo token e delle finestre 2×2. Restano indeterminati alcuni dettagli necessari a replicare esattamente la misura di sequenza della Fig. 14. [Paper, §§3.2, 4.1–4.3 e App. 12](https://arxiv.org/html/2512.07580v2) · [Audit del codice upstream](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md)

**Progetto.** Ci sono tre domande sperimentalmente distinte.

| Domanda | Confronto che può rispondere |
|---|---|
| **D1.** Quale misura sceglie le patch che fanno generare una risposta migliore? | A parità di immagine, prompt, candidati e numero di patch, cambiare soltanto la regola di selezione. Valutare poi la risposta greedy con lo scorer ufficiale. [Protocollo](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/PROTOCOL.md) |
| **D2.** Un gruppo può correggere una risposta anche quando nessun membro ci riesce da solo? L’effetto persiste in profondità? | Per gli stessi gruppi misurare vuoto, singoli e insieme. Valutare separatamente lo score generato e l’eccesso sulla somma dei singoli, a più layer. [Protocollo](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md) |
| **D3.** La possibilità del prompt di leggere l’immagine nel primo blocco cambia quali gruppi sono ancora necessari al blocco successivo? Quanto spesso accade? | Seguire gli stessi ID a K0 e K1, bloccare selettivamente l’attenzione, verificare tutti i sottoinsiemi rilevanti e contare gli eventi per immagine su una coorte fissata prima dell’inferenza. [Protocollo della replica](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/PROTOCOL.md) |

**Distinzione da spiegare alla commissione.** Una *patch* è una delle 576 posizioni visive di LLaVA. Una *finestra* contiene quattro patch 2×2. K0 significa prima del primo blocco del decoder, K1 dopo che il primo blocco ha elaborato l’immagine. Il «vuoto a K1» può quindi contenere evidenza visiva negli stati testuali e nelle cache precedenti. Per un esito \(F\), il guadagno è \(F(G)-F(\varnothing)\). L’eccesso additivo sottrae da questo guadagno la somma dei guadagni individuali. La complementarietà **nella generazione** richiede invece che il gruppo migliori lo score del vuoto e nessun singolo lo migliori. Una risposta può cambiare anche con eccesso additivo negativo. [Definizioni e intervento](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md) · [Gestione delle cache](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md)

## 3. Tabella degli esperimenti

Tutte le righe riguardano **LLaVA-1.5-7B, TextVQA validation**. Uso `P1` per la probabilità del primo token di riferimento, `M` per la massa delle varianti annotate deduplicate, terminate con EOS e pesate per il credito ufficiale, `S` per lo score TextVQA della risposta generata. I guadagni sono in punti percentuali della rispettiva metrica. Il prompt contiene l’OCR ufficiale salvo indicazione. Le righe 3–9 riusano il campione di 200 domande su 199 immagini. Le cinque profondità di quelle esplorazioni sono K0/8/16/24/28. Dove è indicata una singola run principale, gruppi, layer e sottoinsiemi sono misure ripetute sulle stesse immagini. [Baseline e ambiente](/home/jacopo.grassi/advCV/PruKen/experiments/textvqa200/RESULTS.md) · [Metriche](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/PROTOCOL.md)

| ID | Obiettivo | Setup chiave | Metrica | Risultato con fonte | Categoria | Motivazione |
|---|---|---|---|---|---|---|
| 1 | Verificare la pipeline | Prime 20 domande, full e DivPrune+Random, seed 0/1/2, 80 risposte | S | Full 41,0%, pruning 51,5/46,5/46,5%. [514037](/home/jacopo.grassi/advCV/PruKen/experiments/textvqa20/RESULTS.md) | Rimovibile | Utile per validare offset, scorer e conteggi. Il campione ordinato è troppo piccolo per classificare i metodi. |
| 2 | Isolare il costo della seconda rimozione | 200 domande campionate con seed 20261114. Cinque run: full 576, DivPrune 284, poi 284→38 a K20 con tre seed | S, latenza, memoria | 56,10%, 53,25%, 51,42% medio. Secondo stadio −1,83 pp. Full 134,34 ms/domanda, due stadi 132,89–134,48. [524559, tabella per seed](/home/jacopo.grassi/advCV/PruKen/experiments/textvqa200/RESULTS.md) | Di supporto | Baseline utile per le domande su costo e prestazioni. Il confronto locale misura l’effetto di togliere altre patch. |
| 3 | Cercare coppie deboli da sole ma forti insieme | 16 coppie per domanda, vicine/disperse, vuoto e singoli, una run | P1, interazione \(J\) | 0/16.000 coppia-layer con entrambi i guadagni assoluti <1 pp, guadagno congiunto >5 e \(J>2\). A K0 massimo \(J=11,28\) con singoli già utili. [530759](/home/jacopo.grassi/advCV/PruKen/experiments/token_interactions/RESULTS.md) | Di supporto | Spiega perché la definizione di evento conta. Il denominatore include cinque misure degli stessi candidati. |
| 4 | Cercare effetti di ordine superiore | Senza OCR, otto quartetti locali/dispersi per domanda, tutti i 16 sottoinsiemi, una run | P1, eccesso, termine di quarto ordine | 0/8.000 quartetto-layer ai criteri fissati, anche col criterio più restrittivo su tutti i sottoinsiemi. [530826](/home/jacopo.grassi/advCV/PruKen/experiments/group_interactions/RESULTS.md) | Di supporto | Controllo esaustivo entro ciascun quartetto. La differenza dalla riga 3 comprende sia numerosità sia OCR. |
| 5 | Separare numerosità e superadditività | Rianalisi CPU di 4, tutti i sottoinsiemi di pari taglia | Guadagno P1, eccesso | A K0, da uno a quattro membri, +0,44/+0,83/+1,22/+1,57. Eccesso del quartetto −0,18, IC 95% [−0,43, +0,03]. [Analisi per taglia](/home/jacopo.grassi/advCV/PruKen/experiments/group_interactions/analysis/README.md) | Di supporto | Fa vedere direttamente come un gruppo più utile possa restare compatibile con additività. |
| 6 | Confrontare criteri di scelta delle patch | Senza OCR, due quartetti per criterio: uniforme, locale, simile, diverso. Una run | Guadagno ed eccesso P1 | A K0 diversi +4,63 contro uniformi +1,58. Differenza appaiata +3,05 [1,54, 4,91], eccesso dei diversi −1,55. [530920](/home/jacopo.grassi/advCV/PruKen/experiments/representation_groups/RESULTS.md) | Di supporto | La diversità seleziona singoli utili. L’esito riguarda la probabilità del target. |
| 7 | Verificare sensibilità all’OCR | Una seconda run con gli stessi ID di patch e immagini di 6, OCR nel prompt | Guadagno ed eccesso P1 | Diversi +4,29 contro uniformi +1,38 a K0, eccesso −1,38. [531007](/home/jacopo.grassi/advCV/PruKen/experiments/representation_groups_ocr/RESULTS.md) | Di supporto | Buon controllo appaiato del prompt. Le immagini coincidono con quelle del confronto originale. |
| 8 | Cercare gruppi legati alla domanda o a una parola | Una run con selezione per attenzione, attenzione e diversità, stessa parola OCR. Per quest’ultimo confronto 89 immagini eleggibili | P1, eventi a soglia | K0, attenzione +5,79 contro uniforme +1,38. A parità delle 89 immagini, stessa parola +1,64 contro +1,54. Due eventi per attenzione sulla stessa immagine. [533941](/home/jacopo.grassi/advCV/PruKen/experiments/semantic_groups/RESULTS.md) | Problematico | Escludere l’interpretazione semantica dei due eventi. Il target è un marcatore di formato e la selezione privilegia il padding. |
| 9 | Ispezionare target e geometria | Audit CPU delle annotazioni e dei gruppi di 8 | Token iniziale, centri nel padding | 41/200 riferimenti iniziano con `▁`. Nel padding cade il 50,4% dei centri selezionati per attenzione, contro il 24,5% uniforme. [Audit, sezioni su tokenizzazione e padding](/home/jacopo.grassi/advCV/PruKen/experiments/semantic_groups/RESULTS.md) | Di supporto | Identifica un confondente concreto. Una posizione di padding può comunque avere una rappresentazione contestualizzata. |
| 10 | Calibrare P1 contro la risposta | Una run su 40 immagini già esplorate, 20 per tipo di token iniziale, più il caso 38048 separato. Sei quartetti, cinque profondità | P1, likelihood di sequenza, S | Nel sottogruppo `▁`, attenzione a K0 dà +28,46 pp P1 e 0,00 pp S, IC dello score [−20, +20]. Nel caso 38048 entrambi i quartetti segnalati ottengono zero. [536201](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_validity/RESULTS.md) | Di supporto | Ottimo esempio didattico del problema di misura. La stratificazione artificiale impedisce di stimarne la frequenza naturale. |
| **11** | **Verificare quale misura selezioni il quartetto migliore** | **200 immagini nuove, una domanda per immagine, una run FP16. Stessi sei quartetti, due uniformi, due diversi, due per attenzione. Primario a K0** | **S del gruppo scelto con P1 o M** | **41,10% contro 46,95%. +5,85 [2,85, 9,30], 13 migliorano, 187 pari, 0 peggiorano. Vuoto 31,45%, migliore dei sei secondo S 47,60%, full 64,05%.** [538449](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md) | **Essenziale** | Togliendolo cade D1: è il confronto primario su immagini nuove con esito generato, budget di patch e candidati identici. |
| 12 | Capire quali componenti cambino la selezione | Rianalisi post hoc delle stesse generazioni di 11, nessuna nuova inferenza | S selezionato | P1 41,10%, sequenza canonica 43,95%, con EOS 44,95%, con iniziale maiuscola 46,80%, completo 46,95%. Tutte le varianti senza pesi 45,90%. [Ablation e contrasti appaiati](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/ABLATIONS.md) | Di supporto | Previene l’attribuzione dell’intero guadagno alla semantica della sequenza. Gli intervalli dei componenti sono esplorativi. |
| 13 | Verificare sensibilità numerica di 11 | 20 immagini scelte per ID, separatamente i 13 miglioramenti noti. FP16 FlashAttention, FP16 eager, FP32 eager | S e stabilità della scelta | Sulle 20, differenza di score nulla in tutti i profili. Dei 13 miglioramenti, 12 restano in FP32, uno diventa pari. [539989](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/STUDY_SUMMARY.md) | Di supporto | Riduce il dubbio di un puro artefatto FP16. Il sottocampione dei miglioramenti è selezionato sull’esito. |
| 14 | Cercare complementarietà nella risposta | 20 immagini già studiate, sei quartetti, tutti i sottoinsiemi, cinque layer. Profilo principale e controlli numerici su quattro immagini | S, M, P1 | A K0 8/120 quartetti su quattro immagini migliorano S senza singoli migliorativi. Nessun evento agli altri layer. [541535, completamento ed export recuperato](/home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/STATUS.md) | Di supporto | Evidenza di esistenza in un pilot. La riga 18 affronta la domanda su immagini nuove. |
| 15 | Trovare il minimo sufficiente nei casi positivi | Rianalisi FP16 degli otto quartetti di 14 | Cardinalità per raggiungere S del quartetto | In sei casi basta una coppia, in due serve una tripla. [Analisi dei sottoinsiemi](/home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/case_followup/ORIGINAL_FINDINGS.md) | Di supporto | Dimostra perché osservare un quartetto efficace non implica che servano tutte e quattro le patch. |
| 16 | Verificare gli eventi di 14 in altre precisioni | Quattro immagini selezionate sull’esito, tutti i 24 quartetti candidati, 351 condizioni per profilo eager FP16/FP32 | S, eventi, cardinalità | Persistono 8/8 eventi in FP16 eager e 7/8 in FP32. *Absinthe* richiede ancora una tripla. [543173, sezione Completion](/home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/case_followup/STATUS.md) | Di supporto | Distingue i casi stabili da un caso che perde la risposta corretta. |
| 17 | Trasferire la misura alla rimozione da un contesto ricco | 20 immagini riusate, sei quartetti, contesti DivPrune da 72/144 patch, K0/20, una run V100 FP16 eager | S dopo rimozione, danno congiunto | Primario K20/144: entrambi i selettori 60,50%, uniforme 59,33%. Scelte diverse su 14/20, identico S su 20/20. Solo 1/20 ha score diversi fra i sei candidati. [550693, 8.320 condizioni](/home/jacopo.grassi/advCV/PruKen/experiments/contextual_removal/RESULTS.md) | Problematico | Corretto riportare il pareggio osservato. Per distinguere le regole serve un disegno con sufficiente variazione dello score. |
| **18** | **Verificare complementarietà, taglia e profondità su finestre** | **200 immagini nuove, due gruppi casuali annidati di 2/4/8 finestre, K0/1/2/4/8/16/20. Vuoto, singoli, pieno, controlli adiacenti e di contesto. Una coorte in 20 shard** | **Media di \(\max(J,0)\) per coppie, M e S per taglia** | **K0: eventi su 3/8/14 immagini su 200 per 2/4/8 finestre. Con otto, +11,13 pp M, eccesso −3,91 [−6,77, −1,44], +8,80 pp S. A K20 zero eventi per ogni taglia. Orizzonte irrisolto.** [554731–554751](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md) | **Essenziale** | Togliendolo cade il confronto su una coorte non selezionata per esito fra utilità delle singole finestre, guadagno del gruppo e profilo di profondità. |
| 19 | Trovare quante finestre servono nei casi di 18 | 15 gruppi positivi FP16 su 14 immagini, 256 sottoinsiemi ciascuno, FP16/32 | S, cardinalità minima per migliorare | Su sette immagini servono almeno tre finestre in entrambi i profili: quattro casi da tre, due da quattro, uno da cinque. In FP32 persistono 14/15 eventi. [Tabella per domanda](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/minimal_subsets/results/RESULTS.md) | Di supporto | Risposta diretta all’obiezione «forse basta sempre una coppia». I casi erano selezionati in FP16. |
| 20 | Seguire gli stessi minimi oltre il blocco 0 | 22 combinazioni sulle sette immagini di 19, stessi ID e sottoinsiemi, K0/K1, FP16/32 | Minimalità e S del vuoto | 22→0 combinazioni minime. Tre migliorano ancora ma anche un sottoinsieme migliora. In 3/7 immagini il vuoto K1 ha già credito pieno. [Contrasti per domanda](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/first_block/results/RESULTS.md) | Di supporto | Rivela un meccanismo alternativo alla scomparsa del segnale: cambia anche il termine di confronto. |
| 21 | Isolare la lettura delle regioni bersaglio | Stessi 22 gruppi, maschera bersaglio, controllo traslato, lettura ordinaria, FP16/32 | Minimalità, M | Con lettura delle sole regioni bersaglio bloccata 0/22 minimi a K1. Guadagno bersaglio meno controllo −0,057 pp M in FP32. [Tabella delle maschere](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/prompt_read/results/RESULTS.md) | Rimovibile | Controllo ristretto alle finestre scelte. Togliendolo restano i test diretti dell’accesso all’intera immagine. |
| 22 | Distinguere accesso del prompt e della risposta | Sette casi selezionati, accesso a tutte le chiavi visive incrociato nel blocco 0, rimozione a K1 e controllo di rimozione a K0, FP16/32 | S, M, sequenza | Bloccare il prompt porta S da 42,86% a 8,57%. Bloccare solo la risposta conserva le sette sequenze. [Risposte dei singoli casi](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/visual_access/results/RESULTS.md) | Di supporto | Fa capire l’intervento. Per la sua grandezza media va preferita la replica 23. |
| 23 | Replicare il confronto dei percorsi visivi | 100 immagini fissate prima dell’inferenza, cinque condizioni per immagine in FP32 e FP16. Due esiti coprimari FP32 | Perdita da blocco prompt meno perdita da blocco risposta | **M +8,54 pp [4,58, 13,01], S +2,80 pp [−5,70, 11,60]**, IC individuali 97,5%. Criterio congiunto insoddisfatto. [Replica, tabella coprimaria](/home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/results/RESULTS.md) | Di supporto | Importante risposta di riserva sul meccanismo. Stima un effetto medio di percorso, diverso dal ripristino di un gruppo specifico. |
| 24 | Tentare il ripristino della minimalità a K1 | Stessi 22 gruppi su sette casi, tutti i sottoinsiemi, prompt ordinario o bloccato nel blocco 0, FP16/32 | Ripristino concorde della minimalità | 0/22 minimi ordinari, 5/22 ripristinati su 2/7 immagini. Quattro gruppi appartengono alla stessa immagine. [Contrasti per immagine](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/minimality_restoration/results/RESULTS.md) | Di supporto | Motiva la replica. Usare 5/22 come frequenza generale introdurrebbe selezione sull’esito e pseudoreplicazione. |
| **25** | **Stimare la frequenza di ripristino su immagini nuove** | **100 immagini, seed 2026112103, due gruppi casuali di otto finestre, ricerca dei minimi di almeno tre a K0, stessi ID a K1 ordinario/bloccato, FP32 e FP16, otto shard** | **Immagini con almeno un ripristino concorde, IC Wilson** | **35 minimi K0 comuni su otto immagini. Un solo gruppo ripristinato: 1/100 complessivo [0,18%, 5,45%], 1/8 condizionale [2,24%, 47,09%].** [Protocollo](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/PROTOCOL.md) · [Esiti](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/RESULTS.md) | **Essenziale** | Togliendolo cade la stima prospettica di D3. Resterebbero solo casi scelti perché già interessanti. |
| 26 | Ampliare la baseline per scegliere esempi a credito pieno | 400 domande, 393 immagini, stesso seed di 2, una run full. Le 200 domande di 2 sono incluse | S, accordo delle risposte | S 57,08%, 204/400 a credito pieno. Identiche 200/200 risposte condivise. [551315](/home/jacopo.grassi/advCV/PruKen/experiments/textvqa400/results/2026-11-18/README.md) · [Manifest](/home/jacopo.grassi/advCV/PruKen/experiments/textvqa400/subset.json) | Di supporto | Verifica di ripetibilità e provenienza della coorte 27. L’annidamento impedisce di sommare 400 e 200 come campioni indipendenti. |
| 27 | Confrontare modi di costruire gruppi di finestre | Solo i 204 esempi full a credito pieno di 26. K0/1/2/4/8, taglie 2/4/8, avvio per rango, geometria/similarità/diversità/attenzione o cinque estrazioni casuali. Vuoto o contesto top-4, una run FP16 | Sei letture teacher-forced sulla risposta del full, incluso P1 | 165.240 gruppi. K0, avvio ad alto guadagno, taglia 8: spaziali/per attenzione con guadagno P1 0,36–0,39 contro somma dei singoli 0,91–0,92, eccesso circa −0,53 in scala 0–1. [558795, risultati](/home/jacopo.grassi/advCV/PruKen/experiments/window_groups/results/2026-11-20/README.md) · [Criteri](/home/jacopo.grassi/advCV/PruKen/experiments/window_groups/README.md) | Problematico | Valido come descrizione condizionata al successo del full e al rango iniziale. Escluderlo dalle stime di frequenza o di accuratezza generata. |

## 4. Collegamento tra conclusioni e prove

| Conclusione o deduzione | Sostegno | Perché e dove fermarsi |
|---|---|---|
| **C1. A K0 la misura pesata sceglie quartetti con migliore utilità per la risposta generata.** | **Forte** per questo protocollo. Essenziale 11, supporto 9–10 e 12–13. | Contrasto fissato prima dell’inferenza, stessi sei candidati, bootstrap appaiato per immagine. Ho ricalcolato dai record K0 **+5,85 pp e 13/187/0** miglioramenti/pareggi/peggioramenti. Le scelte differiscono su 132 immagini, ma su 153/200 tutti e sei i candidati hanno uguale S. L’effetto medio viene da poche decisioni consequenziali. [Selezioni per immagine](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/results200/oracle_selections.jsonl) · [Diagnostica](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md) |
| **C2. A K0 esistono risposte che migliorano con più finestre, pur restando subadditivo il guadagno medio di massa dei gruppi da otto.** | **Forte** per l’esistenza dei casi osservati, **moderato** per la frequenza. Essenziale 18, supporto 14–16 e 19. | La coorte di 18 include anche gli insuccessi. Due soli gruppi casuali per immagine limitano la probabilità di trovare un caso. Un esempio verificabile è la domanda **34983**: vuoto «Bayard», score 0, otto finestre «March», score 1. Entro quel gruppo servono almeno cinque finestre per migliorare in entrambe le precisioni. [Risultati per taglia](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md) · [Caso 34983](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/minimal_subsets/results/RESULTS.md) |
| **C3. Le coppie mostrano poca interazione positiva media dopo il primo blocco. La posizione di un orizzonte distinto per le interazioni resta aperta.** | **Forte** per l’esito del test prespecificato, **debole** per localizzare una transizione. Essenziale 18. | La media positiva passa da 0,540 pp a K0 a 0,107 a K1. Da K1 tutti i limiti superiori simultanei sono sotto il margine di 1 pp, ma nessun layer precedente ha limite inferiore sopra soglia. A K1 manca anche il requisito di un guadagno singolo chiaramente sopra soglia. Dire «orizzonte al primo blocco» invertirebbe l’esito del test. [Bande e regola decisionale](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md) |
| **C4. La lettura precoce del prompt può cambiare la minimalità di uno specifico gruppo. Il ripristino concorde è poco frequente con questa procedura di ricerca.** | **Moderato**. Essenziale 25, supporto 20, 22–24. | Un evento su una coorte fissata prospetticamente stabilisce che il fenomeno si ripresenta. L’IC condizionale su otto immagini è molto largo. La riga 23 aggiunge evidenza per un effetto medio sulla massa e lascia incerto il vantaggio sullo score. Estendere il meccanismo a tutte le risposte sarebbe **debolmente** sostenuto. [Replica di minimalità](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/RESULTS.md) · [Replica dei percorsi](/home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/results/RESULTS.md) |

**Scaletta orale suggerita, 8 minuti e 30 secondi.** Dedicherei **1:00** alla Fig. 4 del paper e alla domanda «un token iniziale più probabile significa una risposta migliore?», **2:15** al confronto 11, **2:30** alla figura per taglia di 18 e al criterio di orizzonte, **1:45** al passaggio dai casi scelti alla replica 25, **1:00** a limiti e conclusione. Terrei in riserva il caso *March*, la scomposizione EOS/maiuscole e la tabella dei budget. La slide su 25 deve mostrare **1/100 e 1/8 con i rispettivi denominatori**. [Figura selettori](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/results200/oracle_comparison.pdf) · [Figura per dimensione](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/results/size_depth.pdf) · [Figura dell’orizzonte](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/results/primary_horizon.pdf)

## 5. Difendibilità, domande previste e risposte

**«Quanto avete riprodotto del paper?»** Nella Tab. 2, colonna TextVQA, LLaVA full ottiene **58,3%**. Il full locale ottiene **56,10%** su 200 domande, scarto **−2,20 pp**, e **57,08%** su 400, scarto **−1,22 pp**. Nel regime nominale da 192 token medi il paper riporta **55,9%** per DivPrune+Random. La schedule locale verificata conserva 284 patch per 20 blocchi e 38 per 12, cioè **191,75 patch medie**. Il risultato locale è **51,42%**, scarto **−4,48 pp** dal paper. Anche la perdita rispetto al rispettivo full differisce: **−4,68 pp locali contro −2,40 pp nel paper**. Sono scarti descrittivi su campioni diversi. Per DivPrune solo, il **56,6%** del paper usa il budget nominale 192, il **53,25%** locale ne usa 284. Il divario grezzo è **−3,35 pp**, ma i budget impediscono di interpretarlo come errore di riproduzione dello stesso metodo configurato allo stesso modo. Inoltre, sulla specifica colonna TextVQA del paper, due stadi meno DivPrune vale già **−0,7 pp**. Il celebre vantaggio su MMBench riguarda un’altra colonna e un altro regime. [Paper, §4.3, Tab. 2 e App. 7, Tab. 5](https://arxiv.org/html/2512.07580v2) · [Schedule e misure locali](/home/jacopo.grassi/advCV/PruKen/experiments/textvqa200/RESULTS.md) · [Baseline 400](/home/jacopo.grassi/advCV/PruKen/experiments/textvqa400/results/2026-11-18/README.md)

**«Il confronto principale è equo? Quanto costa il selettore vincente?»** Per D1 sono appaiati immagine, prompt OCR, modello, posizioni, candidati, quattro patch conservate e scorer. **Il costo per scegliere è diverso**: calcolare la massa richiede più valutazioni delle varianti. La run registra 46.760 passaggi sulle varianti e circa 24 min 39 s per questa voce nell’intero protocollo. Il risultato sostiene un confronto fra strumenti diagnostici. Un sistema che operi senza risposte umane o un vantaggio di latenza richiedono una prova dedicata. Per D2 i due gruppi sono annidati: aumentare la taglia aumenta volutamente il budget. A taglia fissata, vuoto e singoli permettono di calcolare l’eccesso. Per D3 il confronto mantiene gli ID e cambia la maschera, con un vuoto specifico per ciascun braccio. [Costi e controlli di 11](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md) · [Disegno di 18](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md) · [Disegno di 25](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/PROTOCOL.md)

**«Quante repliche indipendenti avete?»** Per ciascuno dei tre essenziali c’è **una coorte con una realizzazione fissata dei candidati**. L’11 usa 10.000 ricampionamenti appaiati per immagine, il 18 usa una banda simultanea su due curve e sette layer, il 25 usa Wilson per immagine. Queste procedure stimano incertezza diversa dalla variabilità dovuta a estrarre altri gruppi o cambiare checkpoint. Gli shard suddividono una run. FP16 e FP32 verificano stabilità numerica sugli stessi dati. I tre seed della baseline riguardano la rimozione casuale. Nessuno di questi conteggi moltiplica il numero di immagini indipendenti. [Analisi di 11](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md) · [Protocollo di 18](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md) · [Protocollo di 25](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/PROTOCOL.md)

**«State usando le risposte corrette per scegliere le patch?»** Sì, in 11: P1 usa il riferimento canonico e M usa più annotazioni e i loro crediti. È un confronto fra due **oracoli diagnostici**, con un vantaggio intenzionale di allineamento fra M e scorer. Usare M come fosse disponibile in produzione introdurrebbe leakage. Per controllare l’adattamento alle immagini esplorate, la coorte primaria è stata congelata prima dell’inferenza, con domanda a ID minimo e riferimento non vuoto. Il protocollo prevedeva 500 immagini o le prime 200 secondo disponibilità di calcolo. La run da 500 è stata cancellata ancora in coda. Le successive 200 immagini del manifest alimentano 18, le ultime 100 alimentano 23. Ho confrontato i manifest: la baseline 400, costruita separatamente, condivide rispettivamente **9, 11 e 7 immagini** con queste tre coorti. Questo conta quando si parla di indipendenza fra studi. Il 25 esclude esplicitamente anche la baseline 400. [Selezione di 11](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/PROTOCOL.md) · [Manifest 400](/home/jacopo.grassi/advCV/PruKen/experiments/textvqa400/subset.json) · [Coorte finestre](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/cohorts.json) · [Controllo sulle 93 immagini di 23](/home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/results/RESULTS.md) · [Esclusioni di 25](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/PROTOCOL.md)

**«Avete dimostrato che l’informazione è codificata congiuntamente o che scompare dopo K1?»** La prova riguarda una funzione osservabile: quali insiemi cambiano la risposta greedy e il credito degli annotatori. P1 può premiare `▁`, M copre un insieme finito di grafie, S è discreto e può restare identico anche quando cambia la distribuzione. L’eccesso dipende dalla scala di probabilità. Inoltre, il vuoto K1 beneficia del primo blocco con immagine intera. Di conseguenza i dati sostengono **complementarietà funzionale in casi identificabili**. Per sostenere un orizzonte generale servirebbero almeno una transizione che passi la propria soglia, altri task e altri modelli. [Audit delle metriche](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_validity/UPSTREAM_METRIC_AUDIT.md) · [Controlli vuoti K0/K1](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/first_block/results/RESULTS.md) · [Test primario dell’orizzonte](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md)

## 6. Esperimenti proposti

Le attese seguenti sono **ipotesi**, i costi sono stime qualitative. L’ordine in ciascun gruppo riflette il rapporto impatto/costo.

### Per chiudere la ricerca

| Priorità | Ipotesi e setup minimo | Metrica ed esito atteso | Come cambierebbe la conclusione | Costo |
|---|---|---|---|---|
| 1 | **Separare il vantaggio della formattazione da quello delle annotazioni multiple.** Su immagini disgiunte, congelare un unico confronto K0 fra sequenza canonica+EOS+maiuscola e M, con gli stessi sei quartetti. Fissare prima una differenza di score praticamente rilevante e dimensionare il campione per quella precisione. | Differenza appaiata di S, IC e conteggio dei casi discordanti. Attesa: divario piccolo, dato il 46,80% contro 46,95% post hoc. | Un IC interamente entro il margine giustificherebbe una misura più semplice. Un vantaggio replicato di M darebbe evidenza specifica al contributo aggiuntivo degli altri riferimenti e pesi. [Motivazione sperimentale](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/ABLATIONS.md) | **Medio**, limitato a K0 |
| 2 | **Chiudere il confronto col paper a budget pareggiato.** Sul medesimo insieme validation, usare full, DivPrune a 192 medi e schedule 284→38, prompt e scorer upstream, più seed del secondo stadio. Separare i tempi con e senza hook. | S, differenze appaiate per immagine, dispersione tra seed e latenza sincronizzata. Attesa: il confronto tra le due schedule sarà più vicino del divario rispetto al full. | Permetterebbe di attribuire lo scarto rispetto alla Tab. 2 al campionamento o di documentare una discrepanza residua con configurazione confrontabile. [Tabb. 2 e 5 del paper](https://arxiv.org/html/2512.07580v2) · [Controllo locale mancante](/home/jacopo.grassi/advCV/PruKen/experiments/textvqa200/RESULTS.md) | **Medio** |
| 3 | **Misurare quanto 1/100 dipenda dalla ricerca di soli due gruppi.** Su una coorte nuova fissare più estrazioni indipendenti per immagine e registrare cumulativamente la scoperta con 2, 4 e 8 gruppi. Mantenere la regola concorde FP16/32. | Quota per immagine, IC appaiati e incremento di scoperta al crescere del budget. Attesa: la quota cumulativa può crescere, con rendimenti da misurare. | Distinguerebbe un ripristino difficile da trovare da un fenomeno poco frequente anche con una ricerca più ampia. [Budget e criteri attuali](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/PROTOCOL.md) | **Alto**, per l’enumerazione dei sottoinsiemi |

### Per estendere la ricerca

| Priorità | Ipotesi e setup minimo | Metrica ed esito atteso | Come cambierebbe la conclusione | Costo |
|---|---|---|---|---|
| 1 | **Verificare se l’OCR nel prompt modifica il ruolo del primo blocco.** Ripetere sulle stesse immagini il confronto prompt bloccato/risposta bloccata con e senza OCR, mantenendo posizioni visive, checkpoint e decoding verificati. | Interazione appaiata fra presenza dell’OCR e perdita da maschera, su M e S. Attesa: l’accesso visivo acquista più peso senza trascrizione, con possibile calo dello score di base. | Separerebbe la disponibilità del testo OCR dal meccanismo osservato nel decoder. [Controllo OCR già disponibile per P1](/home/jacopo.grassi/advCV/PruKen/experiments/representation_groups_ocr/RESULTS.md) · [Confronto dei percorsi con OCR](/home/jacopo.grassi/advCV/PruKen/experiments/visual_access_confirmation/PROTOCOL.md) | **Medio** |
| 2 | **Verificare se un criterio disponibile in inferenza recupera parte del vantaggio dell’oracolo.** Congelare su sviluppo un selettore che usi immagine e domanda. Valutarlo su immagini disgiunte contro uniforme, diversità e oracolo, con stessi candidati e stesso budget finale. | S, divario dall’oracolo, latenza complessiva inclusa la selezione. Attesa: recupero parziale del margine osservato. | Un vantaggio su dati nuovi fornirebbe la prima evidenza applicativa del progetto. Un pareggio manterrebbe il contributo sul piano della misura. [Margine e candidati disponibili](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md) | **Medio–alto** |
| 3 | **Verificare la dipendenza dal modello.** Ripetere il confronto delle finestre su un secondo VLLM del paper, iniziando da TextVQA, con regioni di area comparabile, budget espresso anche in frazione dei token e profondità normalizzata. | Curve di guadagno singolo, interazione positiva e S, con bande simultanee. Attesa: un profilo di profondità diverso, senza fissare a priori un layer di transizione. | Estenderebbe la portata di C2–C3 o ne identificherebbe un limite architetturale. [Ipotesi del paper, §4.2](https://arxiv.org/html/2512.07580v2) · [Disegno locale da trasferire](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/PROTOCOL.md) | **Alto** |

## 7. Assunzioni e lacune

- **Perimetro dell’inventario.** Ho contato separatamente le analisi che rispondono a domande scientifiche diverse anche quando riusano gli stessi output. Le 27 righe comprendono le 25 del riepilogo e i due studi documentati in `textvqa400` e `window_groups`. Probe tecnici, shard, tentativi abortiti e job CPU di aggregazione appartengono alla rispettiva riga. Contarli come repliche gonfierebbe l’evidenza. [Riepilogo del progetto](/home/jacopo.grassi/advCV/PruKen/EXPERIMENTS_SUMMARY.md) · [Archivio 400](/home/jacopo.grassi/advCV/PruKen/experiments/textvqa400/results/2026-11-18/README.md) · [Archivio dei gruppi di finestre](/home/jacopo.grassi/advCV/PruKen/experiments/window_groups/results/2026-11-20/README.md)
- **Completezza delle run.** Il probe 535821 si fermò su una discrepanza numerica FP16, prima di produrre un confronto scientifico completo. Il 541535 terminò con exit 1 durante la serializzazione finale: inferenza e scoring erano completi e l’export fu recuperato su CPU. Nello studio 18 due generazioni raggiunsero il limite di 128 token e ottennero score zero. Nel 25 è registrata una generazione troncata FP32. In quest’ultimo studio parte dei sottoinsiemi è esclusa logicamente dalla minimalità perché contiene già un sottoinsieme migliorativo: il loro score individuale resta sconosciuto. [Probe](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_validity/STATUS.md) · [Export recuperato](/home/jacopo.grassi/advCV/PruKen/experiments/joint_coding/STATUS.md) · [Run 18](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/RESULTS.md) · [Run 25](/home/jacopo.grassi/advCV/PruKen/experiments/window_interactions/restoration_replica/results/RESULTS.md)
- **Riproducibilità effettivamente verificata.** Ho ricontrollato il contrasto di score principale dai record per immagine e le sovrapposizioni riportate dai manifest. Per gli intervalli e le verifiche GPU ho usato gli export e gli audit conservati nella repository. Non ho rieseguito l’inferenza. Per ripartire dal risultato decisivo sono disponibili selezioni per immagine, configurazione, hash, audit, analisi congelata e comandi di riproduzione. Per il paper ho usato la versione primaria arXiv v2, specificando sezione e numerazione di quella versione. [Record della run principale](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/results200/oracle_selections.jsonl) · [Comandi e provenienza](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md) · [Paper v2](https://arxiv.org/html/2512.07580v2)
- **Limite da dichiarare in chiusura.** Il risultato più solido è sulla **validità della misura dell’utilità** in un modello, un dataset, un prompt OCR e un intervento severo di conservazione. Il passaggio alla rimozione di poche patch in un contesto ricco ha dato un pareggio sullo score primario. È il motivo empirico per cui presenterei il progetto come **ablation sulla misura e sulla complementarietà visiva**, lasciando aperto il beneficio per un sistema di pruning operativo. [Confronto di selezione](/home/jacopo.grassi/advCV/PruKen/experiments/measurement_confirmation/RESULTS.md) · [Confronto di rimozione](/home/jacopo.grassi/advCV/PruKen/experiments/contextual_removal/RESULTS.md)
