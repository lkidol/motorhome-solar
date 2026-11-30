"""Desenho técnico do Nômade em folha A3 conforme as normas ABNT, a partir dos STL de cad/stl.

    python3 ferramentas/desenho_abnt.py

Gera cad/desenhos/NMD-001_conjunto_externo.pdf (vetorial) e um PNG de conferência.

Normas seguidas:
- NBR 10068: folha A3 (420 × 297 mm), margem de 25 mm à esquerda e 7 mm nas demais, quadro em linha larga,
  marcas de centro e sistema de referência por malha (1 a 8, A a F).
- NBR 10582: legenda de 178 mm no canto inferior direito, com o símbolo do diedro, e quadro de revisões acima dela.
- NBR 8403: linha contínua larga (0,25 mm) para arestas e contornos visíveis; contínua estreita (0,13 mm) para
  cotas, linhas de chamada e solo; traço e ponto estreita para eixos e linhas de simetria. Linhas ocultas omitidas.
- NBR 10067: 1º diedro, vista principal (lateral esquerda do veículo), vista de frente à direita, vista traseira
  à esquerda e vista superior abaixo; perspectiva isométrica na faixa de baixo.
- NBR 8196: escala 1:50.
- NBR 10126: cotas em milímetros sem unidade, setas cheias, texto acima da linha de cota e legível de baixo ou
  da direita; linhas de chamada afastadas 1 mm do contorno e passando 2 mm da linha de cota.
- NBR 8402: caligrafia técnica (osifont, ISO 3098), alturas de 2,5, 3,5, 5 e 7 mm.

As arestas vêm da própria malha: dobras acima de 40° entre faces vizinhas, bordas livres e silhuetas de cada
vista. As escondidas são removidas por um z-buffer (2,5 mm por pixel no modelo).
"""
import math, pathlib, sys
import numpy as np
from numba import njit
from scipy.ndimage import minimum_filter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon, Circle, Arc

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import vistas as V                                       # geometria e medidas já tiradas dos STL

RAIZ = V.RAIZ
SAI = V.SAI
FONTE = pathlib.Path(__file__).resolve().parent / 'fontes' / 'osifont-lgpl3fe.ttf'
font_manager.fontManager.addfont(str(FONTE))
NOME_FONTE = font_manager.FontProperties(fname=str(FONTE)).get_name()
plt.rcParams.update({'font.family': NOME_FONTE, 'pdf.fonttype': 42, 'lines.scale_dashes': False,
                     'lines.solid_capstyle': 'round', 'lines.solid_joinstyle': 'round'})

ESC = 50                                  # 1:50
K = 1000.0 / ESC                          # mm de papel por metro do modelo
PT = 72 / 25.4                            # pontos por mm
LARGA, ESTREITA, QUADRO = 0.25, 0.13, 0.7 # NBR 8403 (grupo de linhas 0,25)
TINTA = 'black'
TRACO_PONTO = (0, (12 * PT, 1.5 * PT, 0.6 * PT, 1.5 * PT))
H_COTA, H_TXT, H_TIT = 2.5, 3.5, 5.0      # NBR 8402 (mm)
MM2PT = PT                                # altura da letra em pt ≈ altura de maiúscula / 0,7
def fs(h): return h * PT / 0.72           # tamanho da fonte para a altura de maiúscula h (osifont: cap ≈ 0,72 em)

# ---------------- malhas ----------------
PECAS = {k: v for k, v in V.PECAS.items()}


def malha(tris, tol=1e-4):
    v = tris.reshape(-1, 3)
    chave = np.round(v / tol).astype(np.int64)
    uniq, inv = np.unique(chave, axis=0, return_inverse=True)
    vert = np.zeros((len(uniq), 3)); np.add.at(vert, inv.ravel(), v); vert /= np.bincount(inv.ravel())[:, None]
    F = inv.reshape(-1, 3)
    ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
    F = F[ok]
    n = np.cross(vert[F[:, 1]] - vert[F[:, 0]], vert[F[:, 2]] - vert[F[:, 0]])
    a = np.linalg.norm(n, axis=1); ok = a > 1e-12
    F, n = F[ok], n[ok] / a[ok, None]
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); E.sort(axis=1)
    fi = np.tile(np.arange(len(F)), 3)
    o = np.lexsort((E[:, 1], E[:, 0])); E, fi = E[o], fi[o]
    novo = np.r_[True, np.any(E[1:] != E[:-1], axis=1)]
    gid = np.cumsum(novo) - 1; ng = gid[-1] + 1
    cont = np.bincount(gid, minlength=ng)
    ini = np.flatnonzero(novo)
    f1 = fi[ini]; f2 = np.where(cont >= 2, fi[np.minimum(ini + 1, len(fi) - 1)], -1)
    Eu = E[ini]
    dobra = np.zeros(ng, bool)
    par = cont == 2
    cosang = np.einsum('ij,ij->i', n[f1[par]], n[f2[par]])
    dobra[par] = cosang < math.cos(math.radians(40))
    dobra[cont != 2] = True                      # bordas livres e arestas não manifold
    return dict(v=vert, F=F, n=n, E=Eu, f1=f1, f2=f2, dobra=dobra)


MALHAS = {k: malha(v) for k, v in PECAS.items()}
TRIS = np.concatenate(list(PECAS.values()))


