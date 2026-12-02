"""Monta site/apr/graficos.json, os dados dos gráficos interativos da apresentação (configurador.html?apresentacao).

Entradas (pasta passada como argumento):
  - motor, ciclo27 (.json): curva de torque e perfil de velocidade da Elétrica;
  - item31, item33, item34, item35 (.json): séries capturadas dos scripts da Térmica (Drive, pastas Item NN).
As demais séries são calculadas com o relatório final da Elétrica e a Tabela 55 do memorial.
Os gráficos das planilhas são montados no próprio configurador (GRAFS); os da Térmica saem prontos daqui.

Uso: python3 ferramentas/apresentacao_graficos.py <pasta_dos_json>
       python3 ferramentas/apresentacao_graficos.py site/apr/graficos.json  # recalcula sem reexportar a Térmica
"""
import json, os, sys
from bisect import bisect_right
from math import pi

ENT = sys.argv[1]
SAI = os.path.join(os.path.dirname(__file__), '..', 'site', 'apr', 'graficos.json')
MEM = 'Memorial de cálculo – Térmica e Fluidos'


def le(n):
    p = os.path.join(ENT, n + '.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def r(v, d=1):
    return [None if x is None else round(x, d) for x in v]


MASSA, G, RHO, AREA, CD = 5200, 9.81, 1.1383, 5.1, 0.365
ETA_TRANS, ETA_MOTOR = 0.93, 0.95
RAIO, REDUCAO = 0.39, 13.07
MASSA_EQ = MASSA + (4 * 4 + 0.085 * REDUCAO**2 * ETA_TRANS) / RAIO**2
P_CORTE = 209.83  # kW no eixo
VMAX = 130  # km/h, índice M dos pneus


def interp(xs, ys, x):
    i = bisect_right(xs, x)
    if not i or i == len(xs):
        return ys[0 if not i else -1]
    return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1])


def rolamento(v):
    return MASSA * G * (0.012 + 0.23e-6 * v**2)


def arrasto(v):
    return 0.5 * RHO * CD * AREA * (v / 3.6)**2


def potencia_tracao(v):
    return (rolamento(v) + arrasto(v)) * v / (3600 * ETA_TRANS * ETA_MOTOR)


def forcas():
    # Tabela 55: interpola F_aero/V² entre pontos; fora deles, mantém Cd.
    tabela = [(40, 135, 631, 766, 8.5), (60, 300, 654, 954, 15.9),
              (80, 531, 687, 1218, 27.1), (90, 674, 707, 1381, 34.5),
              (100, 833, 729, 1563, 43.4), (120, 1200, 781, 1982, 66.1)]
    velocidades = [linha[0] for linha in tabela]
    coef = [fa / v**2 for v, fa, *_ in tabela]
    pontos = {linha[0]: linha[1:] for linha in tabela}
    vs = list(range(0, VMAX + 1, 2))
    dados = []
    for v in vs:
        a = interp(velocidades, coef, v) * v**2
        f = rolamento(v)
        dados.append(pontos.get(v, (a, f, a + f, (a + f) * v / 3600)))
    a, f, total, potencia = zip(*dados)
    return dict(v=vs, farr=r(a), frol=r(f), fres=r(total), pres=r(potencia, 2))


def desempenho(motor, resistivas):
    vs = list(range(VMAX + 1))
    rpm = motor['rpm'][1:]
    acel = {}
    aderencia = 0.8 * MASSA * G * (2.29 / 4) / (1 - 0.8 * (MASSA / MASSA_EQ) * (0.81 / 4))
    for modo, sufixo in (('pico', ''), ('cont', '_cont')):
        torque = motor['tq_' + modo][1:]
        fs = []
        for v in vs:
            omega = v / 3.6 * REDUCAO / RAIO
            # O item 28 parte com o torque do primeiro ponto em movimento.
            f = interp(rpm, torque, omega * 30 / pi) * REDUCAO * ETA_TRANS / RAIO
            fs.append(min(f, aderencia, P_CORTE * 3600 * ETA_TRANS / v) if v else min(f, aderencia))
        aceleracao = [(f - rolamento(v) - arrasto(v)) / MASSA_EQ for v, f in zip(vs, fs)]
        ts = [0]
        for a, b in zip(aceleracao, aceleracao[1:]):
            ts.append(ts[-1] + (1 / 3.6) / ((a + b) / 2))
        acel['t' + sufixo], acel['v' + sufixo] = r(ts, 2), vs
        resistivas['ptrac' + sufixo] = r([fs[v] * v / 3600 for v in resistivas['v']], 2)
    return acel


