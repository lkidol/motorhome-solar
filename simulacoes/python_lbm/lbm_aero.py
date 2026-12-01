"""Aerodinâmica externa do Motorhome Solar em Python: Lattice Boltzmann 3D (D3Q19) com LES.

Simulação independente do Fluent, para comparar Cd e Cl e ver o escoamento. Usa os mesmos STL de
simulacoes/fluent/01_aerodinamica (veiculo + rodas), voxelizados numa grade cartesiana.

    python3 simulacoes/python_lbm/lbm_aero.py            # simulação completa (dx = 6 cm, ~1 h em 4 núcleos)
    python3 simulacoes/python_lbm/lbm_aero.py --teste    # grade grossa e poucos passos, para conferir

Modelo
- D3Q19, colisão BGK regularizada + Smagorinsky (Cs = 0,17); Mach de rede 0,17.
- Meio carro (X >= 0) com plano de simetria em X = 0, igual ao "meio carro" do Fluent.
- Entrada com velocidade uniforme, saída de gradiente nulo com zona de esponja, teto e lateral sem atrito.
- Chão móvel à velocidade do ar (bounce-back de Ladd com parede móvel); rodas girando (omega = U / R).
- Forças pelo método da troca de quantidade de movimento em todos os elos fluido-sólido do carro.
Limitações: a camada limite não é resolvida (célula de 6 cm, sem lei de parede), então a parcela de atrito
fica grosseira; o arrasto de um corpo rombudo como este é dominado pela pressão, que o método capta bem.
O Reynolds de rede é menor que o real (1,2e7); acima de ~1e5 o Cd de corpos rombudos quase não muda.
"""
import argparse, json, math, pathlib, struct, time
import numpy as np
import numba as nb
from scipy import ndimage

RAIZ = pathlib.Path(__file__).resolve().parents[2]
STL = RAIZ / 'simulacoes' / 'fluent' / '01_aerodinamica'
SAI = RAIZ / 'simulacoes' / 'python_lbm' / 'resultados'

# ---------------- dados físicos (os mesmos do docs/FLUENT.md) ----------------
U_FIS, RHO_FIS = 27.78, 1.153            # 100 km/h, ar a 33 °C
A_REF, L_REF = 5.314, 7.0                # área frontal (carro inteiro) e comprimento
CHAO = -1.29                              # Z do chão
R_RODA, ZC_RODA, YC_RODAS, XC_RODA, L_RODA = 0.39, -0.90, (-2.30, 1.70), 0.85, 0.215

# ---------------- D3Q19 ----------------
C = np.array([[0,0,0],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1],
              [1,1,0],[-1,-1,0],[1,-1,0],[-1,1,0],[1,0,1],[-1,0,-1],[1,0,-1],[-1,0,1],
              [0,1,1],[0,-1,-1],[0,1,-1],[0,-1,1]], np.int64)
W = np.array([1/3] + [1/18]*6 + [1/36]*12)
OPP = np.array([int(np.where((C == -c).all(1))[0][0]) for c in C])
def espelho(eixo):
    m = C.copy(); m[:, eixo] *= -1
    return np.array([int(np.where((C == r).all(1))[0][0]) for r in m])
MY, MZ = espelho(1), espelho(2)          # reflexão especular em y (teto) e em z (simetria / lateral)

# ---------------- geometria ----------------
def le_stl(f):
    b = pathlib.Path(f).read_bytes(); n = struct.unpack('<I', b[80:84])[0]
    return np.frombuffer(b, np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('c', '<u2')]), n, 84)['v'].astype(np.float64)