def estacionado():
    """Troca as peças que mudam com o carro estacionado (gavetas solares abertas, trilhos e degrau estendido),
    exportadas por `ABERTO=1 SAIDA=<pasta temporária> node ferramentas/exporta_stl.js`; da exportação
    só se copiam para cad/stl_estacionado/ as gavetas, os trilhos (solar/solar) e o degrau externo."""
    global TRIS
    pasta = RAIZ / 'cad' / 'stl_estacionado'
    for f in sorted(pasta.rglob('*.stl')):
        k = str(f.relative_to(pasta))[:-4]
        if k in PECAS:
            PECAS[k] = V.le(f); MALHAS[k] = malha(PECAS[k])
    TRIS = np.concatenate(list(PECAS.values()))

# ---------------- vistas (1º diedro) ----------------
# (u, v) no papel e profundidade d (maior = mais perto do observador); 'dir' aponta para o observador
VISTAS = {
    'principal': dict(u=lambda p: p[..., 1], v=lambda p: p[..., 2], d=lambda p: p[..., 0], dir=(1, 0, 0)),   # lateral esquerda
    'frente':    dict(u=lambda p: p[..., 0], v=lambda p: p[..., 2], d=lambda p: -p[..., 1], dir=(0, -1, 0)),
    'traseira':  dict(u=lambda p: -p[..., 0], v=lambda p: p[..., 2], d=lambda p: p[..., 1], dir=(0, 1, 0)),
    'superior':  dict(u=lambda p: p[..., 1], v=lambda p: -p[..., 0], d=lambda p: p[..., 2], dir=(0, 0, 1)),
}
# perspectiva isométrica: observador acima, à frente e à esquerda do veículo (direção (1, −1, 1))
_D = np.array([1.0, -1.0, 1.0]) / math.sqrt(3); _R = np.array([1.0, 1.0, 0.0]) / math.sqrt(2); _U = np.array([-1.0, 1.0, 2.0]) / math.sqrt(6)
VISTAS['iso'] = dict(u=lambda p: p @ _R, v=lambda p: p @ _U, d=lambda p: p @ _D, dir=tuple(_D))
PIX = 0.0025


@njit(cache=True)
def rasteriza(P, W, H):
    buf = np.full((H, W), -1e9)
    for t in range(P.shape[0]):
        x0, y0, z0 = P[t, 0]; x1, y1, z1 = P[t, 1]; x2, y2, z2 = P[t, 2]
        ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(ar) < 1e-12:
            continue
        i0 = max(int(math.floor(min(x0, x1, x2))), 0); i1 = min(int(math.ceil(max(x0, x1, x2))), W - 1)
        j0 = max(int(math.floor(min(y0, y1, y2))), 0); j1 = min(int(math.ceil(max(y0, y1, y2))), H - 1)
        for j in range(j0, j1 + 1):
            py = j + 0.5
            for i in range(i0, i1 + 1):
                px = i + 0.5
                w0 = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / ar
                w1 = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / ar
                w2 = 1.0 - w0 - w1
                if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6:
                    continue
                z = w0 * z0 + w1 * z1 + w2 * z2
                if z > buf[j, i]:
                    buf[j, i] = z
    return buf


@njit(cache=True)
def trechos(A, B, buf, u0, v0, pix, tol):
    """Partes visíveis de cada aresta A→B (u, v, d), amostradas a cada meio pixel."""
    H, W = buf.shape
    out = np.empty((A.shape[0] * 4, 4)); k = 0
    for e in range(A.shape[0]):
        du = B[e, 0] - A[e, 0]; dv = B[e, 1] - A[e, 1]
        n = max(2, int(math.hypot(du, dv) / (pix * 0.5)) + 1)
        dentro = False; su = sv = 0.0; lu = lv = 0.0
        for s in range(n):
            t = s / (n - 1)
            u = A[e, 0] + du * t; v = A[e, 1] + dv * t; d = A[e, 2] + (B[e, 2] - A[e, 2]) * t
            i = int((u - u0) / pix); j = int((v - v0) / pix)
            vis = True
            if 0 <= i < W and 0 <= j < H:
                vis = d >= buf[j, i] - tol
            if vis:
                if not dentro:
                    su = u; sv = v; dentro = True
                lu = u; lv = v
            elif dentro:
                if k >= out.shape[0]:
                    novo = np.empty((out.shape[0] * 2, 4)); novo[:k] = out[:k]; out = novo
                out[k, 0] = su; out[k, 1] = sv; out[k, 2] = lu; out[k, 3] = lv; k += 1; dentro = False
        if dentro:
            if k >= out.shape[0]:
                novo = np.empty((out.shape[0] * 2, 4)); novo[:k] = out[:k]; out = novo
            out[k, 0] = su; out[k, 1] = sv; out[k, 2] = lu; out[k, 3] = lv; k += 1
    return out[:k]


