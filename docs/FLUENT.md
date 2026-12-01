# Simulação no Ansys Fluent: passo a passo

Três simulações, todas a partir dos STL de `modelos_3d/` e `simulacoes/fluent/`:

| # | Simulação | Pasta | Responde |
|---|---|---|---|
| 1 | Aerodinâmica externa | `simulacoes/fluent/01_aerodinamica/` | Cd, Cl, potência de arrasto, pressão disponível na tomada de ar do radiador |
| 2 | Ar pelo radiador | `simulacoes/fluent/02_radiador/` | Perda de carga no módulo, distribuição de velocidade no núcleo, aquecimento do ar com 10,9 kW (itens 11 e 35) |
| 3 | Placa fria da bateria | `simulacoes/fluent/03_placa_fria/` | Perda de carga (141 Pa no inventário), temperatura da face das células (item 34) |

Os números abaixo valem para o Fluent 2023 R2 ou mais novo. Os nomes das etapas do Fluent Meshing mudam um pouco entre versões, mas a ordem é a mesma.

## 0. Antes de começar

**Coordenadas** (as mesmas do STL da equipe no Fusion), em metros:

- X lateral, + para a esquerda (lado do motorista).
- Y = s − 3,5, + para trás. A frente do carro fica em Y = −3,5 e a traseira em +3,5.
- Z = h − 1,1, + para cima. O fundo (h = 0) fica em Z = −1,1 e o chão em Z = −1,29 (vão livre de 0,19 m).

O ar vem da frente, ou seja, escoa no sentido +Y.

**Onde ficam os arquivos:**

- `modelos_3d/stl/`: o carro inteiro, uma peça por arquivo, com portas, janela, toldo e gavetas solares fechados. A lista completa, com medidas, está em `modelos_3d/stl/INDICE.md`. São 87 peças: carroceria, vidro, rodas, detalhes externos, painel solar, cabine, interior, elétrico, água e térmico, e mecânico. Servem de referência e para montar outros casos. As peças internas não precisam ser fechadas (estanques).
- `simulacoes/fluent/`: os três conjuntos prontos para malhar. Cada arquivo vira uma zona com o mesmo nome no Fluent Meshing, então as condições de contorno já chegam nomeadas.
- Para refazer tudo depois de mudar o modelo, rode na raiz do repositório:
  1. Sirva o site:
     ```bash
     cd site && python3 -m http.server 8765
     ```
  2. Em outro terminal, na raiz do repositório:
     ```bash
     node ferramentas/exporta_stl.js
     ```
     ```bash
     python3 ferramentas/gera_cfd.py
     ```

**Limitações da geometria (pendências do CAD):**

- **Carroceria:** é a malha usada no site (14,7 mil triângulos), simplificada a partir do `carcaça.stl` do Fusion. Ela é fechada e serve para a aerodinâmica. Quando as pendências do CAD forem feitas no Fusion, exporte o STL com as mesmas coordenadas e substitua `modelos_3d/stl/carcaca/carcaca.stl` antes de rodar `gera_cfd.py`.
- **Nariz:** continua fechado (falta o recorte da tomada de ar de 840 × 280 mm). Por isso o ar do radiador fica numa simulação à parte (2), e a simulação 1 dá a pressão disponível na frente da grade.
- **MaxxFan:** o furo de 356 × 356 mm ainda não foi aberto. O exaustor aparece como volume sobre o teto, o que basta para a aerodinâmica.
- **Não modelados:** bombas, válvula de 3 vias, reservatório e mangueiras.

**Licença Student:** limita a malha a cerca de 1 milhão de células. Nessa licença:
- Use meio carro na simulação 1 (seção 1.1).
- Siga os tamanhos marcados como "Student".

## 1. Aerodinâmica externa

### 1.1 Malha (Fluent Meshing, fluxo Fault-tolerant Meshing)