def voxeliza(dx, dom):
    """sólido[i,j,k] (i: Y, escoamento; j: Z, vertical; k: X >= 0, lateral). 0 ar, 1 carro, 2 roda dianteira, 3 traseira"""
    (Y0, NX), (NY,), (NZ,) = dom
    tri = np.concatenate([le_stl(STL / f) for f in ('veiculo.stl', 'rodas_dianteiras.stl', 'rodas_traseiras.stl')])
    tri = tri[tri[:, :, 0].max(1) >= -dx]                           # só o lado X >= 0 (e o que cruza a simetria)
    casca = np.zeros((NX, NY, NZ), bool)
    passo = dx * 0.35
    lado = np.linalg.norm(tri[:, [1, 2, 0]] - tri, axis=2).max(1)
    n = np.maximum(1, np.ceil(lado / passo).astype(int))
    for m in np.unique(n):                                           # amostra cada triângulo numa grade baricêntrica
        T = tri[n == m]; a, b = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing='ij'); s = a + b <= m
        l1, l2 = a[s] / m, b[s] / m; l0 = 1 - l1 - l2
        P = (T[:, None, 0] * l0[None, :, None] + T[:, None, 1] * l1[None, :, None] + T[:, None, 2] * l2[None, :, None]).reshape(-1, 3)
        i = np.floor((P[:, 1] - Y0) / dx).astype(int); j = np.floor((P[:, 2] - CHAO) / dx).astype(int); k = np.floor(P[:, 0] / dx).astype(int)
        ok = (i >= 0) & (i < NX) & (j >= 0) & (j < NY) & (k >= 0) & (k < NZ)
        casca[i[ok], j[ok], k[ok]] = True
    # tudo o que não é alcançável a partir do ar livre é sólido (une carroceria, detalhes e rodas sem depender de malhas fechadas)
    rot, _ = ndimage.label(~casca)
    ar = rot == rot[0, NY - 1, NZ - 1]
    sol = (~ar).astype(np.int8)
    # rodas (para girar): sólidos dentro do cilindro de cada pneu
    I, J, K = np.meshgrid((np.arange(NX) + 0.5) * dx + Y0, (np.arange(NY) + 0.5) * dx + CHAO, (np.arange(NZ) + 0.5) * dx, indexing='ij')
    for idr, yc in ((2, YC_RODAS[0]), (3, YC_RODAS[1])):
        dentro = ((I - yc) ** 2 + (J - ZC_RODA) ** 2 <= (R_RODA + dx) ** 2) & (np.abs(K - XC_RODA) <= L_RODA / 2 + dx) & (sol > 0)
        sol[dentro] = idr
    return sol