def arestas_visiveis(nome):
    vw = VISTAS[nome]; dvec = np.array(vw['dir'], float)
    T = TRIS
    P = np.stack([vw['u'](T), vw['v'](T), vw['d'](T)], axis=-1)
    u0, v0 = P[..., 0].min() - 0.02, P[..., 1].min() - 0.02
    W = int((P[..., 0].max() + 0.02 - u0) / PIX) + 1; H = int((P[..., 1].max() + 0.02 - v0) / PIX) + 1
    Pp = P.copy(); Pp[..., 0] = (P[..., 0] - u0) / PIX; Pp[..., 1] = (P[..., 1] - v0) / PIX
    buf = minimum_filter(rasteriza(Pp, W, H), size=3, mode='constant', cval=-1e9)
    segs = []
    for m in MALHAS.values():
        dot = m['n'] @ dvec
        f2 = m['f2']; tem2 = f2 >= 0
        sil = np.zeros(len(m['E']), bool)
        sil[tem2] = (dot[m['f1'][tem2]] > 1e-3) != (dot[f2[tem2]] > 1e-3)
        sel = m['dobra'] | sil
        # dobras entre duas faces de costas nunca aparecem
        costas = tem2 & (dot[m['f1']] < -1e-3) & (dot[np.where(tem2, f2, 0)] < -1e-3)
        sel &= ~costas
        E = m['E'][sel]
        if not len(E):
            continue
        pa, pb = m['v'][E[:, 0]], m['v'][E[:, 1]]
        A = np.stack([vw['u'](pa), vw['v'](pa), vw['d'](pa)], 1); B = np.stack([vw['u'](pb), vw['v'](pb), vw['d'](pb)], 1)
        segs.append(trechos(A, B, buf, u0, v0, PIX, 0.012))
    S = np.concatenate(segs)
    S = S[np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]) > 1e-4]
    return S


# ---------------- primitivas de desenho (tudo em mm de papel) ----------------
class Folha:
    def __init__(self):
        self.fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1]); self.ax.set_xlim(0, 420); self.ax.set_ylim(0, 297); self.ax.axis('off')

    def linha(self, pts, lw=ESTREITA, ls='-', **kw):
        p = np.asarray(pts, float); self.ax.plot(p[:, 0], p[:, 1], color=TINTA, lw=lw * PT, ls=ls, **kw)

    def ret(self, x0, y0, x1, y1, lw=ESTREITA):
        self.linha([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], lw)

    def texto(self, x, y, s, h=H_COTA, ha='left', va='baseline', rot=0, **kw):
        self.ax.text(x, y, s, fontsize=fs(h), ha=ha, va=va, rotation=rot, color=TINTA, rotation_mode='anchor', **kw)

    def seta(self, p, q, comp=2.5):
        """Seta cheia com a ponta em p, apontando de q para p (NBR 10126: ~15°, comprimento ≈ 2,5 mm)."""
        p = np.asarray(p, float); q = np.asarray(q, float); d = (p - q) / np.linalg.norm(p - q); nrm = np.array([-d[1], d[0]])
        b = p - d * comp; w = comp * math.tan(math.radians(9))
        self.ax.add_patch(Polygon([p, b + nrm * w, b - nrm * w], closed=True, fc=TINTA, ec=TINTA, lw=0.1))

    def cota_lin(self, a, b, desloc, txt, horiz=True, ext_a=None, ext_b=None, dentro=True):
        """Cota linear entre a e b. desloc: posição da linha de cota (y se horizontal, x se vertical)."""
        a = np.asarray(a, float); b = np.asarray(b, float)
        if horiz:
            pa, pb = np.array([a[0], desloc]), np.array([b[0], desloc])
            for o, pt in ((a, pa), (b, pb)):
                s = 1 if pt[1] > o[1] else -1
                self.linha([(o[0], o[1] + s * 1.0), (o[0], pt[1] + s * 2.0)])
        else:
            pa, pb = np.array([desloc, a[1]]), np.array([desloc, b[1]])
            for o, pt in ((a, pa), (b, pb)):
                s = 1 if pt[0] > o[0] else -1
                self.linha([(o[0] + s * 1.0, o[1]), (pt[0] + s * 2.0, o[1])])
        L = np.linalg.norm(pb - pa)
        if dentro or L > 12:
            self.linha([pa, pb]); self.seta(pa, pb); self.seta(pb, pa)
        else:                                    # setas por fora em cotas curtas
            d = (pb - pa) / L
            self.linha([pa - d * 6, pb + d * 6]); self.seta(pa, pa - d); self.seta(pb, pb + d)
        m = (pa + pb) / 2
        if horiz:
            self.texto(m[0], m[1] + 0.8, txt, ha='center', va='bottom')
        else:
            self.texto(m[0] - 0.8, m[1], txt, ha='center', va='bottom', rot=90)

    def eixo(self, p, q):
        self.linha([p, q], ESTREITA, ls=TRACO_PONTO)


def desenha_vista(F, nome, ox, oy):
    """Desenha a vista com a origem do modelo (u = 0, v = chão) em (ox, oy) mm."""
    S = arestas_visiveis(nome)
    v_chao = V.CHAO if nome != 'superior' else 0.0
    seg = np.empty((len(S), 2, 2))
    seg[:, 0, 0] = ox + S[:, 0] * K; seg[:, 0, 1] = oy + (S[:, 1] - v_chao) * K
    seg[:, 1, 0] = ox + S[:, 2] * K; seg[:, 1, 1] = oy + (S[:, 3] - v_chao) * K
    F.ax.add_collection(LineCollection(seg, colors=TINTA, linewidths=LARGA * PT, capstyle='round', joinstyle='round'))
    return seg


