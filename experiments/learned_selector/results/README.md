# Rianalisi delle run 665698, 669252 e 669500

Dalla radice del checkout, con l’ambiente Python del progetto, ripristinare le tre directory di run. Il primo archivio comprende le predizioni, le mappe degli insegnanti e i sei checkpoint B/C. Gli altri due contengono i record individuali dello scambio di maschere e del pilota sulle coppie. I manifesti dei campioni sono accanto ai rispettivi protocolli.

```bash
selector=artifacts/learned-selector/665698.hpc3-head1.unitn.it
swap=artifacts/mask-swap/669252.hpc3-head1.unitn.it
pairs=artifacts/vqav2-pairs/669500.hpc3-head1.unitn.it
learned=experiments/learned_selector
pilot=experiments/vqav2/complementary_pairs
mkdir -p "$selector" "$swap" "$pairs"
tar -xzf "$learned/results/records.tar.gz" -C "$selector"
cp "$learned/results/source.sha256" "$selector/"
tar -xzf "$learned/mask_swap/results/records.tar.gz" -C "$swap"
tar -xzf "$pilot/results/records.tar.gz" -C "$pairs"
.venv/bin/python "$learned/selector_report.py" "$selector"
.venv/bin/python "$learned/mask_swap/report_swap.py" "$swap"
.venv/bin/python "$pilot/analyze_pairs.py" "$pairs"
```

Il report VQAv2 usa il valutatore ufficiale in `artifacts/vqav2/sources/vqaEval.py` e ne verifica l’impronta. Le [istruzioni VQAv2](../../vqav2/results/README.md) indicano come scaricarlo. Il file `source.sha256` di ogni run registra i sorgenti al momento dell’inferenza. Dopo il pilota, freeze.py e measure_pairs.py sono stati generalizzati per la conferma a K24. I rispettivi hash del pilota descrivono le versioni storiche.

[Risultati del selettore](summary.json) · [Scambio di maschere](../mask_swap/results/summary.json) · [Pilota VQAv2](../../vqav2/complementary_pairs/results/summary.json)
