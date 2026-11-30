"""Vistas cotadas do Nômade (lateral, superior e frontal) a partir dos STL de cad/stl.

Gera cad/desenhos/vistas_cotadas.pdf (folha geral em 1:50 e uma folha por vista em 1:25, A3) e os PNG
de cada folha. As cotas são medidas na própria geometria; o vão livre, as bitolas e os eixos vêm das
mesmas coordenadas usadas no configurador (Y = s − 3,5, Z = h − 1,1, chão em Z = −1,29).

    python3 ferramentas/vistas.py
"""
import datetime, math, pathlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.backends.backend_pdf import PdfPages

RAIZ = pathlib.Path(__file__).resolve().parent.parent
STL = RAIZ / 'cad' / 'stl'
SAI = RAIZ / 'cad' / 'desenhos'
CHAO = -1.29
MM = 1 / 25.4

# peças externas e a cor de cada uma (o interior e a mecânica escondida ficam de fora)
CORES = {
    'carcaca/carcaca': '#d5d9dd', 'vidro/vidro': '#5d7382', 'rodas/rodas': '#2a2e32',
    'solar/solar': '#4a5260', 'solar/sol_fixo': '#1f2b40', 'solar/gav0': '#1f2b40', 'solar/gav1': '#1f2b40',
    'aberturas/portaD': '#cfd3d7', 'aberturas/portaE': '#cfd3d7', 'aberturas/portaCasa': '#cfd3d7', 'aberturas/janela': '#5d7382',
}
for f in sorted((STL / 'detalhes').glob('*.stl')):
    CORES.setdefault('detalhes/' + f.stem, '#a9b0b6')
for k in ('farolD', 'farolE', 'lantD', 'lantE', 'drl', 'brake3', 'repD', 'repE', 'refletorT'):
    CORES['detalhes/' + k] = '#8a949c'
for k in ('placaD', 'placaT'):
    CORES['detalhes/' + k] = '#eef0f2'


def le(p):
    b = p.read_bytes()
    n = int(np.frombuffer(b[80:84], '<u4')[0])
    a = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    return a['v'].astype(float)


PECAS = {k: le(STL / (k + '.stl')) for k in CORES}
TODOS = np.concatenate([v.reshape(-1, 3) for v in PECAS.values()])


def ext(chaves, eixo):
    v = np.concatenate([PECAS[k].reshape(-1, 3) for k in chaves])
    return v[:, eixo].min(), v[:, eixo].max()


# ---------------- medidas tiradas do modelo ----------------
Y0, Y1 = TODOS[:, 1].min(), TODOS[:, 1].max()                 # comprimento total
XC0, XC1 = ext(['carcaca/carcaca'], 0)                         # largura da carcaça
XA0, XA1 = ext(['detalhes/alargD', 'detalhes/alargT'], 0)      # nos alargadores
XR0, XR1 = ext(['detalhes/retroD', 'detalhes/retroE'], 0)      # nos retrovisores
YC0, YC1 = ext(['carcaca/carcaca'], 1)
ZC0, ZC1 = ext(['carcaca/carcaca'], 2)
ZTOP = TODOS[:, 2].max()
rod = PECAS['rodas/rodas'].reshape(-1, 3)
RAIO = (rod[:, 2].max() - rod[:, 2].min()) / 2
ZEIXO = CHAO + RAIO
yr = rod[:, 1]
EIXO_D = (yr[yr < 0].min() + yr[yr < 0].max()) / 2
EIXO_T = (yr[yr > 0].min() + yr[yr > 0].max()) / 2
xr = rod[:, 0]
LPNEU = xr.max() - xr[xr > 0].min()
BITOLA = 1.70                     # aba Projeto: bitola dianteira (centro dos pneus); a malha da roda tem o aro assimétrico
BITOLA_T = 1.55                   # aba Projeto: centro dos pares do rodado duplo traseiro
D_PNEU = 0.744                    # 225/75 R16C 121/120R
SF0, SF1 = ext(['solar/sol_fixo'], 1)
XSF0, XSF1 = ext(['solar/sol_fixo'], 0)