# ---------------- núcleo LBM ----------------
@nb.njit(parallel=True, fastmath=True, cache=True)
def passo(fA, fB, sol, nx, ny, nz, uin, tau0, cs2smag, esponja, uchao, wroda, yr, zr, forca, Cx, Cy, Cz, Wq, opp, my, mz):
    for i in nb.prange(nx):
        fx = 0.0; fy = 0.0; fz = 0.0
        fin = np.empty(19); feq = np.empty(19)
        tau_i = tau0 + (0.5 * (i - (nx - esponja)) / esponja if i > nx - esponja else 0.0)
        for j in range(ny):
            for k in range(nz):
                if sol[i, j, k] != 0:
                    continue
                for q in range(19):
                    si = i - Cx[q]; sj = j - Cy[q]; sk = k - Cz[q]
                    if sj < 0:                                   # chão móvel (velocidade uchao em +x)
                        fin[q] = fA[opp[q], i, j, k] + 6.0 * Wq[q] * Cx[q] * uchao
                        continue
                    qq = q
                    if sj >= ny:                                 # teto sem atrito
                        qq = my[qq]; sj = ny - 1
                    if sk < 0:                                   # plano de simetria
                        qq = mz[qq]; sk = 0
                    elif sk >= nz:                               # lateral sem atrito
                        qq = mz[qq]; sk = nz - 1
                    if si < 0:                                   # entrada: equilíbrio com (rho = 1, u = uin)
                        cu = 3.0 * Cx[q] * uin
                        fin[q] = Wq[q] * (1.0 + cu + 0.5 * cu * cu - 1.5 * uin * uin)
                        continue
                    if si >= nx:                                 # saída de pressão: equilíbrio com rho = 1 e a velocidade da última camada
                        r0 = 0.0; a0 = 0.0; b0 = 0.0; c0 = 0.0
                        for p in range(19):
                            v = fA[p, nx - 1, sj, sk]; r0 += v; a0 += Cx[p] * v; b0 += Cy[p] * v; c0 += Cz[p] * v
                        a0 /= r0; b0 /= r0; c0 /= r0
                        cu = 3.0 * (Cx[q] * a0 + Cy[q] * b0 + Cz[q] * c0)
                        fin[q] = Wq[q] * (1.0 + cu + 0.5 * cu * cu - 1.5 * (a0 * a0 + b0 * b0 + c0 * c0))
                        continue
                    s = sol[si, sj, sk]
                    if s != 0:                                   # elo com o carro: bounce-back (parede parada ou roda girando)
                        uwx = 0.0; uwy = 0.0
                        if s >= 2:
                            ry = (si + 0.5) - yr[s - 2]; rz = (sj + 0.5) - zr
                            uwx = -wroda * rz; uwy = wroda * ry
                        fo = fA[opp[q], i, j, k]
                        fin[q] = fo + 6.0 * Wq[q] * (Cx[q] * uwx + Cy[q] * uwy)
                        # quantidade de movimento entregue ao sólido, na direção de c_opp = -c_q; desconta a pressão de
                        # referência (rho = 1), que não se anula onde o pneu encosta no chão
                        m = fo + fin[q] - 2.0 * Wq[q]
                        fx -= Cx[q] * m; fy -= Cy[q] * m; fz -= Cz[q] * m
                    else:
                        fin[q] = fA[qq, si, sj, sk]
                # macroscópicas
                rho = 0.0; ux = 0.0; uy = 0.0; uz = 0.0
                for q in range(19):
                    rho += fin[q]; ux += Cx[q] * fin[q]; uy += Cy[q] * fin[q]; uz += Cz[q] * fin[q]
                ux /= rho; uy /= rho; uz /= rho
                usq = ux * ux + uy * uy + uz * uz
                pxx = 0.0; pyy = 0.0; pzz = 0.0; pxy = 0.0; pxz = 0.0; pyz = 0.0
                for q in range(19):
                    cu = 3.0 * (Cx[q] * ux + Cy[q] * uy + Cz[q] * uz)
                    feq[q] = Wq[q] * rho * (1.0 + cu + 0.5 * cu * cu - 1.5 * usq)
                    d = fin[q] - feq[q]
                    pxx += Cx[q] * Cx[q] * d; pyy += Cy[q] * Cy[q] * d; pzz += Cz[q] * Cz[q] * d
                    pxy += Cx[q] * Cy[q] * d; pxz += Cx[q] * Cz[q] * d; pyz += Cy[q] * Cz[q] * d
                if i == 0:                                       # entrada: velocidade imposta (densidade livre)
                    for q in range(19):
                        cu = 3.0 * Cx[q] * uin
                        fB[q, i, j, k] = Wq[q] * rho * (1.0 + cu + 0.5 * cu * cu - 1.5 * uin * uin)
                    continue
                Q = math.sqrt(pxx * pxx + pyy * pyy + pzz * pzz + 2.0 * (pxy * pxy + pxz * pxz + pyz * pyz))
                # zonas de amortecimento junto ao teto e à lateral (absorvem as ondas de pressão da partida)
                tj = tau_i + (0.25 * (j - (ny - 12)) / 12 if j > ny - 12 else 0.0) + (0.25 * (k - (nz - 12)) / 12 if k > nz - 12 else 0.0)
                tau = 0.5 * (tj + math.sqrt(tj * tj + cs2smag * Q / rho))   # Smagorinsky
                fat = 1.0 - 1.0 / tau
                for q in range(19):                              # colisão regularizada (só a parte de 2ª ordem do não-equilíbrio)
                    qxx = Cx[q] * Cx[q] - 1.0 / 3.0; qyy = Cy[q] * Cy[q] - 1.0 / 3.0; qzz = Cz[q] * Cz[q] - 1.0 / 3.0
                    f1 = 4.5 * Wq[q] * (qxx * pxx + qyy * pyy + qzz * pzz + 2.0 * (Cx[q] * Cy[q] * pxy + Cx[q] * Cz[q] * pxz + Cy[q] * Cz[q] * pyz))
                    fB[q, i, j, k] = feq[q] + fat * f1
        forca[i, 0] = fx; forca[i, 1] = fy; forca[i, 2] = fz

