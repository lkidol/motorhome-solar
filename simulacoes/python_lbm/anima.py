"""Animação, figuras e comparação com o Fluent a partir de simulacoes/python_lbm/resultados/campos.npz.

    python3 simulacoes/python_lbm/anima.py --fluent-cd 0.36 [--fluent-cl -0.1]

Gera em simulacoes/python_lbm/resultados/:
  escoamento.mp4 / escoamento.gif   velocidade no plano de simetria (vista lateral) e a meia altura (vista de cima)
  medias.png                        velocidade média e Cp médio no plano de simetria
  historico.png                     Cd e Cl ao longo do tempo, com a média e o valor do Fluent
  COMPARACAO.md                     tabela Fluent x Python
"""
import argparse, json, pathlib, subprocess, shutil
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import animation, colors

RES = pathlib.Path(__file__).resolve().parent / 'resultados'
U_FIS, RHO, A_REF = 27.78, 1.153, 5.314

ap = argparse.ArgumentParser()
ap.add_argument('--fluent-cd', type=float); ap.add_argument('--fluent-cl', type=float)
ap.add_argument('--sufixo', default='')
a = ap.parse_args()
d = np.load(RES / f'campos{a.sufixo}.npz'); r = json.loads((RES / f'resultados{a.sufixo}.json').read_text())
dx, Y0, chao = float(d['dx']), float(d['Y0']), float(d['chao'])
lado, topo = d['lado'].astype(np.float32), d['topo'].astype(np.float32)
sl, st = d['sol_lado'] > 0, d['sol_topo'] > 0
NX, NY = sl.shape; NZ = st.shape[1]
H = d['hist']; m0 = int(d['media_desde'])
dt = r['tempo_fisico_s'] / r['passos']
ext_l = [Y0, Y0 + NX * dx, chao, chao + NY * dx]
ext_t = [Y0, Y0 + NX * dx, -NZ * dx, NZ * dx]
espelha = lambda m: np.concatenate([m[:, ::-1], m], axis=1)       # meia vista de cima -> carro inteiro
cmap = plt.get_cmap('turbo').copy(); cmap.set_bad('#2b2f33')
Ylim = (-3.5 - 4.0, 3.5 + 9.0)

# ---------------- animação ----------------
fig = plt.figure(figsize=(12.8, 7.2), facecolor='#0d1013')
gs = fig.add_gridspec(2, 1, height_ratios=[1, 1.15], hspace=0.12, left=0.06, right=0.93, top=0.9, bottom=0.07)
axL, axT = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
for ax in (axL, axT):
    ax.set_facecolor('#0d1013'); ax.tick_params(colors='#9aa3ab', labelsize=8)
    for s in ax.spines.values(): s.set_color('#3a4046')
imL = axL.imshow(np.ma.masked_where(sl.T, lado[0].T), origin='lower', extent=ext_l, cmap=cmap, vmin=0, vmax=1.5, interpolation='bilinear', aspect='equal')
imT = axT.imshow(np.ma.masked_where(espelha(st).T, espelha(topo[0]).T), origin='lower', extent=ext_t, cmap=cmap, vmin=0, vmax=1.5, interpolation='bilinear', aspect='equal')
axL.set_xlim(*Ylim); axL.set_ylim(chao, chao + 5.0); axT.set_xlim(*Ylim); axT.set_ylim(-4.0, 4.0)
axL.set_ylabel('altura Z (m)', color='#9aa3ab', fontsize=9); axT.set_ylabel('lateral X (m)', color='#9aa3ab', fontsize=9)
axT.set_xlabel('Y (m) — o ar vem da esquerda a 100 km/h', color='#9aa3ab', fontsize=9)
axL.text(0.01, 0.92, 'Vista lateral (linha de centro)', transform=axL.transAxes, color='w', fontsize=10)
axT.text(0.01, 0.93, 'Vista de cima (meia altura do carro)', transform=axT.transAxes, color='w', fontsize=10)
cb = fig.colorbar(imT, cax=fig.add_axes([0.945, 0.12, 0.012, 0.72])); cb.set_label('|u| / U∞', color='#cfd5da'); cb.ax.tick_params(colors='#9aa3ab', labelsize=8)
tit = fig.suptitle('', color='w', fontsize=13, x=0.06, ha='left')
passos_q = np.linspace(0, r['passos'] - 1, len(lado)).astype(int)
def quadro(n):
    imL.set_data(np.ma.masked_where(sl.T, lado[n].T)); imT.set_data(np.ma.masked_where(espelha(st).T, espelha(topo[n]).T))
    p = passos_q[n]; ini = max(0, p - 300)
    cd = H[ini:p + 1, 1].mean()
    tit.set_text(f'Motorhome Solar · Lattice Boltzmann 3D (Python) · t = {p*dt:4.2f} s · Cd (média móvel) = {cd:5.3f}')
    return imL, imT, tit
