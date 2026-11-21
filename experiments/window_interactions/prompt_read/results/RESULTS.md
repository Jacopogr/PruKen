# Lettura del prompt nel primo blocco

Sulle sette immagini selezionate, 0/22 combinazioni in FP32 e 0/22 in FP16 sono minime dopo aver impedito ai token del prompt di leggere le finestre della combinazione. Il gruppo è minimo se migliora lo score TextVQA del vuoto e tutti i sottoinsiemi propri ottengono al massimo lo score del vuoto.

La massa misura la probabilità aggregata delle varianti di risposta pesate con i crediti TextVQA. Il guadagno è la differenza tra massa del gruppo e massa del vuoto nello stesso braccio.

| Precisione | Maschera | Massa nel vuoto (%) | Massa del gruppo (%) | Guadagno (pp) | Eccesso sulla somma (pp) | Gruppi minimi su 22 |
|---|---|---:|---:|---:|---:|---:|
| fp32 | Ordinaria | 15.864 | 25.227 | 9.362 | 0.761 | 0 |
| fp32 | Finestre bersaglio | 15.923 | 25.241 | 9.318 | 0.686 | 0 |
| fp32 | Finestre di controllo | 15.909 | 25.283 | 9.374 | 0.685 | 0 |
| fp16 | Ordinaria | 15.857 | 25.236 | 9.380 | 0.725 | 0 |
| fp16 | Finestre bersaglio | 15.916 | 25.242 | 9.326 | 0.734 | 0 |
| fp16 | Finestre di controllo | 15.920 | 25.334 | 9.414 | 0.749 | 0 |

| Precisione | Massa vuota controllo − bersaglio (pp) | Guadagno bersaglio − controllo (pp) | Massa del gruppo bersaglio − controllo (pp) | Immagini con entrambi i contrasti primari positivi |
|---|---:|---:|---:|---:|
| fp32 | -0.014 | -0.057 | -0.042 | 0/7 |
| fp16 | +0.003 | -0.088 | -0.091 | 1/7 |

| Domanda | Gruppi | Massa vuota controllo − bersaglio (pp FP32) | Guadagno bersaglio − controllo (pp FP32) | Ripristini specifici FP32 |
|---:|---:|---:|---:|---:|
| 34809 | 2 | -0.066 | +0.057 | 0 |
| 34983 | 1 | +0.196 | -0.442 | 0 |
| 35678 | 3 | -0.224 | -0.040 | 0 |
| 35886 | 12 | -0.008 | -0.005 | 0 |
| 36155 | 1 | -0.001 | +0.014 | 0 |
| 36177 | 1 | +0.001 | -0.001 | 0 |
| 36649 | 2 | -0.000 | +0.020 | 0 |

Con la maschera bersaglio, 0/22 gruppi su 0/7 immagini recuperano la minimalità in entrambi i profili e la perdono nei due confronti (attenzione ordinaria e maschera di controllo).

Le medie pesano allo stesso modo le sette immagini. Il controllo spaziale è una traslazione del gruppo, disgiunta dalle otto finestre originarie. Il test riguarda solo la lettura diretta del prompt al primo blocco su casi selezionati.

[Tutti i bracci per combinazione](arms.csv) · [Contrasti e controlli numerici](summary.json)
