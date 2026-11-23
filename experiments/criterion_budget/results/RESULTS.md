# Trasferimento del criterio semplice al regime di pruning del paper

Su 336 immagini TextVQA distinte la differenza primaria a K3/72 è 6,19 [3,04, 9,46] pp, IC appaiato 95%. Criterio prespecificato superato.

| Layer | Patch | Primo token (%) | Semplice (%) | Random (%) | Semplice meno primo (pp, IC 95%) | Migliori / pari / peggiori |
|---|---:|---:|---:|---:|---|---|
| 0 | 4 | 47,02 | 57,89 | 31,86 | 10,86 [7,38, 14,43] | 46 / 286 / 4 |
| 0 | 72 | 53,99 | 65,15 | 47,74 | 11,16 [7,08, 15,30] | 57 / 265 / 14 |
| 0 | 144 | 57,62 | 65,15 | 51,32 | 7,53 [3,72, 11,37] | 44 / 277 / 15 |
| 3 | 4 | 57,32 | 62,44 | 42,39 | 5,12 [2,77, 7,74] | 20 / 314 / 2 |
| 3 | 72 | 63,42 | 69,61 | 48,66 | 6,19 [3,04, 9,46] | 33 / 293 / 10 |
| 3 | 144 | 65,27 | 69,64 | 52,27 | 4,38 [1,64, 7,20] | 26 / 302 / 8 |

Ancora sui sei quartetti originali a K0: 6,90 [4,40, 9,58] pp. Cambio del contrasto passando alle finestre a K0/4: 3,96 [0,48, 7,47] pp.

Effetto del budget sul vantaggio del semplice (4 meno 72 patch): K0 -0,30 [-4,88, 4,32] pp, K3 -1,07 [-4,73, 2,59] pp.

Audit di 11732 condizioni distinte entro immagine e layer. 0 generazioni al limite di 128 token, incluse. Gli intervalli secondari sono puntuali. Entrambi i criteri usano le annotazioni umane. La posizione delle patch viene selezionata ordinando 576 valori, come nel codice upstream.

[Protocollo](../PROTOCOL.md) · [Stime, confronti con Random e sovrapposizioni](summary.json) · [Score individuali](per_image.csv) · [Figura](budget_depth.pdf)
