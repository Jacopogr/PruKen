# Conferma del criterio semplice su 336 immagini nuove

Il confronto primario prespecificato a K0 supera la soglia di conferma. Scegliendo fra gli stessi sei quartetti, il criterio basato sulla risposta canonica con EOS e iniziale maiuscola guadagna 5,60 punti di score TextVQA sul primo token. Tutti i selettori usano le annotazioni.

| Criterio | Score medio ufficiale |
|---|---:|
| Primo token | 40,12% |
| Semplice | 45,71% |
| Completo pesato | 46,76% |

| Differenza appaiata | Media (pp) | IC 95% (pp) | Migliori / pari / peggiori | Quartetto diverso |
|---|---:|---:|---:|---:|
| Semplice meno primo token, primario | +5,60 | [+2,92, +8,42] | 23 / 310 / 3 | 220/336 |
| Completo meno semplice, secondario | +1,04 | [−0,36, +2,56] | 9 / 323 / 4 | 74/336 |

Nella precedente ablation esplorativa il contrasto primario valeva +5,70 pp su 200 immagini. La replica riguarda il pacchetto sequenza, terminazione e grafia. L'intervallo secondario comprende zero e il protocollo lascia aperta la questione dell'equivalenza.

Job PBS 564268.hpc3-head1.unitn.it, 21 novembre 2026, H100 NVL, FP16, durata 15 min 39 s, exit 0. La coorte comprende 336 immagini distinte, estratte fra 2.181 eleggibili dopo l'esclusione di 980 immagini pregresse e dei riferimenti canonici vuoti. Verificati 2.016 quartetti e 672 controlli vuoto/pieno. Due generazioni hanno raggiunto il limite e sono incluse. L'audit ha rilevato zero avvisi numerici nei controlli eseguiti.

[Protocollo](PROTOCOL.md) · [Stime a piena precisione](results/summary.json) · [Tutte le scelte e risposte per immagine](results/per_image.csv) · [Audit](results/audit.json)

Per ricalcolare selezioni e intervalli dalla radice della repository, con l'ambiente del progetto attivo, estrarre [i dati della run](results/run-data.tar.gz) in una directory dedicata e passare la directory estratta e una directory di output a `experiments/simple_criterion/analyze.py`. Per ripetere la verifica delle condizioni usare `experiments/measurement_validity/verify.py --manifest DIR/manifest.json DIR/results`. Il manifest contiene candidati, riferimenti congelati e hash delle immagini.
