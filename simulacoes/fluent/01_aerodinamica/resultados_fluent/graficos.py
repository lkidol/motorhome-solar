"""Gráficos de convergência do Cd e do Cl do Fluent (aerodinâmica externa, 100 km/h).

    python3 simulacoes/fluent/01_aerodinamica/resultados_fluent/graficos.py

Lê cd-rfile.out e cl-rfile.out (Report Files do Fluent) e gera cd.png, cl.png, cd_cl.png e resumo.txt.
O valor convergido é a média das últimas 50 iterações.
"""
import pathlib
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
VIRG = FuncFormatter(lambda v, _: f'{v:g}'.replace('.', ',').replace('-', '−'))

AQUI = pathlib.Path(__file__).resolve().parent
RHO, U, A = 1.153, 27.78, 5.314                 # ar a 33 °C, 100 km/h, área frontal
Q = 0.5 * RHO * U ** 2
JANELA = 50
TXT, TXT2, GRADE, SUP = '#191919', '#666666', '#e6e6e6', '#ffffff'
AZUL, LARANJA = '#257de0', '#f47230'

def le(f):
    linhas = [l.split() for l in (AQUI / f).read_text().splitlines()[3:] if l.strip()]
    a = np.array(linhas, float); return a[:, 0], a[:, 1]

def painel(ax, it, v, cor, nome, fmt, ylim):
    m = v[-JANELA:].mean()
    ax.axvspan(it[-JANELA], it[-1], color='#f2f2f2', zorder=0, lw=0)
    ax.plot(it, v, color=cor, lw=2, solid_capstyle='round', zorder=3)
    ax.axhline(m, color=TXT2, lw=1, ls=(0, (4, 3)), zorder=2)
    ax.text(it[-1], m, f'  {nome} = ' + fmt.format(m).replace('.', ',').replace('-', '−'), va='center', ha='left', color=TXT, fontsize=11, fontweight='bold')
    ax.text(it[-JANELA] + 2, ylim[1], f'média das últimas {JANELA} iterações', va='top', ha='left', color=TXT2, fontsize=8.5)
    ax.set_ylim(*ylim); ax.set_xlim(0, it[-1]); ax.set_facecolor(SUP)
    ax.grid(axis='y', color=GRADE, lw=0.8); ax.set_axisbelow(True)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'): ax.spines[s].set_color('#bdbdbd')
    ax.tick_params(colors=TXT2, labelsize=9); ax.yaxis.set_major_formatter(VIRG)
    ax.set_ylabel(nome, color=TXT, fontsize=11, rotation=0, labelpad=18)
    return m

it_d, cd = le('cd-rfile.out'); it_l, cl = le('cl-rfile.out')
cfg = [(it_d, cd, AZUL, 'Cd', '{:.3f}', (0.30, 0.38), 'Coeficiente de arrasto (Cd)'),
       (it_l, cl, LARANJA, 'Cl', '{:.3f}', (-0.32, 0.0), 'Coeficiente de sustentação (Cl) · negativo = força para baixo')]
medias = {}
for it, v, cor, nome, fmt, yl, tit in cfg:
    fig, ax = plt.subplots(figsize=(9, 4.2), facecolor=SUP)
    medias[nome] = painel(ax, it, v, cor, nome, fmt, yl)
    ax.set_xlabel('iteração', color=TXT2, fontsize=10)
    fig.suptitle(f'{tit} — Motorhome Solar, 100 km/h, Fluent k-ω SST', x=0.02, ha='left', color=TXT, fontsize=12)
    fig.tight_layout(rect=(0, 0, 0.9, 1)); fig.savefig(AQUI / f'{nome.lower()}.png', dpi=200); plt.close(fig)
fig, axs = plt.subplots(2, 1, figsize=(9, 7), sharex=True, facecolor=SUP)
for ax, (it, v, cor, nome, fmt, yl, tit) in zip(axs, cfg):
    painel(ax, it, v, cor, nome, fmt, yl); ax.set_title(tit, loc='left', color=TXT, fontsize=11)
axs[1].set_xlabel('iteração', color=TXT2, fontsize=10)
fig.suptitle('Convergência dos coeficientes aerodinâmicos — Motorhome Solar, 100 km/h (Fluent, k-ω SST)', x=0.02, ha='left', color=TXT, fontsize=12)
fig.tight_layout(rect=(0, 0, 0.9, 1)); fig.savefig(AQUI / 'cd_cl.png', dpi=200); plt.close(fig)
cdm, clm = medias['Cd'], medias['Cl']
res = '\n'.join([
    f'Iterações: {int(it_d[-1])}',
    f'Cd = {cdm:.4f}  (variação nas últimas {JANELA} iterações: {np.ptp(cd[-JANELA:]):.5f})',
    f'Cl = {clm:.4f}  (variação nas últimas {JANELA} iterações: {np.ptp(cl[-JANELA:]):.5f})',
    f'Arrasto a 100 km/h:        {cdm * Q * A:.0f} N',
    f'Sustentação a 100 km/h:    {clm * Q * A:.0f} N  (negativo = para baixo)',
    f'Potência de arrasto:       {cdm * Q * A * U / 1000:.1f} kW a 100 km/h',
    f'Pressão dinâmica q = {Q:.1f} Pa; área de referência {A} m²'])
(AQUI / 'resumo.txt').write_text(res + '\n', encoding='utf8'); print(res)
