"""Monta site/apr/graficos.json, os dados dos gráficos interativos da apresentação (configurador.html?apresentacao).

Entradas (pasta passada como argumento):
  - forcas, acel, motor, autonomia_solar, ciclo27, viagem29 (.json): séries da Planilha Final – Elétrica;
  - item31, item33, item34, item35 (.json): séries capturadas dos scripts da Térmica (Drive, pastas Item NN).
Os gráficos das planilhas são montados no próprio configurador (GRAFS); os da Térmica saem prontos daqui.

Uso: python3 ferramentas/apresentacao_graficos.py <pasta_dos_json>
"""
import json, os, sys

ENT = sys.argv[1]
SAI = os.path.join(os.path.dirname(__file__), '..', 'site', 'apr', 'graficos.json')
MEM = 'Memorial de cálculo – Térmica e Fluidos'


def le(n):
    p = os.path.join(ENT, n + '.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None


def r(v, d=1):
    return [None if x is None else round(x, d) for x in v]


D = {}
for n in ('forcas', 'acel', 'motor', 'autonomia_solar', 'ciclo27', 'viagem29'):
    j = le(n)
    if j is not None:
        D[n] = j

# a aba 28 segue acelerando além do limite de rotação (135,7 km/h): corta as curvas nesse limite
VMAX = 135.7
if 'acel' in D:
    A = D['acel']
    for t, v in (('t', 'v'), ('t_cont', 'v_cont')):
        if t in A:
            k = [i for i, x in enumerate(A[v]) if x <= VMAX]
            A[t] = [A[t][i] for i in k]; A[v] = [A[v][i] for i in k]
if 'forcas' in D:
    F = D['forcas']
    # curvas contínuas com as mesmas fórmulas da aba Aerodinâmica (confere com os pontos de 20 a 120 km/h)
    m, g, rho, cd, af = 5200, 9.81, 1.1383, 0.369, 5.1
    crr0, dcrr = 0.01, 6.214e-5   # Crr = 0,01 + 6,214e-5·v[km/h]: 0,0112428 a 20 km/h e 0,016214 a 100 km/h na aba
    for v0, fr, fa in zip(F['v'], F['frol'], F['farr']):
        assert abs(m * g * (crr0 + dcrr * v0) - fr) < 1 and abs(0.5 * rho * cd * af * (v0 / 3.6) ** 2 - fa) < 1, (v0, fr, fa)
    vv = list(range(0, 131, 2))
    F['v'] = vv
    F['frol'] = [round(m * g * (crr0 + dcrr * v), 1) for v in vv]
    F['farr'] = [round(0.5 * rho * cd * af * (v / 3.6) ** 2, 1) for v in vv]
    F['fres'] = [round(a + b, 1) for a, b in zip(F['frol'], F['farr'])]
    F['pres'] = [round(f * v / 3.6 / 1000, 2) for f, v in zip(F['fres'], vv)]
    F['crr'] = [round(crr0 + dcrr * v, 5) for v in vv]
    k = [i for i, x in enumerate(F['v28']) if x <= VMAX]
    for c in ('v28', 'ftrac', 'ptrac', 'fres28', 'ftrac_cont', 'ptrac_cont'):
        if c in F:
            F[c] = [F[c][i] for i in k]
# item 29: só as velocidades viáveis de cada estratégia (bateria nunca abaixo do mínimo)
if 'viagem29' in D:
    for s in ('s1', 's2', 's3'):
        S = D['viagem29'].get(s)
        if S:
            k = [i for i, ok in enumerate(S['viavel']) if ok]
            D['viagem29'][s] = {'v': [S['v'][i] for i in k], 'dias': [S['dias'][i] for i in k]}
for c in ('ciclo27',):
    if c in D:
        D[c].pop('dist', None); D[c].pop('e', None)

# massa por subárea (Inventário de Massas — Nômade, aba Resumo, carregado de projeto)
D['massa'] = [['Mecânica', 2120.0], ['Elétrica', 1439.0], ['Interiores', 544.0], ['Carga útil', 503.5],
              ['Térmica', 152.0], ['Acessórios externos', 62.5], ['Hidráulica', 26.0]]
# custo por subárea, mil R$ (aba Custos — resumo)
D['custos'] = [['Elétrica', 537.3], ['Mecânica', 168.9], ['Térmica', 155.0], ['Interiores', 76.5],
               ['Acessórios', 23.6], ['Hidráulica', 5.3], ['Carga útil', 1.0]]
# consumo diário da casa com ar-condicionado, kWh (aba Bateria De Baixa Tensão, energia real da bateria)
D['consumo'] = [['Ar-condicionado (2×)', 8.21], ['Ventiladores e bombas', 6.28], ['Fogão de indução', 2.42],
                ['Chuveiro elétrico', 1.74], ['Geladeira 90 L', 1.41], ['Eletrônicos e LED', 0.67],
                ['Direção elétrica', 0.42], ['Exaustor MaxxFan', 0.38], ['Contatores, BMS e controle', 0.37]]

# ---- item 33: freio
j = le('item33')
if j:
    S = j['series']
    D['item33'] = {
        'rot': 'Freio', 'item': '33', 'titulo': 'Disco traseiro: frenagem de 30 para 10 m/s em 5 s e resfriamento',
        'x': {'t': 'Tempo', 'u': 's', 'min': 0, 'max': 60, 'dt': 0, 'dh': 1},
        'paineis': [{'y': {'t': 'Temperatura', 'u': '°C', 'min': 0, 'max': 300, 'dt': 0, 'd': 1}, 'ser': [
            {'n': 'Face de atrito (máx.)', 'x': S[0]['x'], 'y': S[0]['y']},
            {'n': 'Média do disco', 'x': S[1]['x'], 'y': S[1]['y']},
            {'n': 'Fundo da pista', 'x': S[2]['x'], 'y': S[2]['y'], 'cor': 2},
            {'n': 'Analítico', 'x': S[3]['x'], 'y': S[3]['y'], 'cor': 3, 'tr': 1}],
            'refs': [{'x': 5, 'n': 'fim da frenagem'}],
            'pts': [{'x': j['pico']['x'], 'y': j['pico']['y'], 'n': '261 °C em 4,97 s'}]}],
        'nota': 'Pico de 261 °C na face ao fim da frenagem (586 kJ no disco); em 60 s o disco já está em 153 °C. A solução analítica confirma o início.',
        'fonte': MEM + ', item 33 (diferenças finitas 2D; Ansys na mesma faixa)'}

# ---- item 34: bateria na recarga
j = le('item34')
if j:
    pf = j['placa_fria']['series']
    nomes = ['25 °C', '33 °C', '40 °C', '40 °C com chiller']
    ad = j['adiabatico']['series']
    D['item34'] = [{
        'rot': '80 kW com placa fria', 'item': '34', 'titulo': 'Célula mais quente na recarga de 80 kW, por temperatura ambiente',
        'x': {'t': 'Tempo de recarga', 'u': 'h', 'min': 0, 'max': 2.3, 'dt': 1, 'dh': 2},
        'paineis': [{'y': {'t': 'Temperatura da célula', 'u': '°C', 'min': 20, 'max': 55, 'dt': 0, 'd': 1},
                     'ser': [dict(n=nomes[k], x=s['x'], y=s['y'], **({'tr': 1} if k == 3 else {})) for k, s in enumerate(pf)],
                     'refs': [{'y': 45, 'n': 'limite em carga: 45 °C'}]}],
        'nota': 'Com o radiador, a célula fica em 43,7 °C a 33 °C de ambiente, abaixo de 45 °C; a 40 °C passaria do limite, por isso o BMS reduz a recarga para 55 kW.',
        'fonte': MEM + ', item 34 (modelo 1D conferido no Ansys: 43,69 °C)'}, {
        'rot': 'Sem resfriamento', 'item': '34', 'titulo': 'Recargas de 20 e 80 kW sem resfriamento (pack adiabático)',
        'x': {'t': 'Tempo de recarga', 'u': 'h', 'min': 0, 'max': 9.2, 'dt': 0, 'dh': 1},
        'paineis': [{'y': {'t': 'Temperatura das células', 'u': '°C', 'min': 20, 'max': 60, 'dt': 0, 'd': 1},
                     'ser': [{'n': '20 kW, 25 °C', 'x': ad[0]['x'], 'y': ad[0]['y']}, {'n': '20 kW, 33 °C', 'x': ad[1]['x'], 'y': ad[1]['y'], 'cor': 2},
                             {'n': '80 kW, 25 °C', 'x': ad[3]['x'], 'y': ad[3]['y'], 'cor': 1}, {'n': '80 kW, 33 °C', 'x': ad[4]['x'], 'y': ad[4]['y'], 'cor': 3}],
                     'refs': [{'y': 45, 'n': 'limite em carga: 45 °C'}]}],
        'nota': 'No carregador de 20 kW as células sobem só 4,7 °C em 9,2 h e dispensam resfriamento; a 80 kW subiriam 18,8 °C e passariam do limite a 33 °C.',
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
        'rot': 'Radiador', 'item': '35', 'titulo': 'Temperaturas do fluido e do ar ao longo do radiador (4 passes)',
        'x': {'t': 'Comprimento percorrido pelo fluido', 'u': 'm', 'min': 0, 'max': 3.2, 'dt': 1, 'dh': 2},
        'faixas': [[0, 0.8, 'Passe 1'], [0.8, 1.6, 'Passe 2'], [1.6, 2.4, 'Passe 3'], [2.4, 3.2, 'Passe 4']],
        'paineis': [{'y': {'t': 'Temperatura', 'u': '°C', 'min': 20, 'max': 55, 'dt': 0, 'd': 1}, 'ser': [
            {'n': 'Fluido', 'x': rad[0]['x'], 'y': rad[0]['y']}, {'n': 'Ar na saída', 'x': ax, 'y': ay, 'cor': 1}],
            'refs': [{'y': 25, 'n': 'ar na entrada: 25 °C'}]}],
        'nota': 'O fluido entra a 50,9 °C e sai a 40,0 °C, rejeitando os 10,9 kW de perdas do motor e do inversor na potência máxima.',
        'fonte': MEM + ', item 35 (ε-NTU discretizado, UA = 622 W/K)'}
    D['item35b'] = {
        'rot': 'Bomba', 'item': '35', 'titulo': 'Ponto de operação da bomba Pierburg CWA 150',
        'x': {'t': 'Vazão', 'u': 'L/min', 'min': 0, 'max': 25, 'dt': 0, 'dh': 1},
        'paineis': [{'y': {'t': 'Pressão', 'u': 'bar', 'min': 0, 'max': 1.6, 'dt': 1, 'd': 3}, 'ser': [
            {'n': 'Bomba', 'x': b[0]['x'], 'y': b[0]['y']}, {'n': 'Sistema', 'x': sx, 'y': sy, 'cor': 1}],
            'pts': [{'x': j['bomba']['ponto_operacao']['x'], 'y': j['bomba']['ponto_operacao']['y'], 'n': '15,7 L/min a 0,845 bar', 'cor': 2}]}],
        'nota': 'O cruzamento das curvas dá 15,7 L/min; a maior perda de carga é a do inversor (0,52 bar).',
        'fonte': MEM + ', item 35'}
    vx, vy = corta(v[1], 260)
    D['item35c'] = {
        'rot': 'Ventiladores', 'item': '35', 'titulo': 'Lado do ar: 2 ventiladores SPAL de 16″ e o núcleo do radiador',
        'x': {'t': 'Vazão de ar', 'u': 'm³/h', 'min': 0, 'max': 7000, 'dt': 0, 'dh': 0},
        'paineis': [{'y': {'t': 'Pressão estática', 'u': 'Pa', 'min': 0, 'max': 260, 'dt': 0, 'd': 0}, 'ser': [
            {'n': 'Ventiladores', 'x': v[0]['x'], 'y': v[0]['y']}, {'n': 'Núcleo', 'x': vx, 'y': vy, 'cor': 1}],
            'pts': [{'x': j['ventilador']['ponto_operacao']['x'], 'y': j['ventilador']['ponto_operacao']['y'], 'n': '5.471 m³/h a 81 Pa', 'cor': 2, 'la': 'end', 'ld': -9}]}],
        'nota': 'Com o carro parado (pior caso), os ventiladores passam 5.471 m³/h pelo núcleo, 4,75 m/s na face.',
        'fonte': MEM + ', item 35'}

# ---- item 30: só os valores de regime (o módulo cabo_item30.py não está no Drive)
D['item30'] = {
    'tipo': 'barras', 'rot': 'Cabos', 'item': '30', 'titulo': 'Centro do condutor dos cabos CC de 70 mm² em regime permanente',
    'barras': {'u': '°C', 'd': 1, 'semPct': 1, 'cor': 3, 'ref': {'x': 180, 'n': 'limite do cabo: 180 °C'}, 'itens': [
        ['400 A, par encostado, ar a 60 °C', 147.1], ['400 A, mesmo caso no Ansys', 146.8], ['400 A, cabo afastado, ar a 60 °C', 143.3],
        ['400 A, par, ar a 25 °C', 113.4], ['291 A (aclive de 6°), ar a 60 °C', 103.5]]},
    'nota': 'Na corrente máxima do pack, o condutor fica 33 °C abaixo do limite; o campo 2D em Python e o Ansys diferem 0,35 °C.',
    'fonte': MEM + ', item 30'}

# ---- item 31: cabine ao longo do dia
j = le('item31')
if j:
    S = j['series']
    D['item31'] = {
        'rot': 'Cabine ao sol', 'item': '31', 'titulo': 'Cabine fechada ao sol em 21 de junho, com 25 °C fora',
        'x': {'t': 'Hora solar', 'u': 'h', 'min': 6.5, 'max': 17.5, 'dt': 0, 'dh': 1},
        'paineis': [{'y': {'t': 'Temperatura do ar interno', 'u': '°C', 'min': 20, 'max': 60, 'dt': 0, 'd': 1}, 'ser': [
            {'n': 'Fechado desde cedo', 'x': S[0]['x'], 'y': S[0]['y']},
            {'n': 'Regime a cada hora', 'x': S[1]['x'], 'y': S[1]['y'], 'cor': 3, 'tr': 1},
            {'n': 'Estacionou ao meio-dia', 'x': S[2]['x'], 'y': S[2]['y'], 'cor': 1},
            {'n': 'Com exaustor ligado', 'x': S[3]['x'], 'y': S[3]['y'], 'cor': 2}],
            'refs': [{'y': 25, 'n': 'ambiente: 25 °C'}],
            'pts': [{'x': 14.273, 'y': 50.0, 'n': 'máx. 50 °C às 14h15', 'cor': 0, 'lu': 12}]}],
        'nota': 'Ao meio-dia o regime permanente é de 52,4 °C (65,8 °C sem película); o exaustor de 30 W segura a cabine em 32 °C.',
        'fonte': MEM + ', item 31 (frente para o norte, pior orientação)'}
    D['carga32'] = sorted([[{'Paredes': 'Paredes, teto e piso', 'Vidros conv.': 'Vidros (convecção)', 'Ventilação sens.': 'Ventilação (sensível)',
                             'Pessoas sens.': 'Pessoas (sensível)', 'Pessoas lat.': 'Pessoas (latente)', 'Ventilação lat.': 'Ventilação (latente)'}.get(n, n), w]
                           for n, w in j['carga32']], key=lambda i: -i[1])

os.makedirs(os.path.dirname(SAI), exist_ok=True)
json.dump(D, open(SAI, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('gravado', os.path.relpath(SAI), round(os.path.getsize(SAI) / 1024, 1), 'kB; chaves:', ', '.join(D))