def angulo(frente):
    """Ângulo de ataque (frente) ou de saída: reta tangente ao pneu que toca a carroceria."""
    yc = EIXO_D if frente else EIXO_T
    corpo = np.concatenate([PECAS[k].reshape(-1, 3) for k in PECAS if k != 'rodas/rodas'])
    dx = (yc - corpo[:, 1]) if frente else (corpo[:, 1] - yc)
    h = corpo[:, 2] - CHAO
    ok = (dx > RAIO * 0.5) & (h < 1.0)
    melhor = math.pi / 2
    for d, hh in zip(dx[ok], h[ok]):
        lo, hi = 0.0, math.pi / 2           # f(θ) = cosθ (h − r) − sinθ d + r: positivo enquanto a reta passa abaixo de P
        f = lambda t: math.cos(t) * (hh - RAIO) - math.sin(t) * d + RAIO
        if f(hi) > 0:
            continue
        for _ in range(40):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if f(m) > 0 else (lo, m)
        melhor = min(melhor, lo)
    return math.degrees(melhor)


A_ATAQUE, A_SAIDA = angulo(True), angulo(False)


# ---------------- desenho ----------------
def projeta(vista):
    """Triângulos projetados (u, v), profundidade e sombreamento para a vista."""
    polys, cores, prof = [], [], []
    for k, tri in PECAS.items():
        if vista == 'lateral':      # lado direito (x < 0), frente à direita
            uv = np.stack([-tri[:, :, 1], tri[:, :, 2]], -1); d = tri[:, :, 0].mean(1); ax = 0
        elif vista == 'superior':   # de cima, frente à direita, lado esquerdo (+x) em cima
            uv = np.stack([-tri[:, :, 1], tri[:, :, 0]], -1); d = -tri[:, :, 2].mean(1); ax = 2
        else:                       # frontal: de frente, lado esquerdo do carro à direita do papel
            uv = np.stack([tri[:, :, 0], tri[:, :, 2]], -1); d = tri[:, :, 1].mean(1); ax = 1
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        nn = np.linalg.norm(n, axis=1); nn[nn == 0] = 1
        luz = np.abs(n[:, ax]) / nn
        base = np.array(matplotlib.colors.to_rgb(CORES[k]))
        c = np.clip(base[None, :] * (0.62 + 0.38 * luz[:, None]), 0, 1)
        polys.append(uv); cores.append(c); prof.append(d)
    P, C, D = np.concatenate(polys), np.concatenate(cores), np.concatenate(prof)
    o = np.argsort(-D)                                   # o mais longe primeiro
    return P[o], C[o]


CACHE = {}


def modelo(ax, vista):
    if vista not in CACHE:
        CACHE[vista] = projeta(vista)
    P, C = CACHE[vista]
    ax.add_collection(PolyCollection(P, facecolors=C, edgecolors=C, linewidths=0.12, antialiased=True, rasterized=True))


TINTA = '#1d2530'


def cota(ax, a, b, off, texto=None, lado='h', esc=1.0, fs=7):
    """Cota entre a e b (coordenadas do papel em m). lado 'h': horizontal deslocada em v por off; 'v': vertical deslocada em u."""
    (u0, v0), (u1, v1) = a, b
    t = texto if texto is not None else f'{round(abs((u1 - u0) if lado == "h" else (v1 - v0)) * 1000):d}'
    kw = dict(color=TINTA, lw=0.45)
    ext_ = 0.06 * esc
    if lado == 'h':
        y = off
        for u, v in ((u0, v0), (u1, v1)):
            ax.plot([u, u], [v + math.copysign(0.03 * esc, y - v), y + math.copysign(ext_, y - v)], **kw)
        ax.annotate('', (u0, y), (u1, y), arrowprops=dict(arrowstyle='<|-|>', color=TINTA, lw=0.45, mutation_scale=5 * esc ** 0.3, shrinkA=0, shrinkB=0))
        ax.text((u0 + u1) / 2, y + 0.035 * esc, t, ha='center', va='bottom', fontsize=fs, color=TINTA,
                bbox=dict(fc='white', ec='none', pad=0.6))
    else:
        x = off
        for u, v in ((u0, v0), (u1, v1)):
            ax.plot([u + math.copysign(0.03 * esc, x - u), x + math.copysign(ext_, x - u)], [v, v], **kw)
        ax.annotate('', (x, v0), (x, v1), arrowprops=dict(arrowstyle='<|-|>', color=TINTA, lw=0.45, mutation_scale=5 * esc ** 0.3, shrinkA=0, shrinkB=0))
        ax.text(x - 0.035 * esc, (v0 + v1) / 2, t, ha='right', va='center', rotation=90, fontsize=fs, color=TINTA,
                bbox=dict(fc='white', ec='none', pad=0.6))


def eixo_centro(ax, p0, p1):
    ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color='#c0392b', lw=0.4, dashes=(8, 2, 1.5, 2))