1. Abra o Fluent Launcher em **Meshing**, com 4 ou mais processos. Em **Workflow**, escolha **Fault-tolerant Meshing**.
2. **Import CAD and Part Management.** Importe estes arquivos de `simulacoes/fluent/01_aerodinamica/`, com unidade **m** e um objeto por arquivo:
   - `veiculo.stl`
   - `rodas_dianteiras.stl`
   - `rodas_traseiras.stl`
   - `tunel_entrada.stl`
   - `tunel_saida.stl`
   - `tunel_solo.stl`
   - `tunel_teto.stl`
   - `tunel_lateral_esq.stl`
   - `tunel_lateral_dir.stl`

   Para **meio carro** (Student), troque `tunel_lateral_dir.stl` por `tunel_simetria.stl`. É o plano X = 0; o lado do motorista (X > 0) fica no modelo.

   Na árvore **Part Management**, mande tudo para o **Meshing Model**. O tipo de malha muda por grupo:
   - `veiculo` e as rodas: **Wrap**, porque o envoltório fecha folgas e sobreposições entre as peças.
   - Faces do túnel: **CAD**, conformes.
3. **Describe Geometry and Flow.** Escolha escoamento externo em volta do objeto. Não crie as fronteiras externas automáticas (o túnel já foi importado). Se a sua versão exigir, use a opção de região existente.

   O túnel tem 22 × 63 × 12 m, com 3 comprimentos à frente e 6 atrás. Bloqueia 1,9 % da seção. O solo está 10 mm acima da base dos pneus, para o contato virar uma pequena área e não uma aresta.
4. **Create Local Refinement Regions.** Crie uma caixa de refino com `refino_esteira.stl` (importe como objeto de construção) ou digite os limites: X ±1,6; Y −4,5 a 12; Z −1,28 a 1,6. Tamanho: 60 mm (Student: 150 mm).
5. **Choose Mesh Control Options.** Tamanhos de superfície:

   | Região | Normal | Student |
   |---|---|---|
   | `veiculo` | 5 a 40 mm, curvatura 12°, proximidade ligada | 15 a 60 mm |
   | Rodas | 10 mm | 20 mm |
   | Túnel | até 1 m | até 1 m |

6. **Generate the Surface Mesh.** Depois **Extract Edge Features**.
7. **Identify Regions.** Use um ponto de material no ar, à frente do carro: (0; −12; 3). Para meio carro: (3; −12; 3). A região deve ser do tipo **fluid**. O interior do carro fica como região morta (dead).
8. **Define Leakage Threshold.** Aceite o valor proposto. A carroceria é fechada, então não deve aparecer vazamento.
9. **Add Boundary Layers.** Nos objetos `veiculo`, `rodas_*` e `tunel_solo`:
   - 5 camadas, primeira altura de 1 mm, crescimento de 1,2 (Student: 3 camadas).
   - Com 100 km/h dá y+ entre 30 e 100, faixa boa para o k-ω SST com funções de parede.
10. **Generate the Volume Mesh.** Use **poly-hexcore**. Ordem de grandeza: 5 a 10 milhões de células no carro inteiro e menos de 1 milhão no meio carro Student.
11. Confira a malha com **Mesh → Check** e **Quality**: qualidade ortogonal mínima acima de 0,1. Clique em **Switch to Solution**.

### 1.2 Configuração (Fluent Solution)

**Modelo e material**

- **General:** pressure-based, steady. Velocidade absoluta.
- **Models → Viscous:** k-omega **SST**. Deixe energia desligada (escoamento isotérmico).
- **Materials → air:** ρ = 1,153 kg/m³ e μ = 1,88 × 10⁻⁵ Pa·s (ar a 33 °C, a temperatura de projeto do radiador).

**Condições de contorno** (velocidade de projeto: 100 km/h = 27,78 m/s):