def desenha_iso(F, cx, cy, larg_max, alt_max):
    """Perspectiva isométrica centrada em (cx, cy), no maior tamanho que cabe em larg_max × alt_max mm."""
    S = arestas_visiveis('iso')
    u = np.r_[S[:, 0], S[:, 2]]; v = np.r_[S[:, 1], S[:, 3]]
    k = min(larg_max / (u.max() - u.min()), alt_max / (v.max() - v.min()))
    um, vm = (u.max() + u.min()) / 2, (v.max() + v.min()) / 2
    seg = np.empty((len(S), 2, 2))
    seg[:, 0, 0] = cx + (S[:, 0] - um) * k; seg[:, 0, 1] = cy + (S[:, 1] - vm) * k
    seg[:, 1, 0] = cx + (S[:, 2] - um) * k; seg[:, 1, 1] = cy + (S[:, 3] - vm) * k
    F.ax.add_collection(LineCollection(seg, colors=TINTA, linewidths=LARGA * PT, capstyle='round', joinstyle='round'))
    return (v.max() - v.min()) * k, (u.max() - u.min()) * k


def solo(F, x0, x1, y):
    """Linha de solo (estreita) com hachura curta."""
    F.linha([(x0, y), (x1, y)])
    for x in np.arange(x0 + 1, x1 - 1, 2.5):
        F.linha([(x, y), (x - 1.6, y - 1.6)], lw=ESTREITA)


def extremo(chaves, eixo, sinal):
    """Vértice mais extremo (x, y, z) das peças no eixo dado; serve de origem para as linhas de chamada."""
    v = np.concatenate([PECAS[k].reshape(-1, 3) for k in chaves])
    return v[np.argmax(sinal * v[:, eixo])]


def mm(u, v, ox, oy, v_chao):            # ponto do modelo (m) → papel (mm)
    return (ox + u * K, oy + (v - v_chao) * K)


# ---------------- folha ----------------
def margem_e_legenda(F, numero='NMD-001', subtitulo='VISTAS PRINCIPAIS E PERSPECTIVA · CONJUNTO EXTERNO'):
    ax = F.ax
    X0, Y0, X1, Y1 = 25, 7, 413, 290                    # quadro (NBR 10068, A3)
    F.ret(X0, Y0, X1, Y1, QUADRO)
    # marcas de centro
    for (x, y0, y1) in ((210, 0, Y0 + 5), (210, 297, Y1 - 5)):
        F.linha([(x, y0), (x, y1)], QUADRO)
    for (y, x0, x1) in ((148.5, 0, X0 + 5), (148.5, 420, X1 - 5)):
        F.linha([(x0, y), (x1, y)], QUADRO)
    # sistema de referência por malha (8 colunas × 6 linhas)
    cols = np.linspace(X0, X1, 9); rows = np.linspace(Y0, Y1, 7)
    for i in range(8):
        xm = (cols[i] + cols[i + 1]) / 2
        for y, va in ((Y1 + 3.5, 'center'), (Y0 - 3.5, 'center')):
            F.texto(xm, y, str(i + 1), h=H_COTA, ha='center', va=va)
        if 0 < i:
            for (ya, yb) in ((Y1, Y1 + 4), (Y0, Y0 - 4)):
                F.linha([(cols[i], ya), (cols[i], yb)])
    letras = 'FEDCBA'
    for j in range(6):
        ym = (rows[j] + rows[j + 1]) / 2
        F.texto(X0 - 3.5, ym, letras[j], h=H_COTA, ha='center', va='center')
        F.texto(X1 + 3.5, ym, letras[j], h=H_COTA, ha='center', va='center')
        if 0 < j:
            F.linha([(X0, rows[j]), (X0 - 4, rows[j])]); F.linha([(X1, rows[j]), (X1 + 4, rows[j])])

    # legenda (NBR 10582): 178 mm de largura no canto inferior direito
    L0, L1 = X1 - 178, X1
    yb = Y0
    r = [yb, yb + 9, yb + 18, yb + 30, yb + 50, yb + 58]   # linhas (de baixo para cima)
    yt = r[-1]
    F.ret(L0, yb, L1, yt, 0.5)
    for y in r[1:-1]:
        F.linha([(L0, y), (L1, y)], 0.25 if y in (r[3], r[4]) else ESTREITA)
    c1, c2, c3 = L0 + 62, L0 + 118, L0 + 146              # colunas das duas linhas de baixo
    for c in (c1, c2, c3):
        F.linha([(c, r[0]), (c, r[2])])
    F.linha([(c1, r[2]), (c1, r[3])])                      # diedro | material
    F.linha([(L1 - 26, r[4]), (L1 - 26, r[5])])            # disciplina | revisão
    rot = lambda x, y, s: F.texto(x + 1.2, y - 2.4, s, h=1.8)
    val = lambda x, y, s, h=H_COTA, ha='left': F.texto(x, y + 1.8, s, h=h, ha=ha)
    # 1: desenhista, número do desenho, folha, formato
    rot(L0, r[1], 'DESENHISTA'); val(L0 + 2, r[0], 'Lucas Kido')
    rot(c1, r[1], 'NÚMERO DO DESENHO'); val((c1 + c2) / 2, r[0], numero, H_TXT, 'center')
    rot(c2, r[1], 'FOLHA'); val((c2 + c3) / 2, r[0], '1/1', ha='center')
    rot(c3, r[1], 'FORMATO'); val((c3 + L1) / 2, r[0], 'A3', ha='center')
    # 2: verificado/aprovado, escala, unidade, data
    rot(L0, r[2], 'VERIFICADO / APROVADO'); val(L0 + 2, r[1], '—')
    rot(c1, r[2], 'ESCALA'); val((c1 + c2) / 2, r[1], '1:50', H_TXT, 'center')
    rot(c2, r[2], 'UNIDADE'); val((c2 + c3) / 2, r[1], 'mm', ha='center')
    rot(c3, r[2], 'DATA'); val((c3 + L1) / 2, r[1], '30/11/2026', ha='center')
    # 3: diedro e material
    rot(L0, r[3], 'DIEDRO'); diedro(F, (L0 + c1) / 2, r[2] + 5.0)
    rot(c1, r[3], 'MATERIAL'); val(c1 + 2, r[2] + 1.2, 'Conforme lista de materiais (plan/)')
    # 4: título e subtítulo
    rot(L0, r[4], 'TÍTULO')
    F.texto(L0 + 4, r[3] + 9.0, 'NÔMADE · MOTORHOME ELÉTRICO SOLAR', h=H_TIT)
    F.texto(L0 + 4, r[3] + 3.0, subtitulo, h=H_TXT)
    # 5: disciplina e revisão
    rot(L0, r[5], 'DISCIPLINA'); val(L0 + 2, r[4] + 0.4, 'Projeto de Sistemas Térmicos e Fluídicos · 2026')
    rot(L1 - 26, r[5], 'REVISÃO'); val(L1 - 13, r[4] + 0.2, '0', H_TXT, 'center')

    # quadro de revisões, logo acima da legenda
    q0 = yt; q1 = yt + 12
    F.ret(L0, q0, L1, q1, 0.5); F.linha([(L0, q0 + 6), (L1, q0 + 6)])
    for x in (L0 + 12, L0 + 130, L0 + 155):
        F.linha([(x, q0), (x, q1)])
    for x, s in ((L0 + 6, 'REV.'), (L0 + 71, 'DESCRIÇÃO'), (L0 + 142.5, 'DATA'), (L0 + 166.5, 'POR')):
        F.texto(x, q0 + 7.6, s, h=1.8, ha='center')
    for x, s, ha in ((L0 + 6, '0', 'center'), (L0 + 14, 'Emissão inicial', 'left'), (L0 + 142.5, '30/11/2026', 'center'), (L0 + 166.5, 'L.K.', 'center')):
        F.texto(x, q0 + 1.6, s, h=H_COTA, ha=ha)
    return L0, q1


