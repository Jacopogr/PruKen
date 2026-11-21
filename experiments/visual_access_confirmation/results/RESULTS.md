# Replica su 100 immagini TextVQA distinte dagli studi di intervento precedenti

La replica usa tutte le 100 immagini congelate prima del run. Perdita differenziale positiva significa che bloccare la lettura del prompt riduce la metrica più di bloccare la lettura della risposta. Il campionamento bootstrap è appaiato per immagine, con correzione per i due esiti primari in FP32.

| Metrica | Perdita differenziale FP32 (pp) | IC individuale 97,5% | Differenza FP16 (pp) |
|---|---:|---:|---:|
| Score TextVQA | +2.800 | [-5.700, +11.600] | +2.800 |
| Massa pesata | +8.538 | [+4.585, +13.008] | +8.516 |

Criterio prespecificato di conferma: non soddisfatto.

| Condizione | Score FP32 (%) | Massa FP32 (%) | Score FP16 (%) | Massa FP16 (%) |
|---|---:|---:|---:|---:|
| Entrambi consentiti | 34.600 | 21.137 | 34.600 | 21.129 |
| Prompt bloccato | 31.800 | 12.518 | 31.800 | 12.529 |
| Risposta bloccata | 34.600 | 21.056 | 34.600 | 21.045 |
| Entrambi bloccati | 31.800 | 12.462 | 31.800 | 12.476 |
| Rimozione prima del blocco | 31.800 | 12.462 | 31.800 | 12.483 |

In FP32, bloccare solo la risposta conserva la sequenza ordinaria in 95/100 immagini. Bloccare solo il prompt riproduce la sequenza della rimozione fisica in 96/100. Bloccare entrambi riproduce la rimozione fisica in 100/100 sequenze e 100/100 score. Massimo scarto di massa tra doppio blocco e rimozione fisica: 0.00051 pp. Generazioni troncate: 0/500.

In FP16, bloccare solo la risposta conserva la sequenza ordinaria in 96/100 immagini. Bloccare solo il prompt riproduce la sequenza della rimozione fisica in 96/100. Bloccare entrambi riproduce la rimozione fisica in 99/100 sequenze e 100/100 score. Massimo scarto di massa tra doppio blocco e rimozione fisica: 0.38555 pp. Generazioni troncate: 0/500.

La baseline TextVQA400 comprende 7 delle immagini della replica e 4 delle stesse domande. Escludendo queste immagini in un controllo post hoc, sulle 93 restanti si ottengono i seguenti contrasti FP32 con IC 97,5%.

- Score TextVQA +0.97 pp [-7.63, +9.35].
- Massa pesata +8.30 pp [+4.17, +12.76].

Queste stime riguardano il primo blocco di LLaVA-1.5-7B, con OCR e rimozione di tutti i token visivi al layer 1. L’intervento misura il ruolo dei percorsi di accesso. La frequenza della complementarietà fra finestre richiede condizioni dedicate.

[Tutte le condizioni](cases.csv) · [Contrasti, sensibilità e audit](summary.json)