| Zona | Tipo | Valores |
|---|---|---|
| `tunel_entrada` | velocity-inlet | 27,78 m/s normal à face; intensidade 1 %, razão de viscosidade 10 |
| `tunel_saida` | pressure-outlet | 0 Pa manométrico |
| `tunel_solo` | wall, **moving**, translacional | 27,78 m/s na direção (0; 1; 0) |
| `tunel_teto`, `tunel_lateral_*`, `tunel_simetria` | symmetry | parede sem atrito |
| `veiculo` | wall, parada | sem deslizamento |
| `rodas_dianteiras` | wall, **moving**, rotacional | eixo (1; 0; 0) pela origem (0; −2,30; −0,90); 71,2 rad/s (= 27,78/0,39) |
| `rodas_traseiras` | wall, **moving**, rotacional | eixo (1; 0; 0) pela origem (0; 1,70; −0,90); 71,2 rad/s |

O sentido de giro positivo em torno de +X faz a base do pneu andar junto com o solo.

**Valores de referência** (Reference Values, compute from `tunel_entrada`):

- Área: **5,314 m²** (carro inteiro) ou **2,657 m²** (meio carro). A área frontal está em `simulacoes/fluent/01_aerodinamica/area_frontal.txt`.
- Velocidade 27,78 m/s, densidade 1,153 kg/m³, comprimento 7,0 m.

**Solução**

- Coupled, com pseudo-transient ligado. Discretização de segunda ordem para pressão, momento e turbulência.
- **Report Definitions:**
  - **Drag:** forças em `veiculo` e `rodas_*`, direção (0; 1; 0), coeficiente Cd.
  - **Lift:** mesmas zonas, direção (0; 0; 1), Cl.
  - Crie os report plots dos dois.
- **Pressão na tomada do radiador:**
  1. Em **Surface → Plane**, crie um plano limitado por 3 pontos, 1 cm à frente da grade:
     - (−0,42; −3,512; −0,68)
     - (0,42; −3,512; −0,68)
     - (−0,42; −3,512; −0,40)

     Marque "bounded".
  2. Crie um report da **pressão total média por área** nesse plano. É a pressão de entrada da simulação 2.
- **Inicialização:** hybrid. Rode de 800 a 1500 iterações. Considere convergido quando o Cd variar menos de 0,5 % nas últimas 200 iterações e os resíduos estiverem abaixo de 10⁻⁴.

### 1.3 Resultados

| Grandeza | Como obter |
|---|---|
| **Cd e Cl** | Os reports. No meio carro, as forças e a área são metade, e o Cd sai igual. |
| **Potência de arrasto a 100 km/h** | P = ½ ρ Cd A v³ = 65,7 kW × Cd. Por exemplo, Cd = 0,40 → 26 kW. Compare com o consumo previsto. |
| **Pressão total na grade** | O report do plano. Com o carro parado ela é 0 Pa. A 100 km/h fica perto da pressão dinâmica (½ ρ v² = 445 Pa) se o ponto estiver na zona de estagnação. |
| **Imagens** | Contornos de Cp no carro, linhas de corrente nos planos X = 0 e Z = −0,5, e iso-superfície de velocidade total = 0 (bolha de recirculação atrás). |

Repita a 80 km/h (22,22 m/s; rodas a 57,0 rad/s) para a curva de arrasto.

### 1.4 Resultado obtido (29/11/2026)

Rodada em regime permanente na licença Student do Fluent 2026 R1:
- Malha: carro inteiro, 378 mil células poly-hexcore, qualidade ortogonal mínima de 0,047.
- Modelo: k-ω SST, 100 km/h, chão móvel e rodas girando, 224 iterações.

Os arquivos estão em `simulacoes/fluent/01_aerodinamica/resultados_fluent/`:
- os dois `.out` do Fluent;
- os gráficos `cd.png`, `cl.png` e `cd_cl.png`;
- o `resumo.txt`;
- o `graficos.py`, que refaz tudo a partir dos `.out`.

