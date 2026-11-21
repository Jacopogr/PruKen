# Complementarietà tra finestre visive su 200 immagini nuove

Il 19 novembre 2026 i 20 job H100 (554731–554750) e l'analisi CPU (554751) sono terminati con codice 0. I 20 audit hanno verificato 42.404 condizioni. Due generazioni della domanda 38180 al layer 0 hanno raggiunto il limite di 128 token e hanno ricevuto score zero. La misura primaria deriva dalle probabilità teacher-forced delle varianti annotate. [Protocollo](PROTOCOL.md)

## Confronto primario

Con due coppie casuali per immagine, l'interazione J è il guadagno della coppia meno la somma dei guadagni delle due finestre rispetto al controllo vuoto allo stesso layer. La statistica primaria è la media della parte positiva di J, con uguale peso per immagine. La soglia prespecificata è 1 punto percentuale (pp) di massa pesata delle risposte.

| Layer | Interazione positiva media (pp) | Limite superiore simultaneo 95% (pp) | Guadagno positivo medio della singola finestra (pp) |
|---:|---:|---:|---:|
| 0 | 0,540 | 1,104 | 2,137 |
| 1 | 0,107 | 0,671 | 0,765 |
| 2 | 0,159 | 0,722 | 0,795 |
| 4 | 0,177 | 0,741 | 0,854 |
| 8 | 0,154 | 0,718 | 0,773 |
| 16 | 0,037 | 0,601 | 0,138 |
| 20 | 0,039 | 0,603 | 0,060 |

**Orizzonte operativo irrisolto.** Dal layer 1 in poi i limiti superiori sono tutti sotto 1 pp. A nessun layer il limite inferiore dell'interazione positiva supera 1 pp. Inoltre, dal layer 1 in poi, anche il limite inferiore del guadagno positivo delle finestre singole è sotto 1 pp. Manca quindi la sequenza di condizioni richiesta per identificare una transizione distinta. Le bande simultanee coprono entrambe le curve e i sette layer campionati. [Bande numeriche](results/simultaneous_band.csv) · [Figura primaria](results/primary_horizon.pdf)

## Dimensione dei gruppi e risposte generate

Al layer 0, per i gruppi casuali contro il controllo vuoto, i pp di massa pesata si riferiscono alle varianti annotate. I pp di score TextVQA si riferiscono alle risposte generate.

| Finestre (patch) | Guadagno del gruppo, massa (pp) | Eccesso con segno sulla somma, massa (pp) | Guadagno di score TextVQA (pp) | Immagini con almeno un gruppo migliorativo e nessun singolo migliorativo |
|---|---:|---:|---:|---:|
| 2 (8) | +3,63 | +0,17 | +1,55 | 3/200 |
| 4 (16) | +6,39 | −0,59 | +3,68 | 8/200 |
| 8 (32) | +11,13 | −3,91 | +8,80 | 14/200 |

Aumentando il numero di finestre cresce il guadagno medio al layer 0. Per otto finestre il contributo osservato è inferiore alla somma dei singoli, con intervallo esplorativo puntuale al 95% da −6,77 a −1,44 pp per l'eccesso. Le dimensioni sono annidate e i conteggi di immagini possono sovrapporsi. I confronti dei gruppi estesi non determinano il sottoinsieme minimo. Al layer 20, per ciascuna delle tre dimensioni, nessuna delle 200 immagini mostra un evento di complementarietà nella generazione tra i due gruppi casuali campionati. [Curve e intervalli](results/curves.csv) · [Figura per dimensione](results/size_depth.pdf)

Nella domanda 37329, al layer 0, il controllo vuoto e le finestre 138 e 71 prese separatamente producono tutti “AirPort”, con score zero. La coppia produce “AirPort Extreme”, con credito pieno.

## Controlli secondari

A parità di prima finestra, al layer 0 il passaggio dal partner casuale a quello adiacente riduce l'eccesso medio con segno di 0,67 pp (IC puntuale 95% da −1,14 a −0,23). Aggiungere quattro finestre di contesto alla coppia casuale cambia l'eccesso medio di −0,22 pp al layer 0 (da −0,50 a +0,04). Anche ai layer 4 e 8 gli intervalli di questo confronto contestuale includono zero. Questi confronti secondari riguardano la scala della massa pesata. [Controlli appaiati](results/paired_controls.csv)
