# Rianalisi CPU dei job VQAv2

L'archivio contiene le mappe e le generazioni originali della calibrazione e della conferma. Per riprodurre anche l'ablation sulle cifre usare il percorso del job padre indicato qui sotto. I comandi vanno eseguiti dalla radice, in una copia di lavoro nuova, con l'ambiente Python 3.11 del progetto.

```bash
parent=artifacts/vqav2/643284.hpc3-head1.unitn.it
digit=artifacts/vqav2-digit/658620.hpc3-head1.unitn.it
mkdir -p "$parent" "$digit" artifacts/vqav2/sources
curl -fsSL https://raw.githubusercontent.com/GT-Vision-Lab/VQA/master/PythonEvaluationTools/vqaEvaluation/vqaEval.py -o artifacts/vqav2/sources/vqaEval.py
tar -xzf experiments/vqav2/results/records.tar.gz -C "$parent"
cp experiments/vqav2/results/plan.json "$parent/"
.venv/bin/python experiments/vqav2/report.py "$parent"
tar -xzf experiments/vqav2/digit_prefix/results/records.tar.gz -C "$digit"
.venv/bin/python experiments/vqav2/digit_prefix/digit.py report "$digit"
```

Il codice verifica l'impronta SHA-256 del valutatore. Gli annotatori, le domande e i riferimenti del campione sono nel [manifest](../input.json). [Conferma](main/RESULTS.md) · [Calibrazione](pilot/RESULTS.md) · [Ablation numerica](../digit_prefix/results/RESULTS.md)