| Grandeza | Valor (média das últimas 50 iterações) |
|---|---|
| Cd | **0,366** (variação de 0,0004) |
| Cl | **−0,088** (força para baixo; variação de 0,003) |
| Arrasto a 100 km/h | 866 N |
| Sustentação a 100 km/h | −208 N (0,4 % do peso carregado) |
| Potência de arrasto a 100 km/h | 24,0 kW |

**Efeito da velocidade.** Acima de Re ≈ 10⁶ o Cd deste carro quase não muda: a 40 km/h (Re = 4,8 × 10⁶) espera-se 0,37, porque o atrito na pele cresce um pouco. A força cresce com v² e a potência com v³:

| Velocidade | Arrasto | Potência |
|---|---|---|
| 40 km/h | 138 N | 1,5 kW |
| 80 km/h | 554 N | 12,3 kW |
| 100 km/h | 866 N | 24,0 kW |
| 120 km/h | 1246 N | 41,5 kW |

Com 4738 kg e coeficiente de rolamento de 0,008 (valor típico, a confirmar com o pneu), o rolamento dá cerca de 370 N. Ele supera o arrasto abaixo de uns 65 km/h.

## 2. Ar pelo radiador

O módulo real tem estas peças, nesta ordem:

1. **Tomada de ar** de 840 × 280 mm na face do nariz.
2. **Bocal** que abre até o núcleo.
3. **Núcleo** de 800 × 400 × 66 mm (meio poroso).
4. **Coifa** até o plano dos 2 ventiladores SPAL VA18.

Os arquivos de `simulacoes/fluent/02_radiador/` formam três regiões fechadas, que se tocam em `rad_nucleo_frente` e `rad_nucleo_tras`.

### 2.1 Malha

1. Fault-tolerant Meshing. Importe os 7 STL (m, um objeto por arquivo), todos com malha **CAD** (conforme).
2. **Describe Geometry and Flow:** escoamento interno.
3. **Tamanhos:** 5 mm nas paredes; 3 mm no núcleo (`rad_nucleo_*`); proximidade ligada.
4. **Identify Regions:** três pontos de material, todos do tipo **fluid**:

   | Região | Ponto (X; Y; Z) |
   |---|---|
   | `bocal` | (0; −3,42; −0,55) |
   | `nucleo` | (0; −3,307; −0,55) |
   | `coifa` | (0; −3,22; −0,55) |

   As faces `rad_nucleo_frente` e `rad_nucleo_tras` viram interior entre regiões.
5. **Boundary layers:** 3 camadas nas paredes (`rad_parede_*`, `rad_nucleo_paredes`). Malha volumétrica **poly-hexcore**; fica bem abaixo de 1 milhão de células.

### 2.2 Configuração

**Modelos e material**

- **Models:** energia ligada; k-ω SST.
- **Material:** ar com ρ = 1,153 kg/m³ (ou gás ideal), cp = 1007 J/kg·K, k = 0,0267 W/m·K, μ = 1,88 × 10⁻⁵ Pa·s.

**Zona `nucleo`: Porous Zone, velocidade superficial**

- **Direção 1:** (0; 1; 0), o sentido do escoamento. **Direção 2:** (1; 0; 0).
- **Resistências.** Ajuste Δp = a·v + b·v² aos pontos de perda de carga do núcleo, fornecidos pelo fabricante do radiador para a espessura de 66 mm. Com L = 0,066 m:
  - Resistência viscosa (direção 1): 1/α = a / (μ L).
  - Resistência inercial (direção 1): C2 = 2b / (ρ L).
  - Direções 2 e 3: use 1000 vezes esses valores, porque as aletas canalizam o ar.
- **Exemplo, só para testar o caso** (troque pelos dados reais): pontos de 120 Pa a 3 m/s e 250 Pa a 5 m/s.
  - O ajuste dá a = 25 e b = 5.
  - Daí 1/α = 2,0 × 10⁷ m⁻² e C2 = 131 m⁻¹.
  - Na velocidade de projeto (4,75 m/s) isso dá cerca de 230 Pa.