def diedro(F, x, y):
    """Símbolo do 1º diedro (tronco de cone): vista de frente à esquerda e vista lateral (círculos) à direita."""
    r1, r2, L = 2.0, 3.5, 7.0
    F.linha([(x - L - 5, y - r1), (x - 5, y - r2), (x - 5, y + r2), (x - L - 5, y + r1), (x - L - 5, y - r1)], 0.35)
    F.eixo((x - L - 7, y), (x - 3, y))
    F.ax.add_patch(Circle((x + 5, y), r2, fill=False, ec=TINTA, lw=0.35 * PT))
    F.ax.add_patch(Circle((x + 5, y), r1, fill=False, ec=TINTA, lw=0.35 * PT))
    F.eixo((x + 5 - r2 - 2, y), (x + 5 + r2 + 2, y)); F.eixo((x + 5, y - r2 - 2), (x + 5, y + r2 + 2))


def notas(F, x, y, linhas=None):
    F.texto(x, y, 'NOTAS', h=H_TXT)
    linhas = linhas or ['1. Cotas em milímetros; projeção no primeiro diedro',
              '    (NBR 10067).',
              '2. Medidas tiradas do modelo 3D (cad/stl); linhas ocultas',
              '    omitidas.',
              '3. Pneus 225/75 R16C 121/120R; rodado duplo traseiro.',
              '4. Painel solar fixo no teto; gavetas solares recolhidas.',
              '5. Bitola dianteira entre centros dos pneus; traseira entre',
              '    centros dos pares do rodado duplo.']
    for i, s in enumerate(linhas):
        F.texto(x, y - 6 - i * 4.6, s, h=H_COTA)


def dados(F, x, y, lin=None, w0=54, w1=24):
    lin = lin or [('Comprimento total', '7094'), ('Comprimento da carroceria', '7000'), ('Largura da carroceria', '2294'),
           ('Altura total (com painel solar)', '2470'), ('Entre-eixos', '4000'), ('Bitola dianteira / traseira', '1700 / 1550'),
           ('Vão livre', '190'), ('Massa em ordem de marcha', '4389 kg'),
           ('Massa com 2 ocupantes e carga', '4798 kg'), ('PBT', '5200 kg')]
    h = 5.0
    F.texto(x, y, 'DADOS GERAIS', h=H_TXT)
    top = y - 2.5
    F.ret(x, top - h * len(lin), x + w0 + w1, top, 0.35)
    F.linha([(x + w0, top), (x + w0, top - h * len(lin))])
    for i, (a, b) in enumerate(lin):
        yy = top - h * (i + 1)
        if i: F.linha([(x, yy + h), (x + w0 + w1, yy + h)])
        F.texto(x + 1.5, yy + 1.5, a, h=H_COTA); F.texto(x + w0 + w1 - 1.5, yy + 1.5, b, h=H_COTA, ha='right')


