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
