# Orizzonte visivo sulle coppie complementari VQAv2

Pilota esplorativo su LLaVA-1.5-7B. Il contrasto principale è la percentuale di coppie risolte dal modello completo meno quella dopo la rimozione di tutte le patch prima del blocco 24 (indice a base zero). Una coppia è risolta quando entrambe le risposte generate ottengono 1,0 con il VQAEval ufficiale e il preprocessing LLaVA usato nella replica precedente. La profondità viene dallo studio TextVQA. Il risultato riguarda le coppie eleggibili di VQAv2 validation.

## Selezione

Prima delle generazioni si permutano con seme 2026112701 le coppie nell'ordine della lista ufficiale. Si esaminano nell'ordine le prime mille fino a ottenere 80 coppie. Per ogni coppia si richiedono immagini diverse, mai selezionate e assenti dalle 650 immagini del manifesto VQAv2 precedente (incluse le riserve). Il testo della domanda deve coincidere carattere per carattere. Servono dieci annotazioni per lato, nessuna stringa normalizzata vuota, nessuna risposta normalizzata in comune e una moda che ottenga pieno credito ufficiale su ciascun lato. Per la moda si applica EvalAIAnswerProcessor con spareggio lessicografico. Il manifesto registra ID, hash dei JPEG, risposte e motivi di esclusione, indipendentemente dalla correttezza del modello. Questo filtro privilegia coppie con annotazioni concordi. La disgiunzione riguarda le coorti sperimentali COCO VQAv2 del progetto, senza verifica sul pretraining.

## Interventi e controlli

Si usa il prompt Vicuna della replica VQAv2 senza OCR, generazione greedy fino a EOS o 128 token, checkpoint e preprocessing identici in tutti i bracci. Ogni immagine entra in sei generazioni. Nel controllo completo restano 576 patch. Negli altri bracci vengono rimosse tutte al confine K0, K3, K12, K20 o K24. Le posizioni RoPE originali sono preservate. I blocchi precedenti a K mantengono le loro cache visive durante la generazione. A K0 tutte le cache sono prive di patch e la sequenza di ID generata deve coincidere fra le due immagini della coppia. Le risposte troncate sono incluse. Le annotazioni non entrano nel prompt o nella decisione di pruning.

## Analisi

Analisi appaiata sulle 80 coppie, incluse quelle sbagliate dal modello completo. Per ogni K si riportano score VQA medio sulle 160 immagini, coppie risolte, passaggi da successo a insuccesso e viceversa, e passaggi da coppia risolta a due risposte normalizzate identiche. Per il contrasto completo meno K24 si calcola un IC conservativo al 95% sulla differenza delle due probabilità di discordanza. Si usano IC binomiali esatti Clopper–Pearson al 97,5% per ciascuna direzione e si sottraggono gli estremi con correzione Bonferroni. Questo intervallo conserva ampiezza anche con zero discordanti. Gli altri layer sono descrittivi. Si riporta anche l'IC esatto al 95% della frequenza totale di discordanza per dimensionare un'eventuale conferma su immagini nuove. Il pilota non decide l'equivalenza. Conferma e scambi degli stati interni richiedono un protocollo distinto.

## Riproduzione

Oltre alle tre fonti di experiments/vqav2/sources.tsv, scaricare l'[archivio ufficiale delle coppie](https://cvmlp.s3.amazonaws.com/vqa/mscoco/vqa/v2_Complementary_Pairs_Val_mscoco.zip) come artifacts/vqav2/sources/complementary-val.zip. Dalla radice eseguire `.venv/bin/python experiments/vqav2/complementary_pairs/freeze.py`, poi `qsub experiments/vqav2/complementary_pairs/run.pbs`. Per ricostruire il report eseguire analyze_pairs.py passando la directory artifacts/vqav2-pairs/<PBS_JOBID>. I record conservano predizioni grezze e token generati.
