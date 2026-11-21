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
