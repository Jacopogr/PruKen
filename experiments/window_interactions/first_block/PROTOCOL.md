# Le combinazioni minime dopo il primo blocco

Seguiamo tutti i sottoinsiemi di cardinalità minima che migliorano lo score TextVQA al layer 0 in entrambi i profili numerici, nelle sette immagini con un minimo di almeno tre finestre. Congeliamo le identità usando soltanto i risultati al layer 0. Un’immagine offre dodici combinazioni e pesa quanto ogni altra immagine nelle medie. [Selezione](selection.json)

Per ogni combinazione S misuriamo la stessa S, tutti i suoi sottoinsiemi (incluso il vuoto) e il controllo a 576 token. Usiamo OCR, modello e generazione originali. Interveniamo all’ingresso del blocco 0 o subito dopo il primo blocco. Ogni profilo (FP16 FlashAttention 2, FP32 eager) valuta tutte le condizioni. Al layer 1 il controllo vuoto ha già avuto accesso all’immagine attraverso il primo blocco.

L’esito principale è il numero di immagini in cui almeno una **stessa combinazione** mantiene la complementarietà in entrambe le precisioni al layer 1. Richiediamo che migliori lo score sul vuoto dello stesso layer e che nessun suo sottoinsieme proprio lo migliori. Riportiamo anche i conteggi su tutte le combinazioni, la sopravvivenza in ciascun profilo e i casi in cui basta un sottoinsieme più piccolo. Il vantaggio sul vuoto e sulla migliore parte, lo score assoluto, la massa pesata delle varianti e lo score del vuoto aiutano a distinguere perdita del guadagno incrementale e miglioramento del controllo. Registriamo il soffitto quando lo score del vuoto è 1. Arrotondiamo lo score ufficiale a dieci decimali per confrontare i valori discreti.

Ripetiamo i controlli già disponibili ai layer 0 e 1 e manteniamo visibili le divergenze. La selezione è condizionata su un miglioramento al layer 0. Un calo su questi casi può riflettere anche questa selezione. Per attribuirlo a uno specifico percorso dal visivo al testo serve un intervento su quel percorso.

Dal root, eseguire `python3 experiments/window_interactions/first_block/design_cases.py` e inviare `run.pbs` a PBS. Il runner salva le due misure auditate in `artifacts/window-first-block/run-<job>`. Per analizzarle eseguire `analyze.py` passando la cartella del run.