def chao(ax, u0, u1):
    ax.plot([u0, u1], [CHAO, CHAO], color=TINTA, lw=0.8)
    for u in np.arange(u0, u1, 0.12):
        ax.plot([u, u - 0.06], [CHAO, CHAO - 0.06], color=TINTA, lw=0.3)


def lateral(ax, e=1.0, fs=7):
    modelo(ax, 'lateral')
    chao(ax, -Y1 - 0.3, -Y0 + 0.3)
    for yc in (EIXO_D, EIXO_T):
        eixo_centro(ax, (-yc, CHAO - 0.12), (-yc, ZEIXO + RAIO + 0.12))
        eixo_centro(ax, (-yc - RAIO - 0.1, ZEIXO), (-yc + RAIO + 0.1, ZEIXO))
    # horizontais (frente à direita: u = −Y)
    b1 = CHAO - 0.32 * e
    cota(ax, (-EIXO_D, CHAO), (-YC0, CHAO), b1, esc=e, fs=fs)                       # balanço dianteiro
    cota(ax, (-EIXO_T, CHAO), (-EIXO_D, CHAO), b1, esc=e, fs=fs)                     # entre-eixos
    cota(ax, (-YC1, CHAO), (-EIXO_T, CHAO), b1, esc=e, fs=fs)                        # balanço traseiro
    cota(ax, (-YC1, CHAO), (-YC0, CHAO), b1 - 0.3 * e, esc=e, fs=fs)                  # carcaça
    cota(ax, (-Y1, CHAO), (-Y0, CHAO), b1 - 0.6 * e, esc=e, fs=fs,
         texto=f'{round((Y1 - Y0) * 1000)} (com para-choque e aerofólio)')
    # verticais
    xr_ = -YC1 - 0.35 * e
    cota(ax, (-YC1, CHAO), (-YC1, ZC0), xr_, esc=e, fs=fs, lado='v')                  # vão livre
    cota(ax, (-YC1, CHAO), (-YC1, ZC1), xr_ - 0.3 * e, esc=e, fs=fs, lado='v')        # carroceria
    cota(ax, (-YC1, CHAO), (-YC1, ZTOP), xr_ - 0.6 * e, esc=e, fs=fs, lado='v',
         texto=f'{round((ZTOP - CHAO) * 1000)} (com o painel solar)')
    xf = -YC0 + 0.35 * e
    ax.plot([-EIXO_D, xf + 0.6 * e], [ZEIXO + RAIO, ZEIXO + RAIO], color=TINTA, lw=0.3)
    cota(ax, (-EIXO_D, CHAO), (-EIXO_D, ZEIXO + RAIO), xf + 0.55 * e, esc=e, fs=fs, lado='v',
         texto=f'Ø {round(D_PNEU * 1000)}')
    # ângulos de ataque e de saída
    for frente, ang in ((True, A_ATAQUE), (False, A_SAIDA)):
        yc = EIXO_D if frente else EIXO_T
        th = math.radians(ang)
        s = 1 if frente else -1               # +u para a frente
        tx, tz = -yc + s * RAIO * math.sin(th), CHAO + RAIO * (1 - math.cos(th))
        g = tx - s * (tz - CHAO) / math.tan(th)          # onde a reta toca o chão
        L = 1.5
        ax.plot([g, tx + s * L * math.cos(th)], [CHAO, tz + L * math.sin(th)], color='#2f6f9f', lw=0.5, dashes=(4, 2))
        ax.text(tx + s * 1.25 * math.cos(th), tz + 1.25 * math.sin(th) + 0.06 * e,
                f'{"ataque" if frente else "saída"} {ang:.0f}°', color='#2f6f9f', fontsize=fs - 0.5,
                ha='left' if frente else 'right', va='bottom')


def superior(ax, e=1.0, fs=7):
    modelo(ax, 'superior')
    eixo_centro(ax, (-Y1 - 0.2, 0), (-Y0 + 0.2, 0))
    for yc in (EIXO_D, EIXO_T):
        eixo_centro(ax, (-yc, XR0 - 0.1), (-yc, XR1 + 0.1))
    # larguras (vertical; u à esquerda da traseira)
    ul = -Y1 - 0.3 * e
    cota(ax, (-YC1, XC0), (-YC1, XC1), ul, esc=e, fs=fs, lado='v')                                  # carcaça
    cota(ax, (-YC1, XA0), (-YC1, XA1), ul - 0.3 * e, esc=e, fs=fs, lado='v')                         # alargadores
    cota(ax, (-EIXO_D, XR0), (-EIXO_D, XR1), -Y0 + 0.35 * e, esc=e, fs=fs, lado='v',
         texto=f'{round((XR1 - XR0) * 1000)} (retrovisores)')
    # painel solar fixo
    vt = XC1 + 0.32 * e
    cota(ax, (-SF1, XSF1), (-SF0, XSF1), vt, esc=e, fs=fs, texto=f'{round((SF1 - SF0) * 1000)} (painel solar fixo)')
    cota(ax, (-SF1, XSF0), (-SF1, XSF1), -SF1 + 0.25 * e, esc=e, fs=fs, lado='v')
    vb = XC0 - 0.32 * e
    cota(ax, (-Y1, XC0), (-Y0, XC0), vb, esc=e, fs=fs)


