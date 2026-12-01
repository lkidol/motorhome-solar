"""Gera os conjuntos de STL prontos para o Ansys Fluent em simulacoes/fluent/, a partir de modelos_3d/stl/ (ferramentas/exporta_stl.js).

    python3 ferramentas/gera_cfd.py

Cada arquivo vira uma zona com o mesmo nome no Fluent Meshing (fluxo Fault-tolerant Meshing), então as
condições de contorno já chegam nomeadas. Unidade: metro. Coordenadas da equipe (as do Fusion):
X lateral (+ esquerda), Y = s - 3,5 (+ para trás), Z = h - 1,1 (+ para cima); chão em Z = -1,29.

01_aerodinamica  carro inteiro fechado + túnel virtual (entrada, saída, solo, teto, laterais)
02_radiador      tomada de ar 840 x 280 mm -> núcleo 800 x 400 x 66 mm (meio poroso) -> coifa -> plano dos ventiladores
03_placa_fria    fatia de um canal da placa fria (10 x 3 mm, passo 13 mm, 1,25 m), com simetria nas laterais
"""
import glob, pathlib, struct
import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent
STL, CFD = RAIZ / 'modelos_3d' / 'stl', RAIZ / 'simulacoes' / 'fluent'
CHAO = -1.29                       # h = -0,19 (vão livre de 0,19 m)

def le(f):
    b = pathlib.Path(f).read_bytes(); n = struct.unpack('<I', b[80:84])[0]
    return np.frombuffer(b, np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('c', '<u2')]), n, 84)['v'].astype(np.float64)

def grava(f, tri, nome=None):
    tri = np.asarray(tri, np.float64).reshape(-1, 3, 3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-30
    reg = np.zeros(len(tri), np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('c', '<u2')]))
    reg['n'], reg['v'] = n, tri
    f = pathlib.Path(f); f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes((nome or f.stem).encode().ljust(80, b' ')[:80] + struct.pack('<I', len(tri)) + reg.tobytes())

def quad(a, b, c, d):              # dois triângulos, normal pela regra da mão direita (a -> b -> c)
    return [[a, b, c], [a, c, d]]

def caixa(x0, x1, y0, y1, z0, z1):
    """faces de uma caixa com normais para fora: dict nome -> triângulos"""
    P = lambda i, j, k: (x1 if i else x0, y1 if j else y0, z1 if k else z0)
    return {'xmin': quad(P(0,0,0), P(0,0,1), P(0,1,1), P(0,1,0)), 'xmax': quad(P(1,0,0), P(1,1,0), P(1,1,1), P(1,0,1)),
            'ymin': quad(P(0,0,0), P(1,0,0), P(1,0,1), P(0,0,1)), 'ymax': quad(P(0,1,0), P(0,1,1), P(1,1,1), P(1,1,0)),
            'zmin': quad(P(0,0,0), P(0,1,0), P(1,1,0), P(1,0,0)), 'zmax': quad(P(0,0,1), P(1,0,1), P(1,1,1), P(0,1,1))}

