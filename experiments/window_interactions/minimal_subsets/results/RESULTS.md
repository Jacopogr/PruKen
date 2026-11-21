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