def frontal(ax, e=1.0, fs=7):
    modelo(ax, 'frontal')
    chao(ax, XR0 - 0.4, XR1 + 0.4)
    eixo_centro(ax, (0, CHAO - 0.12), (0, ZTOP + 0.12))
    for s in (-1, 1):
        eixo_centro(ax, (s * BITOLA / 2, CHAO - 0.1), (s * BITOLA / 2, ZEIXO + RAIO + 0.1))
    b = CHAO - 0.3 * e
    cota(ax, (-BITOLA / 2, CHAO), (BITOLA / 2, CHAO), b, esc=e, fs=fs)                                     # bitola
    cota(ax, (XA0, CHAO), (XA1, CHAO), b - 0.3 * e, esc=e, fs=fs)                                           # alargadores
    cota(ax, (XC0, ZC1), (XC1, ZC1), ZTOP + 0.3 * e, esc=e, fs=fs)                                           # carcaça
    cota(ax, (XR0, 0.43), (XR1, 0.43), ZTOP + 0.6 * e, esc=e, fs=fs, texto=f'{round((XR1 - XR0) * 1000)} (retrovisores)')
    xv = XR1 + 0.35 * e
    cota(ax, (XC1, CHAO), (XC1, ZC0), xv, esc=e, fs=fs, lado='v')
    cota(ax, (XC1, CHAO), (XC1, ZTOP), xv + 0.3 * e, esc=e, fs=fs, lado='v')


VISTAS = {
    'lateral': ('Vista lateral direita', lateral, (-Y1 - 1.6, -Y0 + 0.9), (CHAO - 1.35, ZTOP + 0.35)),
    'superior': ('Vista superior', superior, (-Y1 - 1.0, -Y0 + 0.9), (XR0 - 0.75, XR1 + 0.75)),
    'frontal': ('Vista frontal', frontal, (XR0 - 0.95, XR1 + 1.05), (CHAO - 0.95, ZTOP + 0.95)),
}


def eixos(fig, x_mm, y_mm, xl, yl, escala):
    W, H = fig.get_size_inches() / MM
    w = (xl[1] - xl[0]) * 1000 / escala
    h = (yl[1] - yl[0]) * 1000 / escala
    ax = fig.add_axes([x_mm / W, y_mm / H, w / W, h / H])
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect('equal'); ax.axis('off')
    return ax, w, h


def moldura(fig, titulo, escala):
    W, H = fig.get_size_inches() / MM
    a = fig.add_axes([0, 0, 1, 1]); a.set_xlim(0, W); a.set_ylim(0, H); a.axis('off')
    a.add_patch(plt.Rectangle((10, 10), W - 20, H - 20, fill=False, lw=1.0, ec=TINTA))
    x0, y0, w, h = W - 10 - 170, 10, 170, 32
    a.add_patch(plt.Rectangle((x0, y0), w, h, fill=False, lw=0.8, ec=TINTA))
    a.plot([x0, x0 + w], [y0 + 16, y0 + 16], color=TINTA, lw=0.5)
    a.plot([x0 + 110, x0 + 110], [y0, y0 + 16], color=TINTA, lw=0.5)
    a.text(x0 + 4, y0 + 24, 'NÔMADE', fontsize=15, weight='bold', color=TINTA, va='center')
    a.text(x0 + 58, y0 + 24, 'Motorhome elétrico solar', fontsize=8, color=TINTA, va='center')
    a.text(x0 + 4, y0 + 11, titulo, fontsize=8, color=TINTA, va='center')
    a.text(x0 + 4, y0 + 5, 'Cotas em mm · 1º diedro · fonte: modelo 3D (cad/stl)', fontsize=5.5, color='#555', va='center')
    a.text(x0 + 114, y0 + 11, f'Escala 1:{escala}  ·  A3', fontsize=7.5, color=TINTA, va='center')
    a.text(x0 + 114, y0 + 5, datetime.date.today().strftime('%d/%m/%Y'), fontsize=6, color='#555', va='center')
    return a


