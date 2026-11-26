# La cifra e il token di fine risposta a K3/72

Ablation esplorativa sui 36 riferimenti numerici a una cifra della coorte di conferma VQAv2. Il job 658620 riutilizza le risposte del job 643284 quando le 72 patch selezionate coincidono. Per il criterio intermedio sono state riutilizzate 23 risposte e generate le restanti 13.

| Criterio di selezione | Score VQAv2 (%) | Differenza dal precedente (pp, IC descrittivo 95%) | Migliori / pari / peggiori |
|---|---:|---|---|
| Solo marcatore di confine | 57,78 | — | — |
| Marcatore e cifra | 71,94 | +14,17 [+1,11, +27,50] | 8 / 26 / 2 |
| Marcatore, cifra ed EOS | 71,94 | 0,00 [0,00, 0,00] | 0 / 36 / 0 |

Aggiungere EOS cambia le patch su 13 immagini. Su tutte e 36 le immagini il credito ufficiale resta uguale. L'intervallo bootstrap nullo riflette i 36 pareggi osservati in questo sottogruppo scelto dopo la replica. [Protocollo](../PROTOCOL.md) · [Dati per immagine](per_image.csv) · [Stime complete](summary.json)