# ---------------- 01 aerodinâmica externa ----------------
A = CFD / '01_aerodinamica'
externo = [f for g in ('carcaca', 'vidro', 'aberturas', 'detalhes', 'solar') for f in sorted(glob.glob(str(STL / g / '*.stl')))]
carro = np.concatenate([le(f) for f in externo]); grava(A / 'veiculo.stl', carro)
rodas = le(STL / 'rodas' / 'rodas.stl'); frente = rodas[:, :, 1].mean(1) < 0      # eixo dianteiro em Y = -2,30, traseiro em +1,70
grava(A / 'rodas_dianteiras.stl', rodas[frente]); grava(A / 'rodas_traseiras.stl', rodas[~frente])
# área frontal: projeção do carro com as rodas no plano XZ, numa grade de 5 mm
tudo = np.concatenate([carro, rodas]); px = 0.005
x0, z0 = tudo[:, :, 0].min(), tudo[:, :, 2].min()
nx, nz = int((tudo[:, :, 0].max() - x0) / px) + 2, int((tudo[:, :, 2].max() - z0) / px) + 2
gx, gz = np.meshgrid(x0 + (np.arange(nx) + 0.5) * px, z0 + (np.arange(nz) + 0.5) * px, indexing='ij'); cheio = np.zeros((nx, nz), bool)
for (ax, _, az), (bx, _, bz), (cx, _, cz) in tudo:
    i0, i1 = int((min(ax, bx, cx) - x0) / px), int((max(ax, bx, cx) - x0) / px) + 1
    k0, k1 = int((min(az, bz, cz) - z0) / px), int((max(az, bz, cz) - z0) / px) + 1
    X, Zg = gx[i0:i1, k0:k1], gz[i0:i1, k0:k1]
    d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
    if abs(d) < 1e-14: continue
    l1 = ((bz - cz) * (X - cx) + (cx - bx) * (Zg - cz)) / d; l2 = ((cz - az) * (X - cx) + (ax - cx) * (Zg - cz)) / d
    cheio[i0:i1, k0:k1] |= (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
AREA = cheio.sum() * px * px
(A / 'area_frontal.txt').write_text(f'Área frontal (projeção no plano XZ, com rodas e retrovisores): {AREA:.3f} m²\n')
print(f'área frontal {AREA:.3f} m²')
L = 7.0
SOLO = CHAO + 0.010                # solo 10 mm acima da base dos pneus: área de contato em vez de uma aresta tangente
tunel = caixa(-11.0, 11.0, -3.5 - 3 * L, 3.5 + 6 * L, SOLO, SOLO + 12.0)   # 22 x 63 x 12 m: bloqueio de 1,9 %
for nome, k in {'entrada': 'ymin', 'saida': 'ymax', 'solo': 'zmin', 'teto': 'zmax', 'lateral_esq': 'xmax', 'lateral_dir': 'xmin'}.items():
    grava(A / f'tunel_{nome}.stl', tunel[k])
# meio modelo (licença Student): troque tunel_lateral_dir por este plano em X = 0
grava(A / 'tunel_simetria.stl', caixa(0.0, 11.0, -3.5 - 3 * L, 3.5 + 6 * L, SOLO, SOLO + 12.0)['xmin'])
esteira = caixa(-1.6, 1.6, -4.5, 12.0, SOLO, 1.6)     # região de refino (corpo de influência) em volta do carro e da esteira
grava(A / 'refino_esteira.stl', np.concatenate([np.array(v) for v in esteira.values()]))

# ---------------- 02 radiador ----------------
R = CFD / '02_radiador'
Y = lambda s: s - 3.5; Z = lambda h: h - 1.1
s_ent, s_nf, s_nt, s_sai = 0.0, 0.160, 0.226, 0.335      # tomada, frente e trás do núcleo, plano dos ventiladores
ent = [(-0.42, Z(0.42)), (0.42, Z(0.42)), (0.42, Z(0.70)), (-0.42, Z(0.70))]
nuc = [(-0.40, Z(0.345)), (0.40, Z(0.345)), (0.40, Z(0.745)), (-0.40, Z(0.745))]
ret = lambda pts, s: [(x, Y(s), z) for x, z in pts]
def tampa(pts, s, para_tras):       # retângulo no plano s; normal +Y se para_tras
    a, b, c, d = ret(pts, s); return quad(a, d, c, b) if para_tras else quad(a, b, c, d)
def anel(p0, s0, p1, s1):           # superfície regrada entre dois retângulos (paredes, normais para fora)
    a, b = ret(p0, s0), ret(p1, s1); t = []
    for i in range(4):
        j = (i + 1) % 4; t += quad(a[i], a[j], b[j], b[i])
    return t
grava(R / 'rad_entrada.stl', tampa(ent, s_ent, False))
grava(R / 'rad_parede_bocal.stl', anel(ent, s_ent, nuc, s_nf))
grava(R / 'rad_nucleo_frente.stl', tampa(nuc, s_nf, True))
grava(R / 'rad_nucleo_paredes.stl', anel(nuc, s_nf, nuc, s_nt))
grava(R / 'rad_nucleo_tras.stl', tampa(nuc, s_nt, True))
grava(R / 'rad_parede_coifa.stl', anel(nuc, s_nt, nuc, s_sai))
grava(R / 'rad_saida_ventiladores.stl', tampa(nuc, s_sai, True))

# ---------------- 03 placa fria (fatia de um canal) ----------------
# Hipótese de arranjo (confirmar no inventário térmico, item 34): 120 canais de 10 x 3 mm correndo ao longo dos
# 1250 mm, distribuídos nos 1560 mm (passo de 13 mm, nervura de 3 mm); placa de 6 mm com o canal no meio da espessura.
P = CFD / '03_placa_fria'
p, w, e, hc, Lc = 0.013, 0.010, 0.006, 0.003, 1.25
z0, z1 = (e - hc) / 2, (e + hc) / 2
# grade estruturada (x: placa | canal | placa; z: placa | canal | placa) para todas as faces se encontrarem vértice com vértice
xs, zs = [-p/2, -w/2, w/2, p/2], [0.0, z0, z1, e]
def ret_y(y, i, k, nmenos):        # célula (i, k) do plano y; normal -Y se nmenos
    a, b, c, d = (xs[i], y, zs[k]), (xs[i+1], y, zs[k]), (xs[i+1], y, zs[k+1]), (xs[i], y, zs[k+1])
    return quad(a, b, c, d) if nmenos else quad(a, d, c, b)
def ret_z(z, i, ncima):            # faixa i do plano z, ao longo de todo o comprimento
    a, b, c, d = (xs[i], 0, z), (xs[i+1], 0, z), (xs[i+1], Lc, z), (xs[i], Lc, z)
    return quad(a, d, c, b) if ncima else quad(a, b, c, d)
def ret_x(x, k, nmais):            # faixa k do plano x
    a, b, c, d = (x, 0, zs[k]), (x, Lc, zs[k]), (x, Lc, zs[k+1]), (x, 0, zs[k+1])
    return quad(a, b, c, d) if nmais else quad(a, d, c, b)
grava(P / 'canal_entrada.stl', ret_y(0.0, 1, 1, True)); grava(P / 'canal_saida.stl', ret_y(Lc, 1, 1, False))
grava(P / 'canal_paredes.stl', ret_x(xs[1], 1, False) + ret_x(xs[2], 1, True) + ret_z(z0, 1, False) + ret_z(z1, 1, True))
grava(P / 'placa_topo_celulas.stl', sum((ret_z(e, i, True) for i in range(3)), []))
grava(P / 'placa_fundo.stl', sum((ret_z(0.0, i, False) for i in range(3)), []))
grava(P / 'placa_simetria.stl', sum((ret_x(xs[0], k, False) + ret_x(xs[3], k, True) for k in range(3)), []))
grava(P / 'placa_extremidades.stl', [q for y, nm in ((0.0, True), (Lc, False)) for i in range(3) for k in range(3) if (i, k) != (1, 1) for q in ret_y(y, i, k, nm)])

# ---------------- índice das peças em modelos_3d/stl ----------------
import json, re
html = (RAIZ / 'site' / 'configurador.html').read_text(encoding='utf8')
i = html.index('const COMPONENTES = ['); comps = json.loads(html[i + len('const COMPONENTES = '):html.index('];', i) + 1])
nomes = {c['id']: c['nome'] for c in comps}
nomes.update({'carcaca': 'Carcaça (STL do Fusion, simplificado) e caixas de roda', 'vidro': 'Para-brisa', 'rodas': '4 rodas (pneu 245/70 R17.5, Ø 0,79 m)',
              'solar': 'Painel solar: moldura e estrutura', 'sol_fixo': 'Painel solar fixo do teto', 'gav0': 'Gaveta solar esquerda (recolhida)',
              'gav1': 'Gaveta solar direita (recolhida)', 'detalhes': 'Detalhes externos sem peça própria', 'interior': 'Objetos decorativos e acabamentos sem peça própria'})
GRUPO = {'carcaca': 'Carroceria', 'vidro': 'Para-brisa', 'aberturas': 'Portas e janela (fechadas)', 'detalhes': 'Detalhes externos', 'rodas': 'Rodas',
         'solar': 'Painel solar', 'cabine': 'Cabine', 'interior': 'Interior', 'eletrico': 'Elétrico', 'agua': 'Água e térmico', 'mecanico': 'Mecânico'}
linhas = ['# Peças em STL', '', 'Gerado por `ferramentas/gera_cfd.py` a partir de `ferramentas/exporta_stl.js`. Metros; X lateral (+ esquerda), '
          'Y = s − 3,5 (+ para trás), Z = h − 1,1 (+ para cima); chão em Z = −1,29.', '',
          '| Arquivo | Peça | Triângulos | X (m) | Y (m) | Z (m) |', '|---|---|---:|---|---|---|']
for f in sorted(STL.rglob('*.stl')):
    v = le(f).reshape(-1, 3); mn, mx = v.min(0), v.max(0); g = f.parent.name
    faixa = lambda k: f'{mn[k]:.3f} a {mx[k]:.3f}'.replace('.', ',')
    ntri = f'{len(v)//3:,}'.replace(',', '.')
    linhas.append(f'| `{g}/{f.name}` | {GRUPO.get(g, g)}: {nomes.get(f.stem, f.stem)} | {ntri} | {faixa(0)} | {faixa(1)} | {faixa(2)} |')
(STL / 'INDICE.md').write_text('\n'.join(linhas) + '\n', encoding='utf8')

for f in sorted(CFD.rglob('*.stl')):
    print(f.relative_to(CFD), f.stat().st_size // 1024, 'kB')