def rotulo(fig, x_mm, y_mm, txt):
    W, H = fig.get_size_inches() / MM
    fig.text(x_mm / W, y_mm / H, txt, fontsize=8, weight='bold', color=TINTA, ha='center', va='top')


def folha_geral(pdf):
    esc = 50
    fig = plt.figure(figsize=(420 * MM, 297 * MM))
    moldura(fig, 'Vistas principais', esc)
    tl, fl, xl, yl = VISTAS['lateral']
    tf, ff, xf, yf = VISTAS['frontal']
    ts, fs_, xs, ys = VISTAS['superior']
    # 1º diedro: a vista de frente do carro (que está virado para a direita) fica à esquerda da lateral; a superior, embaixo
    axl, wl, hl = eixos(fig, 140, 165, xl, yl, esc); fl(axl, e=1.0, fs=6.5)
    axf, wf, hf = eixos(fig, 140 - 20 - (xf[1] - xf[0]) * 1000 / esc, 165 + (yl[0] - yf[0]) * 1000 / esc, xf, yf, esc); ff(axf, e=1.0, fs=6.5)
    axs, ws, hs = eixos(fig, 140, 165 - 15 - (ys[1] - ys[0]) * 1000 / esc, xs, ys, esc); fs_(axs, e=1.0, fs=6.5)
    rotulo(fig, 140 + wl / 2, 165 + hl + 8, tl.upper())
    rotulo(fig, 140 - 20 - wf / 2, 165 + hl + 8, tf.upper())
    rotulo(fig, 140 + ws / 2, 165 - 15 + 6, ts.upper())
    notas = [f'Entre-eixos {round((EIXO_T - EIXO_D) * 1000)} · bitola {round(BITOLA * 1000)} na frente e {round(BITOLA_T * 1000)} atrás (rodado duplo)',
             f'Pneus 225/75 R16C 121/120R (170 km/h) · Ø {round(D_PNEU * 1000)} · rodado duplo atrás',
             f'Ângulos: ataque {A_ATAQUE:.0f}° · saída {A_SAIDA:.0f}°',
             'Painel solar fixo 4 × Trina 510 W; gavetas recolhidas']
    W, H = fig.get_size_inches() / MM
    for i, n in enumerate(notas):
        fig.text(18 / W, (60 - i * 6) / H, n, fontsize=7, color=TINTA)
    pdf.savefig(fig, dpi=300); fig.savefig(SAI / 'vistas_geral.png', dpi=200); plt.close(fig)


def folha(pdf, chave):
    esc = 25
    t, f, xl, yl = VISTAS[chave]
    fig = plt.figure(figsize=(420 * MM, 297 * MM))
    moldura(fig, t, esc)
    w = (xl[1] - xl[0]) * 1000 / esc; h = (yl[1] - yl[0]) * 1000 / esc
    x0 = (420 - w) / 2; y0 = max(48, (297 - h) / 2 + 8)
    ax, _, _ = eixos(fig, x0, y0, xl, yl, esc)
    f(ax, e=0.7, fs=8)
    rotulo(fig, 210, min(285, y0 + h + 6), t.upper())
    pdf.savefig(fig, dpi=300); fig.savefig(SAI / f'vista_{chave}.png', dpi=200); plt.close(fig)


if __name__ == '__main__':
    SAI.mkdir(parents=True, exist_ok=True)
    with PdfPages(SAI / 'vistas_cotadas.pdf') as pdf:
        folha_geral(pdf)
        for k in ('lateral', 'superior', 'frontal'):
            folha(pdf, k)
    print(f'comprimento {Y1 - Y0:.3f} m · carcaça {YC1 - YC0:.3f} × {XC1 - XC0:.3f} × {ZC1 - ZC0:.3f} m')
    print(f'alargadores {XA1 - XA0:.3f} · retrovisores {XR1 - XR0:.3f} · altura {ZTOP - CHAO:.3f} · vão {ZC0 - CHAO:.3f}')
    print(f'entre-eixos {EIXO_T - EIXO_D:.3f} · bitola {BITOLA:.3f} · Ø roda {2 * RAIO:.3f} · pneu {LPNEU:.3f}')
    print(f'ataque {A_ATAQUE:.1f}° · saída {A_SAIDA:.1f}° · solar fixo {SF1 - SF0:.3f} × {XSF1 - XSF0:.3f}')
