# Rianalisi CPU del job 642347

Dalla radice di una copia di lavoro nuova, con l'ambiente Python 3.11 del progetto, estrarre i 24 controlli e le 400 misure dalla run. Il report ricarica i confronti storici dal precedente archivio first_token_case.

```bash
run=artifacts/criterion-depth/642347.hpc3-head1.unitn.it
mkdir -p "$run"
tar -xzf experiments/criterion_depth/results/records.tar.gz -C "$run"
.venv/bin/python experiments/criterion_depth/report.py "$run"
```

[Risultati](RESULTS.md) · [Dati per immagine](per_image.csv) · [Protocollo](../PROTOCOL.md)
