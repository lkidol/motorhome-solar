"""Roda a simulação LBM (mesmo núcleo de lbm_aero.py) e grava o que o vídeo 3D precisa:
velocidade no plano de simetria e posições de partículas de "fumaça" soltas à frente do carro.

    python3 cfd_python/video_sim.py            # ~45 min em 4 núcleos (dx = 6 cm)
    python3 cfd_python/video_sim.py --teste    # grade grossa (dx = 12 cm), 60 quadros, alguns minutos

Saída: cfd_python/resultados/video/dados.npz (ou dados_teste.npz). Pipeline completo: cfd_python/video.sh.

O vídeo é QUALITATIVO: mostra o padrão do escoamento a 100 km/h (descolamento, esteira, recirculação).
O Reynolds da simulação é o de rede (RE_REDE = 2e4), não o real (~1,2e7 com L = 7 m a 27,78 m/s):
com 2e5 a dx = 6 cm o tau fica em 0,50017 e a conta diverge. O Cd de projeto continua sendo o do
Fluent (k-ω SST, ~0,365; ver cad/cfd/01_aerodinamica/resultados_fluent/).
"""
import argparse, math, pathlib, time
import numpy as np, numba as nb
import lbm_aero as L

SAI = pathlib.Path(__file__).resolve().parent / 'resultados' / 'video'

# ---------------- parâmetros do vídeo (todos aqui) ----------------
# Velocidade física: L.U_FIS = 27,78 m/s (100 km/h), usada só para converter o tempo de cada quadro.
DX, DX_TESTE = 0.06, 0.12        # m, tamanho da célula (completo / --teste)
U_REDE = 0.10                    # velocidade de entrada em unidades de rede (Mach de rede ~0,17)
RE_REDE = 2e4                    # Reynolds de rede com L = L.L_REF; ver docstring
CS_SMAG = 0.20                   # constante de Smagorinsky (lbm_aero.py usa 0,17; 0,20 mantém estável a Re 2e4)
CARROS_AQUECE = 2.0              # comprimentos de carro percorridos pelo ar antes de gravar
CARROS_GRAVA = 4.0               # comprimentos de carro percorridos durante a gravação
QUADROS, QUADROS_TESTE = 300, 60 # 300 quadros a 30 fps = 10 s de vídeo
PARTICULAS, PARTICULAS_TESTE = 9000, 3000
SEMENTES = 20000                 # pontos da "barra" de onde as partículas são soltas de novo
SEMENTE_DIST = 2.0               # m à frente do nariz do carro
SEMENTE_ALT, SEMENTE_LAT = (0.04, 2.9), (0.0, 1.9)   # m acima do chão / m a partir da simetria
DOMINIO = dict(frente=0.8, tras=1.7, alt=7.5, lat=6.0)  # frente/trás em comprimentos de carro; alt/lat em m
SEMENTE_RNG = 1                  # semente do gerador aleatório (resultado reproduzível)

