# Replica su immagini nuove di TextVQA

Su tutte le immagini arruolate il ripristino concorde riguarda **1/100 (1.0%, IC 95% Wilson [0.18%, 5.45%])**. Tra le immagini con almeno un gruppo minimo K0 comune alle due precisioni riguarda **1/8 (12.5%, IC 95% Wilson [2.24%, 47.09%])**.

Abbiamo identificato 35 gruppi K0 minimi comuni di almeno tre finestre. Il numero di gruppi che perdono la minimalità al K1 ordinario e la recuperano al K1 con lettura visiva del prompt bloccata nel primo blocco, con gli stessi ID in entrambe le precisioni, è 1.

| Precisione | Condizioni generate totali | Sottoinsiemi distinti K0 | Generati K0 | Dedotti non minimi K0 | Generazioni troncate |
|---|---:|---:|---:|---:|---:|
| fp32 | 30894 | 51030 | 30320 | 20710 | 1 |
| fp16 | 30890 | 51030 | 30280 | 20750 | 0 |

Le frequenze riguardano due gruppi casuali di otto finestre per immagine, il decoding greedy di LLaVA-1.5-7B e TextVQA con OCR. I conteggi dei gruppi comprendono più osservazioni sulla stessa immagine.

[Protocollo](../PROTOCOL.md) · [Esito per immagine](images.csv) · [Gruppi e risposte](contrasts.csv) · [Audit](summary.json)