def energia(dados):
    # Itens 25–29: excedente parado sem A/C e déficit auxiliar rodando com sol.
    e_solar = (15.93778 * 0.99 - (22.314 - 8.21053)) * 0.98
    p_aux = (22.314 / 24 - 8.94 * 0.99 / 11) / 0.98
    vs = [0.2] + list(range(2, 121, 2))
    ps = [potencia_tracao(v) for v in vs]
    dados['autonomia_solar'] = dict(v=vs, km=r([e_solar * v / p for v, p in zip(vs, ps)], 3),
                                  kmkwh=r([v / (p + p_aux) for v, p in zip(vs, ps)], 3))

    ciclo = dados.get('ciclo27')
    if ciclo:
        ps = [0]
        for a, b in zip(ciclo['v'], ciclo['v'][1:]):
            media = (a + b) / 2
            # O cálculo da Tabela 9 usa as resistências no fim do passo e a velocidade média na potência.
            f = rolamento(b) + arrasto(b) + MASSA_EQ * (b - a) / (3.6 * 5)
            ps.append(max(0, f * media / (3600 * ETA_TRANS * ETA_MOTOR)))
        dados['ciclo27'] = {k: ciclo[k] for k in ('t', 'v', 'sit')} | {'p': r(ps, 2)}

    vs, dias = [], []
    for i in range(1, 901):
        v = i / 10
        horas = 7000 / v
        if 203.56 + e_solar * horas / 8 - potencia_tracao(v) * horas >= 0.10 * 203.56:
            vs.append(v)
            dias.append(horas / 8)
    dados['viagem29'] = {'s1': {'v': vs, 'dias': r(dias, 2)}}


if os.path.isfile(ENT):
    with open(ENT, encoding='utf-8') as arquivo:
        D = json.load(arquivo)
else:
    D = {n: j for n in ('motor', 'ciclo27') if (j := le(n)) is not None}
D['forcas'] = forcas()
if 'motor' in D:
    D['acel'] = desempenho(D['motor'], D['forcas'])
energia(D)

# massa por subárea (Inventário de Massas — Nômade, aba Resumo, carregado de projeto)
D['massa'] = [['Mecânica', 2218.5], ['Elétrica', 1405.0], ['Interiores', 544.0], ['Carga útil', 503.5],
              ['Térmica', 150.6], ['Acessórios externos', 62.5], ['Hidráulica', 26.0]]
# custo por subárea, mil R$ (aba Custos — resumo)
D['custos'] = [['Elétrica', 537.3], ['Mecânica', 256.9], ['Térmica', 155.1], ['Interiores', 76.5],
               ['Acessórios', 23.6], ['Hidráulica', 5.3], ['Carga útil', 1.0]]
# consumo diário da casa com ar-condicionado, kWh (aba Bateria De Baixa Tensão, energia real da bateria)
D['consumo'] = [['Ar-condicionado (2×)', 8.21], ['Ventiladores e bombas', 6.32], ['Fogão de indução', 2.42],
                ['Chuveiro elétrico', 1.74], ['Geladeira 90 L', 1.41], ['Eletrônicos e LED', 0.67],
                ['Direção elétrica', 0.42], ['Contatores, BMS, controle e válvula', 0.40],
                ['Exaustor MaxxFan', 0.38], ['Faróis', 0.34]]

# ---- item 33: freio
j = le('item33')
if j:
    S = j['series']
    D['item33'] = {
        'rot': 'Freio', 'item': '33', 'titulo': 'Temperatura do disco de freio',
        'x': {'t': 'Tempo', 'u': 's', 'min': 0, 'max': 60, 'dt': 0, 'dh': 1},
        'paineis': [{'y': {'t': 'Temperatura', 'u': '°C', 'min': 0, 'max': 300, 'dt': 0, 'd': 1}, 'ser': [
            {'n': 'Face de atrito (máx.)', 'x': S[0]['x'], 'y': S[0]['y']},
            {'n': 'Média do disco', 'x': S[1]['x'], 'y': S[1]['y']},
            {'n': 'Fundo da pista', 'x': S[2]['x'], 'y': S[2]['y'], 'cor': 2},
            {'n': 'Analítico', 'x': S[3]['x'], 'y': S[3]['y'], 'cor': 3, 'tr': 1}],
            'refs': [{'x': 5, 'n': 'fim da frenagem'}],
            'pts': [{'x': j['pico']['x'], 'y': j['pico']['y'], 'n': '261 °C em 4,97 s'}]}],
        'nota': 'Pico de 261 °C ao fim da frenagem de 30 para 10 m/s; um minuto depois, 153 °C.',
        'fonte': MEM + ', item 33 (diferenças finitas 2D; Ansys na mesma faixa)'}