- **Porosidade:** 0,9. **Material sólido:** alumínio. Modelo térmico de equilíbrio.
- **Source Terms:** energia de 10 904 W ÷ 0,02112 m³ = **516 288 W/m³**. São as perdas do iM-375 na potência máxima (6 490 W no motor e 4 414 W no inversor), que o radiador rejeita (item 35, revisão de 30/11; antes eram 15,6 kW).

**Condições de contorno**

| Zona | Tipo | Valores |
|---|---|---|
| `rad_entrada` | pressure-inlet | pressão total da simulação 1 (0 Pa com o carro parado, pior caso na recarga de 80 kW); 33 °C (306,15 K) |
| `rad_saida_ventiladores` | **opção A:** mass-flow-outlet | 1,752 kg/s, a vazão dos 2 ventiladores no inventário: 5470 m³/h × 1,153 kg/m³ |
| `rad_saida_ventiladores` | **opção B:** exhaust-fan | salto de pressão Δp(v) da curva do SPAL VA18-AP71/LL-59A, com os dois em paralelo (vazão em dobro no mesmo Δp) |
| `rad_parede_*`, `rad_nucleo_paredes` | wall | adiabáticas |

Com a opção A, a simulação diz quanta pressão os ventiladores precisam vencer, para conferir na curva do SPAL. Com a opção B, ela acha o ponto de operação sozinha.

**Solução:** pressure-based coupled; inicialização hybrid; 500 iterações. Resíduos abaixo de 10⁻⁴, e a temperatura média de saída deve estar estável.

### 2.3 Resultados e conferências

| Grandeza | Esperado / como ler |
|---|---|
| Aquecimento do ar | ΔT = 10 904 / (1,752 × 1007) ≈ **6,2 K**. A temperatura média de saída deve ficar perto de 39,2 °C. |
| Velocidade média no núcleo | 1,519 m³/s ÷ 0,32 m² = **4,75 m/s** (na tomada: 6,46 m/s). |
| Uniformidade no núcleo | Uniformity Index da velocidade em `rad_nucleo_frente`. A tomada tem 280 mm de altura e o núcleo, 400 mm: espere faixas de cima e de baixo com pouco ar. Esse é o principal resultado para decidir se vale aumentar a tomada (pendência do CAD). |
| Perda de carga total | Diferença de pressão total média entre `rad_entrada` e `rad_saida_ventiladores`. Compare com a curva dos ventiladores. |

Para comparar o radiador do inventário (10,9 kW com o fluido a 40,0 °C na entrada do iM-375 e ar a 25 °C) com o lado do ar, use o modelo **Heat Exchanger** do Fluent (ungrouped macro, NTU). Ele precisa da vazão e da temperatura do fluido de arrefecimento (19,8 L de etilenoglicol 50 %) e da curva de efetividade do fabricante. É o passo seguinte, depois de a perda de carga estar acertada.

## 3. Placa fria da bateria

São 2 placas de 1250 × 1560 × 6 mm, com 120 canais de 10 × 3 mm e 5 L/min por placa.

**Arranjo considerado** (confirmar no item 34): canais ao longo dos 1250 mm, com passo de 13 mm (nervura de 3 mm) e o canal no meio da espessura. Com esse arranjo, a conta analítica de escoamento laminar dá 143 Pa, o que bate com os 141 Pa do inventário.

Como os 120 canais são iguais, simula-se **uma fatia de um canal**: fluido + alumínio, com simetria nas laterais. Ela tem 13 mm de largura, 6 mm de espessura e 1,25 m de comprimento, com coordenadas próprias: Y ao longo do canal e Z na espessura. Se o arranjo for outro, mude `p`, `w`, `e`, `hc` e `Lc` em `ferramentas/gera_cfd.py` e gere de novo.

### 3.1 Malha

