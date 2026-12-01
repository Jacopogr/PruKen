"""Create the Italian report and the paired budget/depth figure from audited summaries."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def number(x):
    return f'{x:.2f}'.replace('.',',')


def estimate(stats):
    lo,hi=stats['ci95_pp']
    return f"{number(stats['mean_pp'])} [{number(lo)}, {number(hi)}]"


def write(folder):
    s=json.loads((folder/'summary.json').read_text())
    fig,ax=plt.subplots(figsize=(7,4))
    for k,offset,color in [(0,-.06,'#27638d'),(3,.06,'#b34a29')]:
        cells=[s['cells'][f'{k}/{b}']['simple_minus_first'] for b in (4,72,144)]
        y=[c['mean_pp'] for c in cells]
        err=[[abs(c['ci95_pp'][end]-c['mean_pp']) for c in cells] for end in (0,1)]
        ax.errorbar([i+offset for i in range(3)],y,yerr=err,marker='o',capsize=4,label=f'K{k}',color=color)
    ax.axhline(0,color='0.5',lw=1)
    ax.set_xticks(range(3),['4','72','144'])
    ax.set_xlabel('Patch conservate')
    ax.set_ylabel('Semplice meno primo token\n(punti di score TextVQA)')
    ax.legend();ax.spines[['right','top']].set_visible(False)
    fig.tight_layout();fig.savefig(folder/'budget_depth.pdf');plt.close(fig)
    p=s['primary']
    decision='superato' if p['ci95_pp'][0]>0 else 'insoddisfatto'
    lines=['# Trasferimento del criterio semplice al regime di pruning del paper','',
      f"Su {s['images']} immagini TextVQA distinte la differenza primaria a K3/72 è {estimate(p)} pp, IC appaiato 95%. Criterio prespecificato {decision}.",
      '', '| Layer | Patch | Primo token (%) | Semplice (%) | Random (%) | Semplice meno primo (pp, IC 95%) | Migliori / pari / peggiori |',
      '|---|---:|---:|---:|---:|---|---|']
    for cell,r in s['cells'].items():
        k,b=cell.split('/')
        scores=r['scores_pct']; d=r['simple_minus_first']
        lines.append(f"| {k} | {b} | {number(scores['first'])} | {number(scores['simple'])} | {number(scores['random_mean'])} | {estimate(d)} | {d['improved']} / {d['tied']} / {d['worse']} |")
    lines += ['',f"Ancora sui sei quartetti originali a K0: {estimate(s['anchor'])} pp. Cambio del contrasto passando alle finestre a K0/4: {estimate(s['candidate_change_at_4'])} pp.",
      '',f"Effetto del budget sul vantaggio del semplice (4 meno 72 patch): K0 {estimate(s['four_minus_72']['0'])} pp, K3 {estimate(s['four_minus_72']['3'])} pp.",
      '',f"Audit di {s['conditions']} condizioni distinte entro immagine e layer. {s['truncated']} generazioni al limite di 128 token, incluse. Gli intervalli secondari sono puntuali. Entrambi i criteri usano le annotazioni umane. La posizione delle patch viene selezionata ordinando 576 valori, come nel codice upstream.",
      '', '[Protocollo](../PROTOCOL.txt) · [Stime, confronti con Random e sovrapposizioni](summary.json) · [Score individuali](per_image.csv) · [Figura](budget_depth.pdf)']
    (folder/'RESULTS.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path)
    write(p.parse_args().folder)
