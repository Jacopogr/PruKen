# Effetto della grafia sul primo token a K3/72

Criterio primario insoddisfatto su 384 immagini nuove. Tutti i selettori usano le annotazioni, con OCR e decoding greedy.

Score medi TextVQA: A (primo token canonico) 60.13%, B (primo token delle due grafie) 61.25%, C (sequenza con entrambe le grafie ed EOS) 65.39%.

| Contrasto | Differenza (pp) | IC appaiato 95% | Migliori / pari / peggiori | ID di patch diversi |
|---|---:|---|---|---:|
| B − A, primario | +1.12 | [-1.43, +3.78] | 18 / 352 / 14 | 297 |
| C − B, secondario | +4.14 | [+2.14, +6.30] | 21 / 361 / 2 | 315 |
| C − A, descrittivo | +5.26 | [+2.63, +8.02] | 30 / 346 / 8 | 384 |

Su 87 immagini i due primi ID coincidono. Audit di 996 generazioni distinte, 0 troncate e incluse. Il protocollo lascia aperta l’equivalenza di B e C.

[Protocollo](../PROTOCOL.md) · [Dati per immagine](per_image.csv) · [Stime complete](summary.json)