1. Fault-tolerant Meshing. Importe os 7 STL de `simulacoes/fluent/03_placa_fria/` (m, um objeto por arquivo, malha **CAD**).
2. **Identify Regions:**

   | Região | Ponto (X; Y; Z) | Tipo |
   |---|---|---|
   | `canal` | (0; 0,6; 0,003) | **fluid** |
   | `placa` | (0,006; 0,6; 0,0005) | **solid** (dentro da nervura) |

   `canal_paredes` vira a interface acoplada entre as duas regiões.
3. **Tamanhos:** 0,3 mm na seção do canal e 0,5 mm no alumínio.
   - O comprimento é 400 vezes a espessura, então use **Thin Volume Meshing** (prismas empilhados) com tamanho de 2 mm ao longo de Y. Ponha 12 camadas na altura do canal e 4 em cada parede de alumínio. Isso fica em algumas centenas de milhares de células.
   - Se a sua versão não tiver Thin Volume Meshing, reduza `Lc` em `gera_cfd.py` (por exemplo, para 0,25 m) e multiplique a perda de carga por 1250/250. O escoamento se desenvolve em poucos milímetros (Re ≈ 38).

### 3.2 Configuração

**Modelos e materiais**

- **Models:** **laminar** (Re ≈ 38); energia ligada.
- **Fluido:** etilenoglicol a 50 % em água, a cerca de 30 °C: ρ = 1070 kg/m³, cp = 3300 J/kg·K, k = 0,38 W/m·K, μ = 3,0 × 10⁻³ Pa·s. Confira na tabela do fornecedor do fluido para a temperatura de entrada real.
- **Sólido:** aluminum, padrão do Fluent (k = 202,4 W/m·K).

**Condições de contorno**

| Zona | Tipo | Valores |
|---|---|---|
| `canal_entrada` | mass-flow-inlet | 7,43 × 10⁻⁴ kg/s por canal (5 L/min ÷ 120 × 1070 kg/m³); temperatura de entrada = saída do radiador (ex.: 30 °C) |
| `canal_saida` | pressure-outlet | 0 Pa |
| `placa_topo_celulas` | wall com **heat flux** | q″ = Q_placa ÷ 1,95 m². Em **Wall Thickness**, ponha 1,5 mm com um material de k = 2,0 W/m·K (o gap filler Bergquist Gap Pad TGP 2000). |
| `placa_fundo`, `placa_extremidades` | wall | adiabáticas |
| `placa_simetria` | symmetry | — |
| `canal_paredes` | coupled | sai automática da malha |

**Calor na face das células:** Q_placa é o calor gerado pelas células que apoiam numa placa. Tire do inventário térmico (item 34) para o caso crítico, a recarga de 80 kW.

Exemplo só para testar: 2 kW na bateria inteira dão 1 kW por placa → q″ = 513 W/m².

A temperatura que o Fluent mostra no lado de fora da parede de 1,5 mm é a temperatura da base das células.

**Solução:** pressure-based coupled; segunda ordem; 300 a 500 iterações.

### 3.3 Resultados e conferências

| Grandeza | Esperado / como ler |
|---|---|
| Perda de carga no canal | cerca de **141 a 143 Pa** (inventário / conta analítica). O valor não inclui os coletores de entrada e saída. |
| Aquecimento do fluido | ΔT = Q_placa ÷ (0,0892 kg/s × 3300) = 3,4 K por kW de placa |
| Temperatura máxima das células | Máximo em `placa_topo_celulas`, perto da saída. Compare com os **35 °C** a partir dos quais o BMS limita a recarga de 80 kW CC. |
| Temperatura ao longo do canal | Gráfico de linha da temperatura em Y, a meia espessura |

## 4. Para o relatório

Anote, para cada caso:
- Número de células e qualidade mínima.
- Resíduos finais e o gráfico do monitor.
- Os valores das tabelas "Resultados".

Os casos 1 e 2 se ligam pela pressão total na grade. Os casos 2 e 3 se ligam pela temperatura do fluido que sai do radiador e entra nas placas.