ani = animation.FuncAnimation(fig, quadro, frames=len(lado), blit=False)
mp4 = RES / f'escoamento{a.sufixo}.mp4'
ani.save(mp4, writer=animation.FFMpegWriter(fps=20, bitrate=3000, codec='libx264', extra_args=['-pix_fmt', 'yuv420p']))
plt.close(fig)
if shutil.which('ffmpeg'):
    gif = RES / f'escoamento{a.sufixo}.gif'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(mp4), '-vf',
                    'fps=12,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=bayer', str(gif)], check=True)

# ---------------- médias ----------------
fig, ax = plt.subplots(2, 1, figsize=(12, 7))
um, cp = d['um_lado'], d['cp_lado']
i0 = ax[0].imshow(np.ma.masked_where(sl.T, um.T), origin='lower', extent=ext_l, cmap=cmap, vmin=0, vmax=1.5, aspect='equal')
i1 = ax[1].imshow(np.ma.masked_where(sl.T, cp.T), origin='lower', extent=ext_l, cmap='RdBu_r', vmin=-1.2, vmax=1.2, aspect='equal')
ax[0].set_title('Velocidade média |u|/U∞ — plano de simetria'); ax[1].set_title('Cp médio — plano de simetria')
for x, im in zip(ax, (i0, i1)):
    x.set_xlim(*Ylim); x.set_ylim(chao, chao + 5.0); fig.colorbar(im, ax=x, fraction=0.025)
plt.tight_layout(); plt.savefig(RES / f'medias{a.sufixo}.png', dpi=110); plt.close(fig)

# ---------------- histórico ----------------
t = H[:, 0] * dt
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.plot(t, H[:, 1], lw=0.6, color='#2a6fdb', alpha=0.6, label='Cd instantâneo')
ax.plot(t, H[:, 2], lw=0.6, color='#d0703a', alpha=0.6, label='Cl instantâneo')
ax.axvspan(t[m0], t[-1], color='#e8eef5', zorder=0, label='janela da média')
ax.axhline(r['Cd_corrigido_bloqueio'], color='#2a6fdb', ls='--', label=f"Cd médio (corrigido) = {r['Cd_corrigido_bloqueio']:.3f}")
ax.axhline(r['Cl_corrigido_bloqueio'], color='#d0703a', ls='--', label=f"Cl médio (corrigido) = {r['Cl_corrigido_bloqueio']:.3f}")
if a.fluent_cd is not None: ax.axhline(a.fluent_cd, color='k', ls=':', label=f'Cd Fluent = {a.fluent_cd:.3f}')
if a.fluent_cl is not None: ax.axhline(a.fluent_cl, color='#7a3d1a', ls=':', label=f'Cl Fluent = {a.fluent_cl:.3f}')
ax.set_ylim(-1.5, 2.5); ax.set_xlabel('tempo físico (s)'); ax.legend(fontsize=8, ncol=2, loc='upper right'); ax.grid(alpha=0.3)
plt.tight_layout(); plt.savefig(RES / f'historico{a.sufixo}.png', dpi=110); plt.close(fig)