@nb.njit(parallel=True, cache=True)
def macro(f, sol, rho, ux, uy, uz, Cx, Cy, Cz):
    nx, ny, nz = sol.shape
    for i in nb.prange(nx):
        for j in range(ny):
            for k in range(nz):
                if sol[i, j, k] != 0:
                    rho[i, j, k] = 1.0; ux[i, j, k] = 0.0; uy[i, j, k] = 0.0; uz[i, j, k] = 0.0; continue
                r = 0.0; a = 0.0; b = 0.0; c = 0.0
                for q in range(19):
                    v = f[q, i, j, k]; r += v; a += Cx[q] * v; b += Cy[q] * v; c += Cz[q] * v
                rho[i, j, k] = r; ux[i, j, k] = a / r; uy[i, j, k] = b / r; uz[i, j, k] = c / r

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--teste', action='store_true'); ap.add_argument('--dx', type=float)
    ap.add_argument('--comprimentos', type=float, default=8.0, help='duração em comprimentos de carro percorridos pelo ar')
    a = ap.parse_args()
    dx = a.dx or (0.12 if a.teste else 0.06)   # 6 cm: 3 células na folga de 0,19 m sob o carro
    U = 0.10                                                     # velocidade de rede (Mach 0,17)
    Re_rede = 2.0e5 if not a.teste else 2.0e4
    # domínio (meio carro): 0,8 L à frente, 1,7 L atrás; 6 m de lateral; 7,5 m de altura (bloqueio de 5,9 %, corrigido no fim)
    Y0, Y1, ALT, LAT = -3.5 - 0.8 * L_REF, 3.5 + 1.7 * L_REF, 7.5, 6.0
    NX, NY, NZ = int(round((Y1 - Y0) / dx)), int(round(ALT / dx)), int(round(LAT / dx))
    print(f'grade {NX} x {NY} x {NZ} = {NX*NY*NZ/1e6:.2f} M células, dx = {dx*100:.0f} cm', flush=True)
    t0 = time.time(); sol = voxeliza(dx, ((Y0, NX), (NY,), (NZ,)))
    print(f'voxelização: {time.time()-t0:.1f} s, {np.count_nonzero(sol)} células sólidas', flush=True)
    # área frontal da metade, medida nos voxels (para conferência)
    A_vox = np.count_nonzero(sol.any(0)) * dx * dx
    nu = U * (L_REF / dx) / Re_rede; tau0 = 3 * nu + 0.5
    cs2smag = 18.0 * math.sqrt(2.0) * 0.17 ** 2
    passos_L = (L_REF / dx) / U                                  # passos para o ar percorrer um comprimento de carro
    N = int(a.comprimentos * passos_L) if not a.teste else int(4 * passos_L)
    media_desde = int(N * 0.5)
    dt = U * dx / U_FIS
    print(f'tau0 = {tau0:.6f}, passos = {N} ({N*dt:.2f} s físicos), média a partir de {media_desde}', flush=True)

    Cx, Cy, Cz = C[:, 0].copy(), C[:, 1].copy(), C[:, 2].copy()
    # começa com o ar já escoando a U (e o chão andando): partir do repouso deixa um ruído junto ao chão
    # que a viscosidade baixa (Reynolds alto) não amortece
    fA = np.empty((19, NX, NY, NZ), np.float32)
    for q in range(19):
        cu = 3 * C[q, 0] * U
        fA[q] = W[q] * (1 + cu + 0.5 * cu * cu - 1.5 * U * U)
    fB = np.empty_like(fA)
    forca = np.zeros((NX, 3))
    yr = np.array([(yc - Y0) / dx for yc in YC_RODAS]); zr = (ZC_RODA - CHAO) / dx
    wroda = U / (R_RODA / dx)
    q_rede = 0.5 * 1.0 * U ** 2; A_meia = (A_REF / 2) / dx ** 2
    hist = []
    SAI.mkdir(parents=True, exist_ok=True)
    k_meio = 0                                                  # plano de simetria (linha de centro)
    j_meio = int(round((0.0 - CHAO) / dx))                      # plano horizontal em Z = 0 (meia altura do carro)
    quadros_lado, quadros_topo = [], []
    rho = np.empty((NX, NY, NZ), np.float32); ux = np.empty_like(rho); uy = np.empty_like(rho); uz = np.empty_like(rho)
    soma = {'rho': np.zeros((NX, NY, NZ)), 'ux': np.zeros((NX, NY, NZ)), 'uy': np.zeros((NX, NY, NZ)), 'n': 0}
    cada_quadro = max(1, N // 160)
    t0 = time.time()
    for n in range(N):
        uin = U
        passo(fA, fB, sol, NX, NY, NZ, uin, tau0, cs2smag, 40, uin, wroda * uin / U, yr, zr, forca, Cx, Cy, Cz, W, OPP, MY, MZ)
        fA, fB = fB, fA
        F = forca.sum(0)
        cd, cl = F[0] / (q_rede * A_meia), F[1] / (q_rede * A_meia)
        hist.append((n, cd, cl))
        if n % cada_quadro == 0 or n == N - 1:
            macro(fA, sol, rho, ux, uy, uz, Cx, Cy, Cz)
            quadros_lado.append(np.sqrt(ux[:, :, k_meio] ** 2 + uy[:, :, k_meio] ** 2).astype(np.float16) / U)
            quadros_topo.append(np.sqrt(ux[:, j_meio, :] ** 2 + uz[:, j_meio, :] ** 2).astype(np.float16) / U)
            if n >= media_desde:
                soma['rho'] += rho; soma['ux'] += ux; soma['uy'] += uy; soma['n'] += 1
            if n % (cada_quadro * 10) == 0:
                el = time.time() - t0
                cdm = np.mean([h[1] for h in hist[media_desde:]]) if n > media_desde else float('nan')
                print(f'passo {n:6d}/{N}  Cd {cd:6.3f}  Cl {cl:6.3f}  Cd médio {cdm:6.3f}  {el/60:5.1f} min  '
                      f'({(n+1)*NX*NY*NZ/el/1e6:.1f} MLUPS)', flush=True)
            if not np.isfinite(cd):
                raise SystemExit('instável: Cd não finito')
    H = np.array(hist)
    sel = H[media_desde:]
    cd_m, cl_m = sel[:, 1].mean(), sel[:, 2].mean()
    cd_sd, cl_sd = sel[:, 1].std(), sel[:, 2].std()
    # bloqueio: seção do domínio (meia) vs. área frontal da metade
    eps = (A_REF / 2) / (LAT * ALT)
    cd_corr = cd_m / (1 + eps) ** 2; cl_corr = cl_m / (1 + eps) ** 2
    # pressão média e Cp no ponto da tomada do radiador (1 cm à frente da grade, na linha de centro)
    rm = soma['rho'] / max(1, soma['n'])
    cp = (rm - 1.0) / 3.0 / q_rede
    # decomposição: força de pressão integrada nas faces dos voxels (Cp médio da célula de ar vizinha)
    S = sol > 0; Fluido = ~S; dA = 1.0                            # área de uma face em células²
    cpz = np.where(Fluido, cp, 0.0)
    fr = S[1:, :, :] & Fluido[:-1, :, :]                         # face frontal do sólido (ar em i-1)
    tr = S[:-1, :, :] & Fluido[1:, :, :]                         # face traseira (ar em i+1)
    Fp_x = (cpz[:-1][fr].sum() - cpz[1:][tr].sum()) * dA
    em = S[:, 1:, :] & Fluido[:, :-1, :]                         # face de baixo do sólido (ar em j-1)
    ec = S[:, :-1, :] & Fluido[:, 1:, :]                         # face de cima (ar em j+1)
    Fp_y = (cpz[:, :-1][em].sum() - cpz[:, 1:][ec].sum()) * dA
    cd_p, cl_p = Fp_x / A_meia, Fp_y / A_meia                   # coeficientes de pressão (Cp já é adimensional)
    ig = int(math.floor((-3.512 - Y0) / dx)); jg = int(math.floor((-0.54 - CHAO) / dx))
    while sol[ig, jg, 0] != 0: ig -= 1
    cp_grade = float(cp[ig, jg, 0])
    res = {
        'metodo': 'Lattice Boltzmann D3Q19, BGK regularizado + LES Smagorinsky (Cs 0,17), meio carro com simetria',
        'dx_m': dx, 'grade': [NX, NY, NZ], 'celulas': NX * NY * NZ, 'passos': N, 'tempo_fisico_s': N * dt,
        'Re_rede': Re_rede, 'Re_real': U_FIS * L_REF / (1.88e-5 / RHO_FIS), 'mach_rede': U * math.sqrt(3),
        'area_frontal_ref_m2': A_REF, 'area_frontal_voxels_m2': 2 * A_vox, 'bloqueio': eps,
        'Cd': cd_m, 'Cd_desvio': cd_sd, 'Cd_corrigido_bloqueio': cd_corr,
        'Cl': cl_m, 'Cl_desvio': cl_sd, 'Cl_corrigido_bloqueio': cl_corr,
        'arrasto_N_100kmh': cd_corr * 0.5 * RHO_FIS * U_FIS ** 2 * A_REF,
        'sustentacao_N_100kmh': cl_corr * 0.5 * RHO_FIS * U_FIS ** 2 * A_REF,
        'potencia_arrasto_kW_100kmh': cd_corr * 0.5 * RHO_FIS * U_FIS ** 3 * A_REF / 1000,
        'Cd_pressao': cd_p / (1 + eps) ** 2, 'Cd_atrito': cd_corr - cd_p / (1 + eps) ** 2,
        'Cl_pressao': cl_p / (1 + eps) ** 2,
        'Cp_tomada_radiador': cp_grade, 'p_total_tomada_Pa_100kmh': (cp_grade + 0) * 0.5 * RHO_FIS * U_FIS ** 2,
        'tempo_computacao_min': (time.time() - t0) / 60,
    }
    sufixo = '_teste' if a.teste else ''
    (SAI / f'resultados{sufixo}.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    np.savez_compressed(SAI / f'campos{sufixo}.npz', lado=np.array(quadros_lado), topo=np.array(quadros_topo),
                        sol_lado=sol[:, :, k_meio], sol_topo=sol[:, j_meio, :], hist=H, media_desde=media_desde,
                        cp_lado=cp[:, :, k_meio].astype(np.float32), cp_topo=cp[:, j_meio, :].astype(np.float32),
                        um_lado=(np.hypot(soma['ux'], soma['uy'])[:, :, k_meio] / max(1, soma['n']) / U).astype(np.float32),
                        dx=dx, Y0=Y0, chao=CHAO, j_meio=j_meio, cp3d=cp.astype(np.float16), sol3d=sol)
    print(json.dumps(res, indent=2, ensure_ascii=False))

if __name__ == '__main__':
    main()
