# Replica prospettica della minimalità delle finestre su TextVQA

Stimiamo quanto spesso la lettura visiva del prompt nel primo blocco del decoder cambia la minimalità di uno stesso gruppo di finestre. Il modello è LLaVA-1.5-7B con OCR ufficiale. L’unità di analisi è l’immagine. La frequenza dipende dal metodo e dal numero di gruppi campionati.

## Campione e criteri congelati

Cento immagini estratte senza reinserimento con seme 2026112103 tra le 2.286 immagini disponibili dopo l’esclusione di 880 immagini degli studi precedenti, inclusa la baseline TextVQA400. Usiamo la domanda con ID più basso per immagine e dieci risposte umane. L’estrazione avviene prima dell’inferenza e include anche immagini con risposte iniziali già corrette. Il campione fisso di 100 consente, con zero eventi, un limite superiore Wilson al 95% di circa il 3,7%. [Coorte, gruppi, riferimenti e hash delle fonti](cohort.json)

Come nello studio sulle finestre, estraiamo per ciascuna domanda due gruppi uniformi di otto finestre distinte sulla griglia 12×12. Ogni finestra contiene quattro patch. Per ciascuna precisione cerchiamo **tutti i sottoinsiemi minimi per inclusione** di almeno tre finestre entro uno dei due gruppi. Un insieme migliora quando la sua risposta greedy supera lo score ufficiale del vuoto nello stesso intervento. È minimo quando nessun sottoinsieme proprio migliora. Un gruppo di otto finestre può contenere un sottoinsieme minimo anche quando il gruppo intero ottiene zero.

Al layer 0 enumeriamo per cardinalità crescente. Un insieme contenente un sottoinsieme già migliorativo è escluso dalla minimalità per definizione, anche se il suo score è sconosciuto. Se il vuoto raggiunge il massimo credito possibile per le dieci annotazioni, nessun insieme può migliorare. Queste due deduzioni danno la stessa classificazione della ricerca esaustiva senza ipotesi di monotonia. Ogni altra condizione viene generata. Condividiamo misure identiche tra i due gruppi.

Al layer 1 misuriamo ogni sottoinsieme dei candidati minimi K0 di quel profilo. Nello stesso esempio confrontiamo la lettura ordinaria con la maschera di tutte le 576 chiavi visive per le query testuali post-immagine del prompt nel blocco 0. Le query della risposta conservano l’accesso. Usiamo lo stesso decoder, SDPA, posizioni RoPE originali, decoding greedy fino a EOS o 128 token, score TextVQA arrotondato a dieci decimali. Per la replica usiamo solo lo score della generazione. Ripetiamo la ricerca in FP32 e FP16, con controllo diretto dei logit e della maschera.

## Esito e decisione

Un’immagine ha un ripristino se esiste **uno stesso insieme di ID**, minimo in K0, che perde la minimalità al K1 ordinario e la recupera al K1 bloccato, in entrambe le precisioni. L’esito principale è la quota su tutte le 100 immagini. L’esito condizionale usa le immagini con almeno un gruppo minimo K0 identico nelle due precisioni. Un denominatore condizionale vuoto lascia la quota indefinita. Riportiamo intervalli Wilson al 95% per immagine, anche in presenza di zero eventi, e il numero di gruppi come descrizione secondaria. La concordanza delle precisioni è un controllo numerico e ogni immagine entra una sola volta. Eventi concordi documentano la riproducibilità su nuovi esempi. Zero eventi delimitano la frequenza osservabile con questi candidati. Entrambi gli esiti lasciano aperta la localizzazione di un orizzonte in profondità.

## Esecuzione

Dal root, con i dati ufficiali, le immagini, i pesi locali e i manifest dei precedenti studi disponibili, `python3 experiments/window_interactions/restoration_replica/design_replica.py` verifica o ricrea la coorte. Per ricreare il pool preesistente di 500 immagini si usa `experiments/measurement_confirmation/prepare.py` nell’ambiente del progetto. Il job PBS esegue otto shard della medesima coorte. Un checkpoint atomico per immagine e precisione consente la ripresa di uno shard. L’analisi finale verifica i certificati di esclusione K0, gli score e l’esaustività dei confronti al layer 1 prima di calcolare i denominatori.