# ---------------- comparação ----------------
q = 0.5 * RHO * U_FIS ** 2
def linha(nome, f, p, fmt='{:.3f}', und=''):
    fs = fmt.format(f) + und if f is not None else 'preencher'
    dif = f'{(p - f) / abs(f) * 100:+.0f} %' if f not in (None, 0) else '—'
    return f'| {nome} | {fs} | {fmt.format(p)}{und} | {dif} |'
cdp, clp = r['Cd_corrigido_bloqueio'], r['Cl_corrigido_bloqueio']
L = ['# Fluent x Python (Lattice Boltzmann)', '',
     'Carro inteiro a 100 km/h (27,78 m/s), ar a 33 °C (ρ = 1,153 kg/m³), área de referência 5,314 m².', '',
     '| Grandeza | Fluent (k-ω SST, 378 mil células) | Python (LBM 3D + LES) | Diferença |', '|---|---|---|---|',
     linha('Cd', a.fluent_cd, cdp), linha('Cl', a.fluent_cl, clp),
     linha('Arrasto a 100 km/h', None if a.fluent_cd is None else a.fluent_cd * q * A_REF, cdp * q * A_REF, '{:.0f}', ' N'),
     linha('Potência de arrasto a 100 km/h', None if a.fluent_cd is None else a.fluent_cd * q * A_REF * U_FIS / 1000, cdp * q * A_REF * U_FIS / 1000, '{:.1f}', ' kW'),
     '', '## Detalhes da simulação em Python', '',
     f"- Método: {r['metodo']}.",
     f"- Grade: {r['grade'][0]} × {r['grade'][1]} × {r['grade'][2]} = {r['celulas']/1e6:.1f} milhões de células cúbicas de {r['dx_m']*100:.0f} cm (meio carro).",
     f"- Tempo simulado: {r['tempo_fisico_s']:.2f} s ({r['passos']} passos); média na segunda metade. Tempo de computação: {r['tempo_computacao_min']:.0f} min em 4 núcleos.",
     f"- Cd sem correção de bloqueio: {r['Cd']:.3f} ± {r['Cd_desvio']:.3f} (desvio das oscilações da esteira); Cl: {r['Cl']:.3f} ± {r['Cl_desvio']:.3f}.",
     f"- Bloqueio do domínio: {r['bloqueio']*100:.1f} %; correção Cd/(1+ε)².",
     f"- Área frontal nos voxels: {r['area_frontal_voxels_m2']:.2f} m² (STL: 5,314 m²).",
     f"- Cp na tomada de ar do radiador: {r['Cp_tomada_radiador']:.2f} (pressão total ≈ {r['Cp_tomada_radiador']*q:.0f} Pa a 100 km/h).",
     f"- Reynolds da simulação: {r['Re_rede']:.0e} (real: {r['Re_real']:.1e}); Mach de rede {r['mach_rede']:.2f}.", '',
     '## Como ler a diferença', '',
     '- O Fluent resolve a camada-limite (camadas prismáticas e funções de parede); o LBM usa células cúbicas de 6 cm sem lei de parede, então capta bem a pressão (que domina o arrasto deste carro) e mal o atrito.',
     '- A folga de 0,19 m sob o carro tem só 3 células no LBM. O escoamento por baixo é o que mais pesa no Cl, por isso o Cl do LBM é o número menos confiável.',
     '- O LBM é transiente (LES) e mostra a esteira oscilando; o Fluent em regime permanente (RANS) dá a média direto.',
     '- Uma diferença de 10 a 20 % no Cd entre os dois métodos é normal nessa resolução; se for maior, refine a grade do LBM (`--dx 0.05`).', '',
     'Arquivos: `escoamento.mp4`/`escoamento.gif` (animação), `medias.png`, `historico.png`, `resultados.json`.']
(RES / f'COMPARACAO{a.sufixo}.md').write_text('\n'.join(L) + '\n', encoding='utf8')
print('\n'.join(L[:12]))