@nb.njit(parallel=True, fastmath=True)
def adveta(P, vel, f, sol, nx, ny, nz, Cx, Cy, Cz, semente, rng_i):
    """move cada partícula com a velocidade interpolada (trilinear) e solta de novo na frente as que saem ou batem"""
    for p in nb.prange(P.shape[0]):
        x, y, z = P[p, 0], P[p, 1], P[p, 2]
        i0 = int(math.floor(x)); j0 = int(math.floor(y)); k0 = int(math.floor(z))
        ux = 0.0; uy = 0.0; uz = 0.0; ok = True
        for di in range(2):
            for dj in range(2):
                for dk in range(2):
                    i = i0 + di; j = j0 + dj; kk = k0 + dk; k = kk if kk >= 0 else 0   # k = -1 é o espelho de k = 0
                    if i < 0 or i >= nx or j < 0 or j >= ny or k >= nz:
                        ok = False; continue
                    wgt = (1 - abs(x - i)) * (1 - abs(y - j)) * (1 - abs(z - kk))
                    if sol[i, j, k] != 0:
                        continue
                    r = 0.0; a = 0.0; b = 0.0; c = 0.0
                    for q in range(19):
                        v = f[q, i, j, k]; r += v; a += Cx[q] * v; b += Cy[q] * v; c += Cz[q] * v
                    ux += wgt * a / r; uy += wgt * b / r; uz += wgt * c / r
        x += ux; y += uy; z += uz
        if z < -0.5: z = -1.0 - z                                  # reflete no plano de simetria
        ic = int(round(x)); jc = int(round(y)); kc = int(round(z)) if z >= 0 else 0
        fora = (not ok) or x >= nx - 45 or y < 0.2 or y >= ny - 1 or z >= nz - 1
        if not fora and sol[min(ic, nx - 1), min(jc, ny - 1), min(kc, nz - 1)] != 0:
            fora = True
        if fora:                                                   # volta para a "barra" de sementes à frente do carro
            s = (p * 7919 + rng_i) % semente.shape[0]
            x, y, z = semente[s, 0], semente[s, 1], semente[s, 2]
            ux = 0.0; uy = 0.0; uz = 0.0
        P[p, 0] = x; P[p, 1] = y; P[p, 2] = z
        vel[p] = math.sqrt(ux * ux + uy * uy + uz * uz)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--teste', action='store_true'); a = ap.parse_args()
    dx = DX_TESTE if a.teste else DX
    U, Re = U_REDE, RE_REDE
    Y0, Y1 = -3.5 - DOMINIO['frente'] * L.L_REF, 3.5 + DOMINIO['tras'] * L.L_REF
    ALT, LAT = DOMINIO['alt'], DOMINIO['lat']
    NX, NY, NZ = int(round((Y1 - Y0) / dx)), int(round(ALT / dx)), int(round(LAT / dx))
    print(f'grade {NX}x{NY}x{NZ} = {NX*NY*NZ/1e6:.2f} M', flush=True)
    sol = L.voxeliza(dx, ((Y0, NX), (NY,), (NZ,)))
    tau0 = 3 * U * (L.L_REF / dx) / Re + 0.5; cs2 = 18 * math.sqrt(2) * CS_SMAG ** 2
    pL = (L.L_REF / dx) / U
    print(f'Re de rede {Re:.0e}, tau0 {tau0:.5f}, Cs {CS_SMAG}', flush=True)
    aquece = int(CARROS_AQUECE * pL)
    NQ = QUADROS_TESTE if a.teste else QUADROS
    cada = max(1, int(CARROS_GRAVA * pL / NQ))
    N = aquece + NQ * cada
    print(f'passos {N} (aquecimento {aquece}, 1 quadro a cada {cada})', flush=True)
    C = L.C; Cx, Cy, Cz = C[:, 0].copy(), C[:, 1].copy(), C[:, 2].copy()
    fA = np.empty((19, NX, NY, NZ), np.float32)
    for q in range(19):
        cu = 3 * C[q, 0] * U; fA[q] = L.W[q] * (1 + cu + 0.5 * cu * cu - 1.5 * U * U)
    fB = np.empty_like(fA); forca = np.zeros((NX, 3))
    yr = np.array([(yc - Y0) / dx for yc in L.YC_RODAS]); zr = (L.ZC_RODA - L.CHAO) / dx
    wroda = U / (L.R_RODA / dx)
    # sementes: barra vertical/lateral 2 m à frente do carro (coordenadas de índice; centro da célula = índice)
    rng = np.random.default_rng(SEMENTE_RNG)
    NS = SEMENTES; i_sem = (-3.5 - SEMENTE_DIST - Y0) / dx
    sem = np.c_[np.full(NS, i_sem) + rng.uniform(-0.5, 0.5, NS),
                rng.uniform(*SEMENTE_ALT, NS) / dx, rng.uniform(*SEMENTE_LAT, NS) / dx]
    NP = PARTICULAS_TESTE if a.teste else PARTICULAS
    P = np.c_[rng.uniform(i_sem, NX - 50, NP), rng.uniform(*SEMENTE_ALT, NP) / dx, rng.uniform(*SEMENTE_LAT, NP) / dx]
    vel = np.zeros(NP)
    pos_q, vel_q, lado_q = [], [], []
    rho = np.empty((NX, NY, NZ), np.float32); ux = np.empty_like(rho); uy = np.empty_like(rho); uz = np.empty_like(rho)
    t0 = time.time()
    for n in range(N):
        L.passo(fA, fB, sol, NX, NY, NZ, U, tau0, cs2, 40, U, wroda, yr, zr, forca, Cx, Cy, Cz, L.W, L.OPP, L.MY, L.MZ)
        fA, fB = fB, fA
        if n >= aquece - 3 * cada:                                 # partículas já em movimento quando a gravação começa
            adveta(P, vel, fA, sol, NX, NY, NZ, Cx, Cy, Cz, sem, n)
        if n >= aquece and (n - aquece) % cada == 0:
            L.macro(fA, sol, rho, ux, uy, uz, Cx, Cy, Cz)
            lado_q.append((np.sqrt(ux[:, :, 0] ** 2 + uy[:, :, 0] ** 2) / U).astype(np.float16))
            # posição física: X lateral, Y = s - 3,5, Z vertical
            pos_q.append(np.c_[(P[:, 2] + 0.5) * dx, Y0 + (P[:, 0] + 0.5) * dx, L.CHAO + (P[:, 1] + 0.5) * dx].astype(np.float32))
            vel_q.append((vel / U).astype(np.float16))
        if n % 500 == 0:
            if not np.isfinite(fA[0, ::8, ::8, ::8]).all():
                raise SystemExit(f'divergiu no passo {n}')
            el = time.time() - t0
            print(f'passo {n}/{N}  {el/60:.1f} min  ({(n+1)*NX*NY*NZ/el/1e6:.1f} MLUPS)', flush=True)
    SAI.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(SAI / ('dados_teste.npz' if a.teste else 'dados.npz'), lado=np.array(lado_q), pos=np.array(pos_q), vel=np.array(vel_q),
                        sol_lado=sol[:, :, 0] > 0, dx=dx, Y0=Y0, chao=L.CHAO, dt_quadro=cada * U * dx / L.U_FIS)
    print('ok', time.time() - t0)

if __name__ == '__main__':
    main()
