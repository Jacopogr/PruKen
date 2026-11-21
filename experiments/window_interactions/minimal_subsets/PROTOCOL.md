# Dimensione minima dei sottoinsiemi di otto finestre

Nel campione precedente di 200 immagini, selezioniamo tutti i gruppi casuali di otto finestre al layer 0 per cui lo score TextVQA della risposta greedy supera quello del controllo vuoto e nessuna finestra singola migliora sul vuoto. Il criterio individua 15 gruppi su 14 immagini. [Studio di origine](../RESULTS.md) · [Identificativi e hash dei manifest](selection.json)

Per ogni gruppo valutiamo i 256 sottoinsiemi delle sue otto finestre, mantenendo insieme le quattro patch di ciascuna finestra. Deduplicando per domanda otteniamo 3.839 sottoinsiemi. Aggiungiamo un controllo con tutti i 576 token per ciascuna delle 14 immagini. Ripetiamo i 180 sottoinsiemi comuni allo studio precedente e confrontiamo token generati, score e massa pesata. Usiamo lo stesso modello, prompt OCR, limite di generazione e ordinamento spaziale del lavoro di origine.

Per ogni gruppo misuriamo due cardinalità minime. La prima richiede uno score strettamente superiore al vuoto, la seconda uno score almeno pari al gruppo di otto, purché questo abbia migliorato sul vuoto. Riportiamo tutti gli ex aequo. Arrotondiamo lo score ufficiale alla decima cifra decimale prima dei confronti per eliminare differenze d'aritmetica floating point. Le due misure riguardano il credito ottenuto, che può essere uguale anche per risposte scritte diversamente.

Misuriamo l'intera famiglia di sottoinsiemi sia in FP16 con FlashAttention 2 sia in FP32 con attenzione eager, su H100. Il secondo profilo converte in FP32 i pesi già caricati. Il confronto valuta la stabilità congiunta rispetto a precisione di calcolo e backend. Ogni profilo deve superare l'audit delle condizioni, dei logit, delle varianti e dello score ufficiale. Registriamo eventuali rigenerazioni discordanti rispetto allo studio padre e generazioni troncate.

Dal root del repository, `python3 experiments/window_interactions/minimal_subsets/prepare_cases.py` congela i manifest locali partendo dai risultati originari. Ciascuno dei quattro job `run.pbs` riceve `PART=part-0` fino a `part-3`. La tabella locale `artifacts/window-subsets/submissions.tsv` associa ogni partizione al job completato. Dopo i quattro audit per ciascun profilo, `analyze_cases.py` genera le frequenze descrittive, la tabella dei casi e i minimi per gruppo.

Questo follow-up misura la sufficienza dei sottoinsiemi tra le otto finestre selezionate. La profondità e il percorso dell'evidenza visiva richiedono interventi ulteriori, da decidere dopo l'analisi.