# ---- item 34: bateria na recarga
j = le('item34')
if j:
    pf = j['placa_fria']['series']
    nomes = ['25 °C', '33 °C', '40 °C', '40 °C com chiller']
    ad = j['adiabatico']['series']
    D['item34'] = [{
        'rot': '80 kW com placa fria', 'item': '34', 'titulo': 'Recarga de 80 kW com placa fria',
        'x': {'t': 'Tempo de recarga', 'u': 'h', 'min': 0, 'max': 2.3, 'dt': 1, 'dh': 2},
        'paineis': [{'y': {'t': 'Temperatura da célula', 'u': '°C', 'min': 20, 'max': 55, 'dt': 0, 'd': 1},
                     'ser': [dict(n=nomes[k], x=s['x'], y=s['y'], **({'tr': 1} if k == 3 else {})) for k, s in enumerate(pf)],
                     'refs': [{'y': 45, 'n': 'limite em carga: 45 °C'}]}],
        'nota': '43,7 °C com 33 °C de ambiente, abaixo do limite de 45 °C.',
        'fonte': MEM + ', item 34 (modelo 1D conferido no Ansys: 43,69 °C)'}, {
        'rot': 'Sem resfriamento', 'item': '34', 'titulo': 'Recargas sem resfriamento',
        'x': {'t': 'Tempo de recarga', 'u': 'h', 'min': 0, 'max': 9.2, 'dt': 0, 'dh': 1},
        'paineis': [{'y': {'t': 'Temperatura das células', 'u': '°C', 'min': 20, 'max': 60, 'dt': 0, 'd': 1},
                     'ser': [{'n': '20 kW, 25 °C', 'x': ad[0]['x'], 'y': ad[0]['y']}, {'n': '20 kW, 33 °C', 'x': ad[1]['x'], 'y': ad[1]['y'], 'cor': 2},
                             {'n': '80 kW, 25 °C', 'x': ad[3]['x'], 'y': ad[3]['y'], 'cor': 1}, {'n': '80 kW, 33 °C', 'x': ad[4]['x'], 'y': ad[4]['y'], 'cor': 3}],
                     'refs': [{'y': 45, 'n': 'limite em carga: 45 °C'}]}],
        'nota': 'A 20 kW as células sobem menos de 5 °C; a 80 kW, quase 19 °C.',
        'fonte': MEM + ', item 34'}]

# ---- item 35: radiador, bomba e ventiladores
j = le('item35')
if j:
    rad = j['radiador']['series']
    ax, ay = [], []
    for p in rad[1]['passes']:
        ax += p['x']; ay += [p['y'], p['y']]
    b = j['bomba']['series']
    v = j['ventilador']['series']
    corta = lambda s, lim: ([x for x, y in zip(s['x'], s['y']) if y <= lim], [y for y in s['y'] if y <= lim])
    sx, sy = corta(b[1], 1.6)
    D['item35a'] = {
        'rot': 'Radiador', 'item': '35', 'titulo': 'Temperaturas ao longo do radiador',
        'x': {'t': 'Comprimento percorrido pelo fluido', 'u': 'm', 'min': 0, 'max': 3.2, 'dt': 1, 'dh': 2},
        'faixas': [[0, 0.8, 'Passe 1'], [0.8, 1.6, 'Passe 2'], [1.6, 2.4, 'Passe 3'], [2.4, 3.2, 'Passe 4']],
        'paineis': [{'y': {'t': 'Temperatura', 'u': '°C', 'min': 20, 'max': 55, 'dt': 0, 'd': 1}, 'ser': [
            {'n': 'Fluido', 'x': rad[0]['x'], 'y': rad[0]['y']}, {'n': 'Ar na saída', 'x': ax, 'y': ay, 'cor': 1}],
            'refs': [{'y': 25, 'n': 'ar na entrada: 25 °C'}]}],
        'nota': 'O fluido entra a 50,9 °C e sai a 40,0 °C, rejeitando 10,9 kW.',
        'fonte': MEM + ', item 35 (ε-NTU discretizado, UA = 622 W/K)'}
    D['item35b'] = {
        'rot': 'Bomba', 'item': '35', 'titulo': 'Ponto de operação da bomba',
        'x': {'t': 'Vazão', 'u': 'L/min', 'min': 0, 'max': 25, 'dt': 0, 'dh': 1},
        'paineis': [{'y': {'t': 'Pressão', 'u': 'bar', 'min': 0, 'max': 1.6, 'dt': 1, 'd': 3}, 'ser': [
            {'n': 'Bomba', 'x': b[0]['x'], 'y': b[0]['y']}, {'n': 'Sistema', 'x': sx, 'y': sy, 'cor': 1}],
            'pts': [{'x': j['bomba']['ponto_operacao']['x'], 'y': j['bomba']['ponto_operacao']['y'], 'n': '15,7 L/min a 0,845 bar', 'cor': 2}]}],
        'nota': '15,7 L/min a 0,85 bar, no cruzamento das curvas.',
        'fonte': MEM + ', item 35'}
    vx, vy = corta(v[1], 260)
    D['item35c'] = {
        'rot': 'Ventiladores', 'item': '35', 'titulo': 'Ventiladores e núcleo do radiador',
        'x': {'t': 'Vazão de ar', 'u': 'm³/h', 'min': 0, 'max': 7000, 'dt': 0, 'dh': 0},
        'paineis': [{'y': {'t': 'Pressão estática', 'u': 'Pa', 'min': 0, 'max': 260, 'dt': 0, 'd': 0}, 'ser': [
            {'n': 'Ventiladores', 'x': v[0]['x'], 'y': v[0]['y']}, {'n': 'Núcleo', 'x': vx, 'y': vy, 'cor': 1}],
            'pts': [{'x': j['ventilador']['ponto_operacao']['x'], 'y': j['ventilador']['ponto_operacao']['y'], 'n': '5.471 m³/h a 81 Pa', 'cor': 2, 'la': 'end', 'ld': -9}]}],
        'nota': '5.471 m³/h de ar com o carro parado, o pior caso.',
        'fonte': MEM + ', item 35'}