def gerar():
    F = Folha()
    L0, _ = margem_e_legenda(F)

    # posições das vistas (mm de papel); u = 0 no centro do modelo, chão em y_solo
    # a linha de cima (traseira, principal, frente) fica centrada na largura útil do quadro, com 30 mm entre as vistas
    y_solo = 222.0
    ox_t = 79.7                          # eixo de simetria da vista traseira
    ox_p = 222.5                         # centro do veículo na vista principal (Y = 0)
    ox_f = 358.3                         # eixo de simetria da vista de frente
    y_sup = 160.0                        # eixo de simetria da vista superior

    desenha_vista(F, 'principal', ox_p, y_solo)
    desenha_vista(F, 'frente', ox_f, y_solo)
    desenha_vista(F, 'traseira', ox_t, y_solo)
    desenha_vista(F, 'superior', ox_p, y_sup)

    P = lambda u, v: mm(u, v, ox_p, y_solo, V.CHAO)
    Fr = lambda u, v: mm(u, v, ox_f, y_solo, V.CHAO)
    Tr = lambda u, v: mm(u, v, ox_t, y_solo, V.CHAO)
    Su = lambda u, v: (ox_p + u * K, y_sup + v * K)

    # solo e eixos
    solo(F, P(V.Y0 - 0.5, 0)[0], P(V.Y1 + 0.5, 0)[0], y_solo)
    solo(F, Fr(V.XR0 - 0.4, 0)[0], Fr(V.XR1 + 0.4, 0)[0], y_solo)
    solo(F, Tr(-V.XR1 - 0.4, 0)[0], Tr(-V.XR0 + 0.4, 0)[0], y_solo)
    zc = V.ZEIXO
    for yc in (V.EIXO_D, V.EIXO_T):                                       # eixos das rodas
        F.eixo(P(yc, V.CHAO - 0.08), P(yc, zc + V.RAIO + 0.08)); F.eixo(P(yc - V.RAIO - 0.08, zc), P(yc + V.RAIO + 0.08, zc))
    F.eixo(Fr(0, V.CHAO - 0.1), Fr(0, V.ZTOP + 0.1)); F.eixo(Tr(0, V.CHAO - 0.1), Tr(0, V.ZTOP + 0.1))
    F.eixo(Su(V.Y0 - 0.15, 0), Su(V.Y1 + 0.15, 0))
    for yc in (V.EIXO_D, V.EIXO_T):
        F.eixo(Su(yc, -V.XR1 - 0.1), Su(yc, -V.XR0 + 0.1))
    for s in (-1, 1):
        F.eixo(Fr(s * 0.85, V.CHAO - 0.06), Fr(s * 0.85, zc + 0.12))
        F.eixo(Tr(s * 0.775, V.CHAO - 0.06), Tr(s * 0.775, zc + 0.12))

    # ---- cotas da vista principal ----
    yb = y_solo - 8
    F.cota_lin(P(V.YC0, V.CHAO), P(V.EIXO_D, V.CHAO), yb, f'{round((V.EIXO_D - V.YC0) * 1000)}')
    F.cota_lin(P(V.EIXO_D, V.CHAO), P(V.EIXO_T, V.CHAO), yb, f'{round((V.EIXO_T - V.EIXO_D) * 1000)}')
    F.cota_lin(P(V.EIXO_T, V.CHAO), P(V.YC1, V.CHAO), yb, f'{round((V.YC1 - V.EIXO_T) * 1000)}')
    F.cota_lin(P(V.Y0, V.CHAO), P(V.Y1, V.CHAO), yb - 7, f'{round((V.Y1 - V.Y0) * 1000)}')
    xr = P(V.Y0, 0)[0] - 8
    yt_car = extremo(['carcaca/carcaca'], 2, +1)[1]; yt_sol = extremo(list(PECAS), 2, +1)[1]
    F.cota_lin(P(V.Y0, V.CHAO), P(yt_car, V.ZC1), xr, f'{round((V.ZC1 - V.CHAO) * 1000)}', horiz=False)
    F.cota_lin(P(V.Y0, V.CHAO), P(yt_sol, V.ZTOP), xr - 7, f'{round((V.ZTOP - V.CHAO) * 1000)}', horiz=False)
    # vão livre embaixo do veículo, entre as rodas (linha de cota sem linhas de chamada: apoia no solo e no fundo)
    uv = 0.6
    pa, pb = P(uv, V.CHAO), P(uv, V.ZC0)
    F.linha([(pa[0], pa[1] - 4), (pb[0], pb[1] + 4)]); F.seta(pa, (pa[0], pa[1] - 1)); F.seta(pb, (pb[0], pb[1] + 1))
    F.texto(pa[0] + 1.2, (pa[1] + pb[1]) / 2, f'{round((V.ZC0 - V.CHAO) * 1000)}', ha='left', va='center')
    # diâmetro do pneu (linha de cota sobre o eixo vertical da roda traseira, por fora do contorno)
    xa = P(V.Y1, 0)[0] + 8
    F.cota_lin(P(V.EIXO_T, V.CHAO), P(V.EIXO_T, zc + V.RAIO), xa, f'Ø{round(2 * V.RAIO * 1000)}', horiz=False)
    # ângulos de ataque e de saída
    for frente, ang in ((True, V.A_ATAQUE), (False, V.A_SAIDA)):
        yc = V.EIXO_D if frente else V.EIXO_T
        th = math.radians(ang); s = -1 if frente else 1               # na principal a frente fica à esquerda
        tx, tz = yc + s * V.RAIO * math.sin(th), V.CHAO + V.RAIO * (1 - math.cos(th))
        g = tx - s * (tz - V.CHAO) / math.tan(th)                        # onde a tangente toca o solo
        L = 1.2
        p0 = P(g, V.CHAO); p1 = P(tx + s * L * math.cos(th), tz + L * math.sin(th))
        F.linha([p0, p1])
        R = 0.6 * K
        a0, a1 = (180 - ang, 180) if frente else (0, ang)
        F.ax.add_patch(Arc(p0, 2 * R, 2 * R, theta1=a0, theta2=a1, color=TINTA, lw=ESTREITA * PT))
        if frente:                                                       # à esquerda da ponta da tangente, fora do contorno
            F.texto(p1[0] - 1.0, p1[1] - 0.5, f'{ang:.0f}°', ha='right', va='top')
        else:
            F.texto(p0[0] + R + 1.0, p0[1] + 1.0, f'{ang:.0f}°', ha='left', va='bottom')

    # ---- cotas da vista de frente ----
    yf = y_solo - 8
    F.cota_lin(Fr(-0.85, V.CHAO), Fr(0.85, V.CHAO), yf, '1700')
    zc_lar = extremo(['carcaca/carcaca'], 0, +1)[2]; za_lar = extremo(['detalhes/alargD', 'detalhes/alargT'], 0, +1)[2]
    F.cota_lin(Fr(V.XC0, zc_lar), Fr(V.XC1, zc_lar), yf - 7, f'{round((V.XC1 - V.XC0) * 1000)}')
    F.cota_lin(Fr(V.XA0, za_lar), Fr(V.XA1, za_lar), yf - 14, f'{round((V.XA1 - V.XA0) * 1000)}')
    F.cota_lin(Fr(V.XR0, V.ZTOP - 0.9), Fr(V.XR1, V.ZTOP - 0.9), Fr(0, V.ZTOP)[1] + 8, f'{round((V.XR1 - V.XR0) * 1000)}')

    # ---- cotas da vista traseira ----
    F.cota_lin(Tr(-0.775, V.CHAO), Tr(0.775, V.CHAO), y_solo - 8, '1550')

    # ---- cotas da vista superior ----
    yS = Su(0, -V.XR1)[1] - 8
    F.cota_lin(Su(V.SF0, -V.XSF1), Su(V.SF1, -V.XSF1), Su(0, -V.XC1)[1] - 8, f'{round((V.SF1 - V.SF0) * 1000)}')
    F.cota_lin(Su(V.SF1, -V.XSF1), Su(V.SF1, -V.XSF0), Su(V.Y1, 0)[0] + 8, f'{round((V.XSF1 - V.XSF0) * 1000)}', horiz=False)

    notas(F, 34, 186)
    dados(F, 316, 172)
    # perspectiva isométrica na faixa de baixo, à esquerda da legenda
    h_iso, _ = desenha_iso(F, 132, 72, 190, 100)
    F.texto(132, 72 - h_iso / 2 - 7, 'PERSPECTIVA ISOMÉTRICA', h=H_TXT, ha='center')
    return F


