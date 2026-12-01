# Rianalisi delle run 665698 e 669500

Dalla radice del checkout, con l’ambiente Python del progetto, ripristinare le due directory di run. Il primo archivio comprende le predizioni, le mappe degli insegnanti e i sei checkpoint B/C. Il secondo contiene i record individuali del pilota sulle coppie. I manifesti dei campioni sono accanto ai rispettivi protocolli.

```bash
selector=artifacts/learned-selector/665698.hpc3-head1.unitn.it
pairs=artifacts/vqav2-pairs/669500.hpc3-head1.unitn.it
learned=experiments/learned_selector
pilot=experiments/vqav2/complementary_pairs
mkdir -p "$selector" "$pairs"
tar -xzf "$learned/results/records.tar.gz" -C "$selector"
cp "$learned/results/source.sha256" "$selector/"
tar -xzf "$pilot/results/records.tar.gz" -C "$pairs"
.venv/bin/python "$learned/selector_report.py" "$selector"
.venv/bin/python "$pilot/analyze_pairs.py" "$pairs"
```

Il report VQAv2 usa il valutatore ufficiale in `artifacts/vqav2/sources/vqaEval.py` e ne verifica l’impronta. Le [istruzioni VQAv2](../../vqav2/results/README.md) indicano come scaricarlo. Il file `source.sha256` di ogni run registra i sorgenti al momento dell’inferenza. Dopo il pilota, freeze.py e measure_pairs.py sono stati generalizzati per la conferma a K24. I rispettivi hash del pilota descrivono le versioni storiche.

[Risultati del selettore](summary.json) · [Pilota VQAv2](../../vqav2/complementary_pairs/results/summary.json)