# ---- item 30: só os valores de regime (o módulo cabo_item30.py não está no Drive)
D['item30'] = {
    'tipo': 'barras', 'rot': 'Cabos', 'item': '30', 'titulo': 'Temperatura no centro do cabo',
    'barras': {'u': '°C', 'd': 1, 'semPct': 1, 'cor': 3, 'ref': {'x': 180, 'n': 'limite do cabo: 180 °C'}, 'itens': [
        ['400 A, par encostado, ar a 60 °C', 147.1], ['400 A, mesmo caso no Ansys', 146.8], ['400 A, cabo afastado, ar a 60 °C', 143.3],
        ['400 A, par, ar a 25 °C', 113.4], ['291 A (aclive de 6°), ar a 60 °C', 103.5]]},
    'nota': 'A 400 A o condutor fica 33 °C abaixo do limite; o Ansys confirma.',
    'fonte': MEM + ', item 30'}

# ---- item 31: cabine ao longo do dia
j = le('item31')
if j:
    S = j['series']
    D['item31'] = {
        'rot': 'Cabine ao sol', 'item': '31', 'titulo': 'Cabine fechada ao sol',
        'x': {'t': 'Hora solar', 'u': 'h', 'min': 6.5, 'max': 17.5, 'dt': 0, 'dh': 1},
        'paineis': [{'y': {'t': 'Temperatura do ar interno', 'u': '°C', 'min': 20, 'max': 60, 'dt': 0, 'd': 1}, 'ser': [
            {'n': 'Fechado desde cedo', 'x': S[0]['x'], 'y': S[0]['y']},
            {'n': 'Regime a cada hora', 'x': S[1]['x'], 'y': S[1]['y'], 'cor': 3, 'tr': 1},
            {'n': 'Estacionou ao meio-dia', 'x': S[2]['x'], 'y': S[2]['y'], 'cor': 1},
            {'n': 'Com exaustor ligado', 'x': S[3]['x'], 'y': S[3]['y'], 'cor': 2}],
            'refs': [{'y': 25, 'n': 'ambiente: 25 °C'}],
            'pts': [{'x': 14.273, 'y': 50.0, 'n': 'máx. 50 °C às 14h15', 'cor': 0, 'lu': 12}]}],
        'nota': 'Máximo de 50 °C às 14h15; com o exaustor ligado, 32 °C.',
        'fonte': MEM + ', item 31 (frente para o norte, pior orientação)'}
    D['carga32'] = sorted([[{'Paredes': 'Paredes, teto e piso', 'Vidros conv.': 'Vidros (convecção)', 'Ventilação sens.': 'Ventilação (sensível)',
                             'Pessoas sens.': 'Pessoas (sensível)', 'Pessoas lat.': 'Pessoas (latente)', 'Ventilação lat.': 'Ventilação (latente)'}.get(n, n), w]
                           for n, w in j['carga32']], key=lambda i: -i[1])

os.makedirs(os.path.dirname(SAI), exist_ok=True)
json.dump(D, open(SAI, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('gravado', os.path.relpath(SAI), round(os.path.getsize(SAI) / 1024, 1), 'kB; chaves:', ', '.join(D))