def gerar_estacionado():
    """NMD-002: carro estacionado, com as gavetas solares abertas (lateral, frente, superior e perspectiva)."""
    estacionado()
    F = Folha()
    margem_e_legenda(F, 'NMD-002', 'GAVETAS SOLARES ABERTAS · VEÍCULO ESTACIONADO')
    gav = np.concatenate([PECAS['solar/gav0'], PECAS['solar/gav1']]).reshape(-1, 3)
    GX1 = gav[:, 0].max(); GXI = PECAS['solar/gav0'].reshape(-1, 3)[:, 0].min()        # borda externa e interna da gaveta
    GY0, GY1 = gav[:, 1].min(), gav[:, 1].max(); GZ0 = gav[:, 2].min()

    y_solo, ox_p, ox_f, y_sup = 222.0, 156.5, 317.5, 149.0
    desenha_vista(F, 'principal', ox_p, y_solo)
    desenha_vista(F, 'frente', ox_f, y_solo)
    desenha_vista(F, 'superior', ox_p, y_sup)
    P = lambda u, v: mm(u, v, ox_p, y_solo, V.CHAO)
    Fr = lambda u, v: mm(u, v, ox_f, y_solo, V.CHAO)
    Su = lambda u, v: (ox_p + u * K, y_sup + v * K)

    solo(F, P(V.Y0 - 0.5, 0)[0], P(V.Y1 + 0.5, 0)[0], y_solo)
    solo(F, Fr(-GX1 - 0.4, 0)[0], Fr(GX1 + 0.4, 0)[0], y_solo)
    zc = V.ZEIXO
    for yc in (V.EIXO_D, V.EIXO_T):
        F.eixo(P(yc, V.CHAO - 0.08), P(yc, zc + V.RAIO + 0.08)); F.eixo(P(yc - V.RAIO - 0.08, zc), P(yc + V.RAIO + 0.08, zc))
        F.eixo(Su(yc, -GX1 - 0.1), Su(yc, GX1 + 0.1))
    F.eixo(Fr(0, V.CHAO - 0.1), Fr(0, V.ZTOP + 0.1)); F.eixo(Su(V.Y0 - 0.15, 0), Su(V.Y1 + 0.15, 0))

    # lateral: posição e comprimento das gavetas (em cadeia, acima do teto), comprimento e altura totais
    ytop = P(0, V.ZTOP)[1] + 8
    pf = extremo(['carcaca/carcaca'], 1, -1)                                    # ponta dianteira da carroceria
    F.cota_lin(P(V.YC0, pf[2]), P(GY0, GZ0), ytop, f'{round((GY0 - V.YC0) * 1000)}')
    F.cota_lin(P(GY0, GZ0), P(GY1, GZ0), ytop, f'{round((GY1 - GY0) * 1000)}')
    F.cota_lin(P(V.Y0, V.CHAO), P(V.Y1, V.CHAO), y_solo - 8, f'{round((V.Y1 - V.Y0) * 1000)}')
    yt_sol = extremo(list(PECAS), 2, +1)[1]
    F.cota_lin(P(V.Y0, V.CHAO), P(yt_sol, V.ZTOP), P(V.Y0, 0)[0] - 8, f'{round((V.ZTOP - V.CHAO) * 1000)}', horiz=False)

    # frente: largura com as gavetas abertas, largura de cada gaveta e altura das gavetas ao solo
    yf = y_solo - 8
    F.cota_lin(Fr(-GX1, GZ0), Fr(-GXI, GZ0), yf, f'{round((GX1 - GXI) * 1000)}')
    F.cota_lin(Fr(-GXI, GZ0), Fr(GXI, GZ0), yf, f'{round(2 * GXI * 1000)}')
    F.cota_lin(Fr(GXI, GZ0), Fr(GX1, GZ0), yf, f'{round((GX1 - GXI) * 1000)}')
    F.cota_lin(Fr(-GX1, GZ0), Fr(GX1, GZ0), yf - 7, f'{round(2 * GX1 * 1000)}')
    F.cota_lin(Fr(GX1, V.CHAO), Fr(GX1, GZ0), Fr(GX1, 0)[0] + 8, f'{round((GZ0 - V.CHAO) * 1000)}', horiz=False)

    # superior: painel fixo e curso das gavetas (da borda da carroceria à borda externa da gaveta aberta)
    F.cota_lin(Su(V.SF0, -V.XSF1), Su(V.SF1, -V.XSF1), Su(0, -GX1)[1] - 8, f'{round((V.SF1 - V.SF0) * 1000)}')
    F.cota_lin(Su(V.SF1, -V.XSF1), Su(V.SF1, -V.XSF0), Su(V.Y1, 0)[0] + 8, f'{round((V.XSF1 - V.XSF0) * 1000)}', horiz=False)
    curso = 1.40
    F.cota_lin(Su(GY1, GX1 - curso), Su(GY1, GX1), Su(V.Y1, 0)[0] + 8, f'{round(curso * 1000)}', horiz=False)

    h_iso, _ = desenha_iso(F, 332, 140, 150, 105)
    F.texto(332, 140 - h_iso / 2 - 7, 'PERSPECTIVA ISOMÉTRICA', h=H_TXT, ha='center')

    dados(F, 30, 84, [('Área do painel fixo (4,41 × 2,00 m)', '8,8 m²'), ('Área das gavetas (2 × 3,40 × 1,30 m)', '8,8 m²'),
                      ('Área solar total, estacionado', '17,7 m²'), ('Painel fixo: 4 × Trina 510 W', '2,04 kWp'),
                      ('Gavetas: 4 × Sungi 400 W', '1,60 kWp'), ('Potência solar total', '3,64 kWp'),
                      ('Curso de cada gaveta', '1400'), ('Largura com as gavetas abertas', f'{round(2 * GX1 * 1000)}'),
                      ('Altura das gavetas ao solo', f'{round((GZ0 - V.CHAO) * 1000)}')], w0=62, w1=22)
    notas(F, 124, 84, ['1. Cotas em milímetros; projeção no primeiro',
                       '    diedro (NBR 10067); linhas ocultas omitidas.',
                       '2. Gavetas abertas só com o veículo parado: correm',
                       '    1400 mm para cada lado em trilhos telescópicos.',
                       '3. Degrau elétrico da porta de entrada estendido.',
                       '4. O painel fixo gera também com o veículo rodando;',
                       '    os 4 módulos das gavetas formam uma string e só',
                       '    geram com as duas gavetas abertas.',
                       '5. Conjunto fechado: desenho NMD-001.'])
    return F


if __name__ == '__main__':
    SAI.mkdir(parents=True, exist_ok=True)
    F = gerar()
    F.fig.savefig(SAI / 'NMD-001_conjunto_externo.pdf')
    F.fig.savefig(SAI / 'NMD-001_conjunto_externo.png', dpi=200)
    plt.close(F.fig)
    F = gerar_estacionado()
    F.fig.savefig(SAI / 'NMD-002_gavetas_abertas.pdf')
    F.fig.savefig(SAI / 'NMD-002_gavetas_abertas.png', dpi=200)
    print('ok')
