# Accesso visivo di prompt e risposta nel primo blocco

Rimuoviamo tutti i token visivi prima del secondo blocco. La riga finale di controllo li rimuove prima del primo. Le medie assegnano peso uguale alle sette immagini. La massa somma le probabilità delle risposte annotate, terminate con EOS e pesate con il credito TextVQA.

| Condizione | Score FP32 (%) | Massa FP32 (%) | Score FP16 (%) | Massa FP16 (%) |
|---|---:|---:|---:|---:|
| Entrambi consentiti | 42.857 | 15.864 | 42.857 | 15.857 |
| Prompt bloccato | 8.571 | 1.972 | 8.571 | 1.986 |
| Risposta bloccata | 42.857 | 15.870 | 42.857 | 15.856 |
| Entrambi bloccati | 8.571 | 1.989 | 8.571 | 2.003 |
| Rimozione prima del blocco | 8.571 | 1.989 | 8.571 | 1.995 |

| Domanda | Ordinario | Prompt bloccato | Risposta bloccata | Entrambi bloccati | Rimozione al layer 0 |
|---:|---|---|---|---|---|
| 34809 | Same same (1) | Same (0.6) | Same same (1) | Same (0.6) | Same (0.6) |
| 34983 | March (1) | Bayard (0) | March (1) | Bayard (0) | Bayard (0) |
| 35678 | Dodgers (1) | Baseball (0) | Dodgers (1) | Baseball (0) | Baseball (0) |
| 35886 | Coffee (0) | Free (0) | Coffee (0) | Free (0) | Free (0) |
| 36155 | Bona (0) | BAONA (0) | Bona (0) | BAONA (0) | BAONA (0) |
| 36177 | Telegram (0) | Yes (0) | Telegram (0) | Yes (0) | Yes (0) |
| 36649 | Coca cola (0) | Cola (0) | Coca cola (0) | Cola (0) | Cola (0) |

Nel profilo FP32, bloccare soltanto la risposta riproduce la sequenza ordinaria su 7/7 domande. Bloccare soltanto il prompt riproduce la sequenza della rimozione fisica su 7/7 domande. Il doppio blocco e la rimozione fisica producono sequenze identiche su 7/7 domande. La massima differenza di massa per immagine è 0.000050 pp.

Nel profilo FP16, bloccare soltanto la risposta riproduce la sequenza ordinaria su 7/7 domande. Bloccare soltanto il prompt riproduce la sequenza della rimozione fisica su 7/7 domande. Il doppio blocco e la rimozione fisica producono sequenze identiche su 7/7 domande. La massima differenza di massa per immagine è 0.087806 pp.

Le tre domande prespecificate con credito pieno dopo il primo blocco sono 34809, 34983 e 35678. Le misure si riferiscono al controllo visivamente vuoto e a sette casi selezionati su TextVQA con OCR.

[Tutte le risposte, i token e le masse](cases.csv) · [Contrasti fattoriali, sottogruppo e audit](summary.json)
