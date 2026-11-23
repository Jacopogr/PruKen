# OCR e criterio di sequenza a K3/72

384 immagini appaiate, quattro controlli con OCR riprodotti. Score ufficiale TextVQA.

| Prompt | B, primo token (%) | C, sequenza ed EOS (%) |
|---|---:|---:|
| Con OCR | 61.25 | 65.39 |
| Senza OCR | 45.31 | 48.41 |

| Contrasto | Differenza (pp) | IC appaiato 95% |
|---|---:|---:|
| Interazione primaria, senza meno con OCR | -1.04 | [-4.19, +2.03] |
| C − B con OCR | +4.14 | [+2.14, +6.30] |
| C − B senza OCR | +3.10 | [+0.78, +5.52] |
| Interazione sulle 371 righe OCR con testo | -0.81 | [-4.02, +2.32] |
