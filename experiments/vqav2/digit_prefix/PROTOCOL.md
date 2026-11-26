# Ablation esplorativa del prefisso numerico su VQAv2

Si riutilizzano tutti i 36 esempi di tipo number con risposta canonica costituita da una sola cifra ASCII e unico percorso [▁, cifra, EOS] nelle 400 immagini di conferma del job 643284. La scelta del sottogruppo segue l'osservazione dei risultati di B e C. Si includono anche i casi di parità e peggioramento. Il pilota e la riserva di 200 immagini sono esclusi.

Un nuovo criterio D ordina le 144 finestre a K3 per log P(▁, cifra). Si calcola la somma delle prime due log-probabilità condizionali nello stesso forward teacher-forced di C, mantenendo fisse forma dei tensori, precisione e batch. La terza log-probabilità completa C e permette di verificare la mappa e le 72 patch archiviate. Si lascia terminare normalmente la generazione greedy anche per D. Quando le 72 patch coincidono con una maschera già valutata sulla medesima domanda si riusa la risposta archiviata. Gli altri casi richiedono una nuova generazione.

Score ufficiale con lo stesso preprocessing VQAv2 della replica. Per immagine, D−B misura il cambiamento dovuto a includere la cifra e C−D quello dovuto a includere EOS nel ranking. Si riportano medie, migliori/pari/peggiori, cambi di patch e intervalli percentili appaiati descrittivi al 95% (10.000 estrazioni, seme 2026112601). L'identità (D−B)+(C−D)=C−B è controllata per ogni immagine. Gli intervalli sono condizionati a questo sottogruppo scelto post hoc e non dimostrano equivalenza. Ogni selettore utilizza annotazioni.

Dalla radice del progetto inviare qsub experiments/vqav2/digit_prefix/run.pbs. I record con le mappe e le generazioni sono salvati in artifacts/vqav2-digit/<PBS_JOBID>. Per rigenerare il report usare lo stesso Python del progetto con digit.py report <directory-run>.
