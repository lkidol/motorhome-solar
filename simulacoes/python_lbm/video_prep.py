"""Prepara os quadros do vídeo 3D a partir de resultados/video/dados.npz (video_sim.py):
texturas do plano de simetria coloridas pela velocidade e posições das partículas em binário.

    python3 simulacoes/python_lbm/video_prep.py [--teste]
"""
import argparse, json, pathlib
import numpy as np
import matplotlib; matplotlib.use('Agg')
from matplotlib import colormaps
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser(); ap.add_argument('--teste', action='store_true'); a = ap.parse_args()
D = AQUI / 'resultados' / 'video'; d = np.load(D / ('dados_teste.npz' if a.teste else 'dados.npz'))
Q = D / 'quadros'; Q.mkdir(parents=True, exist_ok=True)
dx, Y0, chao = float(d['dx']), float(d['Y0']), float(d['chao'])
lado, sol = d['lado'].astype(np.float32), d['sol_lado']
NX, NY = sol.shape
from scipy import ndimage
# recorte do plano: de 4 m à frente do carro a 9 m atrás, até 4,2 m de altura
i0, i1 = max(0, int((-3.5 - 4.0 - Y0) / dx)), min(NX, int((3.5 + 9.0 - Y0) / dx)); j1 = min(NY, int(4.2 / dx))
cmap = colormaps['turbo']; UP = 4
S = sol[i0:i1, :j1]
Sup = np.repeat(np.repeat(S, UP, 0), UP, 1)
ni, nj = Sup.shape
# bordas esfumadas (alfa cai a zero nos 12 % finais de cada lado, menos no chão)
fi = np.minimum(np.linspace(0, 1, ni) / 0.12, np.linspace(1, 0, ni) / 0.12).clip(0, 1)
fj = (np.linspace(1, 0, nj) / 0.18).clip(0, 1)
alfa = (np.outer(fi, fj) * 200).astype(np.uint8)
for n, m in enumerate(lado):
    v = ndimage.gaussian_filter(np.where(S, np.nan_to_num(m[i0:i1, :j1]), m[i0:i1, :j1]), 0.9)   # tira o ruído de malha
    v = np.clip(ndimage.zoom(v, UP, order=1)[:ni, :nj] / 1.5, 0, 1)
    rgba = (cmap(v) * 255).astype(np.uint8)
    rgba[..., 3] = np.where(Sup, 0, alfa)
    Image.fromarray(np.flipud(rgba.transpose(1, 0, 2))).save(Q / f'p{n:04d}.png')
pos, vel = d['pos'], d['vel'].astype(np.float32)
(D / 'pos.bin').write_bytes(pos.astype(np.float32).tobytes())
(D / 'vel.bin').write_bytes(np.clip(vel / 1.5 * 255, 0, 255).astype(np.uint8).tobytes())
meta = {'quadros': int(pos.shape[0]), 'particulas': int(pos.shape[1]),
        'plano': {'y0': Y0 + i0 * dx, 'y1': Y0 + i1 * dx, 'z0': chao, 'z1': chao + j1 * dx}, 'dt_quadro': float(d['dt_quadro'])}
(D / 'meta.json').write_text(json.dumps(meta))
print(meta)
