**Definição dos Parâmetros e Variáveis**

* mveículo: Massa total do veículo \[kg\]

* mroda: Massa individual de um conjunto roda/pneu \[kg\]

* n: Número total de rodas do veículo

* nmotor: Número de motores utilizados

* rroda: Raio dinâmico/efetivo de rolamento do pneu \[m\]

* Afrontal: Área frontal do veículo \[m²\]

* Cd: Coeficiente de arrasto aerodinâmico \[adimensional\]

* hcg: Altura do centro de massa em relação ao solo \[m\]

* hcp: Altura do centro de pressão em relação ao solo \[m\]

* bt: Distância do centro de massa ao eixo traseiro \[m\]

* bd: Distância do centro de massa ao eixo dianteiro \[m\]

* L: Entre-eixos do veículo (L \= bt \+ bd) \[m\]

* N: Relação de transmissão \[adimensional\]

* ηtrans: Eficiência mecânica da transmissão \[adimensional\]

* Jroda: Momento de inércia de uma roda/pneu \[kg·m²\]

* Jmotor: Momento de inércia polar do rotor do motor \[kg·m²\]

* g: Aceleração da gravidade \[m/s²\]

* ρ: Densidade do ar \[kg/m³\]

* frr: Coeficiente de resistência ao rolamento \[adimensional\]

* θ: Ângulo de inclinação da pista \[rad\]

* vmax: Velocidade máxima do veículo \[m/s\]

* amax: Aceleração máxima do veículo \[m/s²\]

* μs: Coeficiente de atrito estático pneu-solo \[adimensional\]

**1\. MOTOR ELÉTRICO**

O motor elétrico do motorhome foi selecionado verificando-se a curva real de torque do fabricante frente aos requisitos do veículo definido por projeto: aceleração em reta de 0 a 120 km/h em até 25 s, partida e aceleração em aclive máximo de 0 a 70 km/h em até 30 s, manutenção dessas velocidades em regime contínuo e operação em cruzeiro, respeitando o limite de aderência dos pneus e a corrente máxima do banco de baterias. Toda parte elétrica e simulações de autonomia e velocidade foram calculadas considerando como massa total do veículo 5200 kg, de forma a deixar margem para carregamento do mesmo.

**1.1. Comparativo entre as tecnologias avaliadas**

Para a definição do sistema de tração, foram avaliadas três tipos comerciais de motores elétricos:

* **BLDC (Motor de Corrente Contínua sem Escovas)**: Utiliza comutação eletrônica trapezoidal e ímãs permanentes no rotor. Apresenta boa eficiência (88% a 93%) e controle simples, mas sofre com ondulação de torque (torque ripple) em baixas rotações, menor densidade de potência em aplicações veiculares pesadas e maior ruído eletromagnético frente aos motores senoidais.

* **Motor de Indução Trifásico (Assíncrono — IM)**: Opera sem ímãs permanentes, utilizando rotor em gaiola de esquilo alimentado por inversor vetorial. Destaca-se pela robustez mecânica, ausência de terras-raras e facilidade de enfraquecimento de campo em altas rotações, porém apresenta menor eficiência global (90% a 95%), maior geração de calor no rotor e maior massa e volume instalados para a mesma potência de pico.

* **PMSM (Motor Síncrono de Ímãs Permanentes)**: Emprega estator bobinado senoidal e rotor com ímãs permanentes internos (IPM), como os modelos comerciais SS-250-115, HyPer 12™ e 260W. Oferece a maior densidade de potência e torque, resposta dinâmica imediata, ampla faixa de eficiência máxima (95% a 97%) e menor volume e massa instalados, sendo a arquitetura adotada para o projeto.

  **1.2. Memorial de cálculo e dimensionamento do motor**

O equilíbrio dinâmico longitudinal do veículo estabelece a força de tração (Ftração) necessária nas rodas motrizes a partir das resistências aerodinâmica, de rolamento, de aclive e das inércias rotacionais e translacionais:

(nmotor · Tmotor · N · ηtrans) / rroda \= (1/2) · Cd · Afrontal · ρar · v² \+ frr · Ntraseiro \+ frr · Ndianteiro \+ mveículo · g · sen(θ) \+ ((nrodas · Jroda) / rroda² \+ (Jmotor · N² · ηtrans) / rroda² \+ mveículo) · a

Ftração \= Farrasto \+ Frolamento \+ Faclive \+ Finercial,rodas \+ Finercial,motor \+ Finercial,translacional

As reações normais dinâmicas nos eixos dianteiro (Ndianteiro) e traseiro (Ntraseiro) são determinadas pela transferência longitudinal de carga devido à inclinação da pista, à aceleração e à força de arrasto:

Ndianteiro \= (mveículo · g · \[bt · cos(θ) \- hcg · sen(θ)\] \- mveículo · a · hcg) / L \- (Cd · ρar · Afrontal · v² · hcp) / (2 · L)

Ntraseiro \= (mveículo · g · \[bd · cos(θ) \+ hcg · sen(θ)\] \+ mveículo · a · hcg) / L \+ (Cd · ρar · Afrontal · v² · hcp) / (2 · L)

Em vez de impor um perfil de velocidade e calcular o torque necessário a partir dele, a seleção foi feita verificando-se diretamente a curva real de torque do motor (dados do fabricante) contra os requisitos. Isolando o torque no eixo do motor (Tmotor) na equação de equilíbrio, obtém-se:

Tmotor \= \[(1/2) · Cd · Afrontal · ρar · v² \+ frr · (Ntraseiro \+ Ndianteiro) \+ mveículo · g · sen(θ) \+ ((nrodas · Jroda) / rroda² \+ (Jmotor · N² · ηtrans) / rroda² \+ mveículo) · a\] · (rroda / (N · ηtrans · nmotor))

O fator de segurança adotado (FS \= 1,15) é aplicado às forças resistivas, isto é, ao lado da demanda: as forças de arrasto, rolamento e aclive são multiplicadas por FS, enquanto a curva do motor é usada como fornecida pelo fabricante, sem redução.

Para garantir a condição de não deslizamento nas rodas motrizes traseiras, verifica-se o limite de aderência:

Ftração ≤ Fatrito,máx \= μs · Ntraseiro

A verificação foi feita em duas etapas. Na primeira, em regime permanente (a \= 0 m/s²), a potência exigida no eixo do motor na velocidade-alvo, já com FS, é comparada à potência contínua da curva do motor na rotação correspondente:

Preq \= FS · (Farrasto \+ Frolamento \+ Faclive) · v / (1000 · ηtrans · nmotor)

nrpm \= (v / rroda) · (30 / π) · N

Na segunda etapa, simulou-se a aceleração a partir do repouso com a curva de torque de pico. A potência de pico, porém, não é limitada só pelo motor, mas também pela corrente máxima que o banco de baterias deve fornecer, estimada pelo limite térmico de corrente da fiação (Imáx \= 400 A). Sob essa corrente, a tensão do pack no pior caso, com carga mínima (Vmín \= 573 V), cai pela resistência interna do banco (Rpack \= 191 · 0,00109 / 4 \= 0,0520 Ω), o que define a potência máxima disponível no eixo (Pbat):

Vcarga \= Vmín \- Imáx · Rpack \= 573 \- 400 · 0,0520 \= 552,18 V

Pbat \= Imáx · Vcarga · ηmot+inv / 1000 \= 400 · 552,18 · 0,95 / 1000 \= 209,83 kW

Assim, o torque disponível em cada rotação (Tdisp) é o menor entre a curva de pico interpolada (Tpico) e o torque correspondente a Pbat. A aceleração resulta do saldo entre a força de tração e as resistências com FS, dividido pela massa equivalente (meq), que inclui as inércias das rodas e do rotor:

Tdisp(n) \= mín\[Tpico(n) ; (Pbat · 60000\) / (2π · n)\]

a \= \[Tdisp · N · ηtrans · nmotor / rroda \- FS · (Farrasto \+ Frolamento \+ Faclive)\] / meq

meq \= mveículo \+ (nrodas · Jroda) / rroda² \+ (Jmotor · N² · ηtrans) / rroda² \= 5.393,03 kg

A velocidade é integrada no tempo pelo método de Heun (passo Δt \= 1 s), com a aceleração avaliada no início do passo e na velocidade prevista ao fim dele; o instante em que a velocidade-alvo é atingida é interpolado dentro do último passo:

vi+1 \= mín{valvo ; vi \+ (Δt / 2\) · \[a(vi) \+ a(vi \+ a(vi) · Δt)\]}

Considerando os parâmetros de referência do veículo (mveículo \= 5.200 kg, rroda \= 0,39 m, nrodas \= 4, Jroda \= 4 kg·m², Jmotor \= 0,085 kg·m², bd \= 2,29 m, bt \= 1,71 m, L \= 4,00 m, hcg \= 0,81 m, hcp \= 1,30 m, Cd \= 0,36, Afrontal \= 5,1 m², ρar \= 1,1383 kg/m³, frr \= 0,012, μs \= 0,8, ηtrans \= 0,93, ηmot+inv \= 0,95, nmotor \= 1, relação de transmissão N \= 13 e FS \= 1,15), obtêm-se os seguintes resultados nos três regimes críticos:

* **Aceleração em linha reta (0 a 120 km/h em até 25 s, θ \= 0°):** Na partida, o motor entrega 519 N·m (Ftração \= 16.089 N) e, já no primeiro segundo, 590 N·m (Ftração \= 18.290 N, aceleração de 3,26 m/s²). Com Ntraseiro \= 32.639,06 N, Fatrito,máx \= 0,8 · 32.639,06 \= 26.111,25 N \> 18.290 N, de modo que não há deslizamento. Em t ≈ 4 s (cerca de 45 km/h), a potência no eixo atinge o limite da bateria (209,83 kW) e, a partir daí, o torque disponível cai com a rotação. O veículo atinge 120 km/h em **21,1 s**, dentro do requisito de 25 s. Mantidos os 120 km/h (10.610 rpm), a potência exigida com FS é de 73,09 kW, frente a 151,87 kW disponíveis na curva contínua (aba 28\) nessa rotação.

* **Partida e aceleração em aclive máximo (0 a 70 km/h em até 30 s, θ \= 0,1047 rad ≈ 6°):** Com Faclive \= 5.331,20 N e Frolamento \= 608,79 N (multiplicadas por FS na simulação), a força de tração de 18.290 N resulta em aceleração de 2,12 m/s² logo após a partida. Com Ntraseiro \= 32.361,80 N, Fatrito,máx \= 25.889,44 N \> 18.290 N. A potência atinge o limite da bateria em t ≈ 6 s (cerca de 44 km/h), e o veículo chega a 70 km/h em **14,1 s**, dentro do requisito de 30 s. Em 70 km/h constantes (6.189 rpm), a potência exigida com FS é de 152,32 kW no eixo (160,34 kW elétricos), frente a 182,40 kW disponíveis na curva contínua (aba 28), de modo que a subida pode ser mantida sem usar o regime de pico.

* **Regime de cruzeiro em reta (v \= 90 km/h \= 25 m/s, a \= 0 m/s², θ \= 0°):** Resulta em Farrasto \= 653,10 N, Frolamento \= 612,14 N, força resistiva total de 1.265,24 N (1.455,03 N com FS \= 1,15) e potência mecânica contínua de 34,01 kW (39,11 kW com FS) a 7.958 rpm, bem abaixo dos 178,6 kW contínuos disponíveis nessa rotação.

![][image1]  
**Figura 1** — Simulação da aceleração em reta e em aclive com a curva real do iM-375 limitada pela bateria

A Figura 1 apresenta a velocidade e a potência no eixo ao longo das duas simulações. Ressalta-se que as curvas do fabricante são dadas para 700 V no barramento. Com o pack próximo da tensão mínima (573 V), o enfraquecimento de campo começa em rotação menor e a potência de pico cai aproximadamente na proporção da tensão, para cerca de 340 kW. Esse valor ainda fica bem acima do limite de 209,83 kW imposto pela bateria, que é o que de fato define as acelerações, de modo que os tempos obtidos continuam válidos nessa condição.

**1.3. Especificação final do motor elétrico**

Com base na análise comparativa e na verificação da curva real frente aos requisitos de aceleração, aclive, regime contínuo e corrente da bateria, optou-se pela tecnologia PMSM, utilizando o módulo integrado (motor \+ inversor) Cascadia Motion iM-375, já com o sistema de arrefecimento incluso. O conjunto motopropulsor é composto por 1 módulo acoplado a uma transmissão de relação fixa 13:1 (eficiência de 93%), alimentado pelo banco de alta tensão (573 V a 796,5 V, abaixo do máximo de 850 V do inversor), com a corrente de pico limitada em 400 A pela fiação da bateria. Segundo o datasheet, o iM-375 fornece potência contínua de 175 kW e potência de pico de 400 kW (30 s, 700 V), torque contínuo de 300 N·m, torque de pico de 580 N·m, rotação máxima de 12.000 rpm e eficiência máxima de 95%, com massa de 73 kg (motor e inversor) e dimensões externas de 434 X 363 X 426 mm. As curvas publicadas no site do fabricante, usadas nas simulações, indicam valores um pouco maiores: 590 N·m e cerca de 418 kW de pico, e cerca de 184 kW contínuos. Na aplicação, a potência de pico efetiva fica limitada a 209,83 kW no eixo pela corrente máxima de 400 A, definida pelo limite térmico da fiação.

**1.4. Curvas características de desempenho do motor (Item 4\)**

Para caracterizar o comportamento operacional do motor selecionado em todo o envelope de rotação e carga do motorhome, apresentam-se a seguir suas curvas características de potência máxima, torque versus rotação (RPM), potência versus rotação (RPM) e eficiência:

* **Curva de torque vs. RPM e curva de potência vs. RPM**: Na região de torque constante (até cerca de 6.600 rpm no pico e 3.800 rpm no contínuo), o motor entrega até 590 N·m em regime de pico (356 N·m contínuos), enquanto a potência cresce linearmente com a rotação. A potência máxima de pico, de cerca de 418 kW, ocorre perto de 6.900 rpm, e a contínua, de cerca de 184 kW, entre 6.600 e 6.800 rpm. Acima dessas rotações, até o limite de 12.000 rpm, o inversor opera em enfraquecimento de campo e o torque cai com a rotação, chegando a 239 N·m de pico (300 kW) e 103 N·m contínuos (130 kW) a 12.000 rpm. As figuras mostram também o limite imposto pela bateria (209,83 kW no eixo), que é a potência efetivamente disponível nas acelerações. As curvas foram traçadas com todos os 128 pontos publicados no gráfico interativo do fabricante (iM-375SiC a 700 Vdc, de 0 a 12.000 rpm, a cada 100 rpm acima de 400 rpm), os mesmos usados na aba 28 da planilha.

![][image2]  
**Figura 2** — Curva de torque vs. RPM (regimes contínuo e de pico)

![][image3]  
**Figura 3** — Curva de potência vs. RPM (regimes contínuo e de pico)

* **Curva / mapa de eficiência vs. RPM**: O fabricante informa eficiência máxima de 95% para o conjunto motor-inversor (a 200 N·m e 5.500 rpm), valor adotado em todos os cálculos de consumo. Em cruzeiro a 90 km/h, o motor opera a 7.958 rpm e 40,81 N·m, carga baixa em que a eficiência real tende a ser um pouco menor. A curva de eficiência encontrada e utilizada é do núcleo utilizado no motor (HVH250 BORGWARNER).

![][image4]

**Figura 4** — Curva / mapa de eficiência vs. RPM

**2\. PAINEL FOTOVOLTAICO**

**2.1. Comparação de Tecnologia**

Para escolher inicialmente o tipo de painel fotovoltaico a ser utilizado foram avaliadas as 4 tecnologias que aparecem no top 10 de painéis fotovoltaicos de melhor eficiência, estas são a ABC, HIBC, HJT e TOPCon. Escolhendo painéis de alto desempenho com tamanho compatível ao motorhome, cerca de 500 W, que ocupam grande parte da região do teto disponível para sua alocação, obteve-se a Tabela 1 abaixo.

Tabela 1: Comparação das tecnologias de painéis fotovoltaicos.

| PARÂMETROS | ABC | HIBC | TOPCon | HJT |
| :---: | :---: | :---: | :---: | :---: |
| **Fabricante** | AIKO | LONGi | Trina Solar | Maysun Solar |
| **Modelo** | Neostar 3P54 | EcoLife LR7-54HJD | Vertex S+ G3 | MS520DJT-54H |
| **Potência Nominal \[W\]** | 500 | 510 | 515 | 520 |
| **Eficiência \[%\]** | 25 | 25 | 24,65 | 23,4 |
| **Comprimento \[m\]** | 1,762 | 1,8 | 1,842 | 1,96 |
| **Largura \[m\]** | 1,134 | 1,134 | 1,134 | 1,134 |
| **Área \[m²\]** | 1,998108 | 2,0412 | 2,088828 | 2,22264 |
| **Densidade de Potência por Área \[W/m²\]** | 250,2367239 | 249,8530276 | 246,5497399 | 233,9560163 |
| **Massa \[kg\]** | 20,6 | 23,5 | 21,95 | 27,1 |
| **Densidade de Potência por Massa \[W/kg\]** | 24,27184466 | 21,70212766 | 23,46241458 | 19,18819188 |
| **Degradação 1º Ano \[%\]** | 1 | 1 | 1 | 1 |
| **Degradação Anual \[%/ano\]** | 0,35 | 0,35 | 0,35 | 0,3 |
| **Coeficiente Térmico de Potência \[%/°C\]** | \-0,26 | \-0,24 | \-0,26 | \-0,24 |
| **Link Datasheet** | [https\://www\.energymatters.com.au/wp-content/uploads/2025/07/AIKO-Neostar-3P54\_475W-500W.pdf](https://www.energymatters.com.au/wp-content/uploads/2025/07/AIKO-Neostar-3P54_475W-500W.pdf) | [Datasheet LONGi EcoLife LR7-54HJD](https://short.longi.com/LR7-54HJD) | [Datasheet Trina Vertex S+ G3](https://www-cdn.trinasolar.com/wwwstorage/sites/5/DT-M-0135-AUS-EN-A-Datasheet_Vertex-SGen3_NEG10R.28Z_2026_495-515-PA5-web.pdf) | [Datasheet Maysun MS520DJT-54H](https://www.maysunsolar.com/wp-content/uploads/2025/07/Maysun-Solar-210mm-Bifacial-HJT-108-cells-500-520W-Full-Black-1960mm-%C3%97-1134mm-%C3%97-30mm.pdf) |

Podemos ver pela tabela que o painel com maior densidade de potência por área, principal parâmetro para um motorhome, onde o espaço é limitado, foi a tecnologia ABC seguido da TOPCon, além disso elas também são as melhores na densidade por peso. Em contrapartida a HIBC e HJT têm melhor desempenho quanto ao coeficiente térmico de potência, no entanto esse parâmetro só será relevante para climas que distam muito de 25 °C. A garantia de geração de potência de todas as placas é de 30 anos, porém a HJT tem menor queda anual de geração, chegando nos 30 anos com 90,3 % da eficiência original, em contraste com os 88,85% das outras tecnologias, em números absolutos: ABC e HIBC 22,21%, TOPCon 21,9% e HJT 21,13%, portanto mesmo que sua queda seja menor sua eficiência ainda é a pior das 4\.

Observando esses dados, inicialmente temos como principal escolha a tecnologia TOPCon, depois a ABC, que embora tenha alcançado melhor desempenho geral, ela é uma tecnologia mais cara e recente, de difícil aquisição no país e tem poucos modelos no mercado geral, como essa é uma comparação de tecnologia inicial e não uma escolha de placas, esse é um dos grandes limitantes, a amplitude de modelos, o mesmo vale para a HIBC, que fica como terceira opção, ela é melhor que a TOPCon em alguns parâmetros e pior em outros. A HJT foi inferior em muitos aspectos às outras 3 e portanto ficaria como última opção.

Para avaliar o desempenho real do modelo da placa a ser utilizada, foi criada uma planilha para cada hora do dia com dados da temperatura e da irradiação solar no dia 21 de junho de 2026, obtidos diretamente do [programa POWER da NASA](https://power.larc.nasa.gov/), que disponibiliza dados solares e meteorológicos para facilitar projetos de energia. A tabela se encontra juntamente com os outros cálculos gerais e simulações realizadas. O processo geral de cálculo é descrito abaixo.

**2.2. Módulo adotado e memorial de cálculo do arranjo fotovoltaico**

Os modelos comerciais pré-selecionados foram simulados na planilha horária descrita acima e o módulo que apresentou o melhor desempenho, isto é, a maior geração diária por área disponível no teto, foi o Trina Solar Vertex S+ NEG18R.28 (tecnologia TOPCon, eficiência de 22,9%, 1.961 × 1.134 mm e 23,5 kg), adotado a partir deste ponto em todos os cálculos. Para as abas laterais retráteis, utilizadas com o veículo estacionado, adotou-se um módulo de menor dimensão, Sungi Solar Ecoliving HC 380 (1.555 × 1.134 mm, eficiência de 22,68% e 17,2 kg), compatível com a área de cada aba.

O número de módulos (Nplacas) possíveis de se instalar no motorhome, são, 4 no teto e 2 em cada uma das abas. A área efetiva ativa de conversão (Aef) desconta a moldura, a partir das dimensões efetivas do módulo do teto (Lef \= 1,941 m e Wef \= 1,114 m):

Aef,1 \= Lef · Wef \= 1,941 · 1,114 \= 2,162 m²

Aef,teto \= Nteto · Aef,1 \= 4 · 2,162 \= 8,649 m²

A massa total acrescentada ao conjunto veicular (mFV) resulta do produto entre a quantidade de módulos e a massa unitária de cada placa (mplaca \= 23,5 kg):

mFV,teto \= Nteto · mplaca \= 4 · 23,5 \= 94,0 kg

Da mesma forma, os 4 módulos das abas (dimensões efetivas de 1,535 × 1,114 m) adicionam área efetiva de 4 · 1,710 \= 6,84 m² e massa de 4 · 17,2 \= 68,8 kg ao arranjo.

Para cada intervalo horário t (Δt \= 1 h, das 07:00 às 17:00) no dia 21 de junho de 2026 (condição de céu limpo) na cidade de São Carlos, a irradiação solar global incidente G(t) (em Wh/m², totalizando Hsol \= 4.592,39 Wh/m²/dia) e a eficiência nominal do módulo em condição padrão de ensaio STC (ηnom \= 0,229 no teto e 0,2268 nas abas) definem a geração elétrica nominal unitária (Enom,1) e total (Enom,total):

Enom,1(t) \= G(t) · Aef,1 · ηnom

Enom,total(t) \= Nplacas · Enom,1(t) \= G(t) · Aef,total · ηnom

Integrando-se ao longo do período diurno, obtém-se a geração nominal diária acumulada do arranjo completo (teto e abas):

Enom,dia \= Σ Enom,total(t) (de 07h às 17h) \= 16.220,07 Wh/dia \= 16,22 kWh/dia

**2.3. Modelagem térmica de operação da célula**

Como a eficiência dos módulos fotovoltaicos decai com o aumento da temperatura da célula acima de TSTC \= 25 °C, a temperatura horária de operação da placa (Tplaca(t)) foi determinada por meio do modelo estacionário do PVsyst (Osterwald / PVsyst), validado experimentalmente por Pfeiffer et al. (2026) por meio de medições diretas com termopares embutidos nas células em clima brasileiro:

Tplaca(t) \= Tamb(t) \+ \[α · G(t) · (1 \- ηnom)\] / (Uc \+ Uv · v)

Adotou-se a absortividade óptica α \= 0,90 (para vidros), velocidade do vento nula (v \= 0 m/s, tornando nulo o termo convectivo dependente de Uv) e coeficiente constante de transferência de calor Uc \= 40 W/(m²·K). Conforme demonstrado por Pfeiffer et al. (2026), a calibração direta na célula com Uc \= 40 W/(m²·K) apresentou o menor erro quadrático médio (RMSE \= 2,30 K e viés médio ME \= \-0,14 K) entre os modelos estacionários avaliados no Brasil, superando os modelos de Ross e Faiman para condições de baixa ventilação, como no teto de um motorhome.

Aplicando-se o coeficiente térmico de potência do módulo (γP \= 0,0029 /°C), a geração elétrica real horária (Ereal(t)) e a geração real diária acumulada (Ereal,dia) são calculadas por:

Ereal(t) \= Enom,total(t) · \[1 \- γP · (Tplaca(t) \- 25)\]

Ereal,dia \= Σ Ereal(t) (de 07h às 17h) \= 15.937,78 Wh/dia \= 15,94 kWh/dia

Na arquitetura adotada, os painéis carregam o banco de baixa tensão (48 V) por meio do controlador de carga MPPT (ηMPPT \= 0,99), e esse banco alimenta os eletrodomésticos. Descontando-se o consumo diário estimado dos eletrodomésticos e cargas internas (Eeletro \= 21,91 kWh/dia, já incluídas as perdas do inversor e do conversor de 12 V), determina-se o saldo energético líquido diário no banco de baixa tensão (Esaldo):

Esaldo \= (Ereal,dia / 1000\) · ηMPPT \- Eeletro \= 15,94 · 0,99 \- 21,91 \= \-6,14 kWh/dia

Quando o saldo é positivo, o excedente é transferido ao banco de alta tensão pelo conversor DC/DC pack → banco de baixa (700/48 V) (ηDC/DC \= 0,98); quando é negativo, como neste caso, o déficit é retirado do banco de alta tensão pelo mesmo conversor, de modo que a energia retirada do banco HV é Esaldo / ηDC/DC.

**2.4. Simulação comparativa e resultados obtidos**

A tabela de cálculos gerais em anexo apresenta os resultados horários de irradiação, temperatura da célula e geração líquida diária para o módulo adotado.

O arranjo final é composto por 4 módulos Trina Solar Vertex S+ NEG18R.28 (TOPCon, 510 W e eficiência de 22,9%) no teto, e 4 módulos Sungi Solar Ecoliving HC 380 nas abas laterais, totalizando potência instalada de aproximadamente 3,64 kWp, área efetiva de 15,49 m² e massa total de 162,8 kg. Sob as condições climáticas do dia 21 de junho de 2026 em São Carlos-SP, o sistema atinge temperatura máxima de célula de 35,92 °C, gerando 15,94 kWh/dia reais (15,78 kWh/dia após o MPPT) e resultando em saldo líquido de \-6,14 kWh/dia no banco de baixa tensão, ou seja, a geração solar não supre integralmente o consumo dos eletrodomésticos com o ar-condicionado em uso, sendo o déficit atendido pelo banco de alta tensão via conversor DC/DC.

**2.5. Configuração elétrica do arranjo: ligação em série e em paralelo**

Os módulos do teto (Trina Solar Vertex S+ NEG18R.28) e os das abas (Sungi Solar Ecoliving HC) têm tensões e correntes diferentes. Por isso eles não são ligados na mesma string: o arranjo foi dividido em dois subarranjos, cada um ligado a um dos dois controladores de carga Victron SmartSolar MPPT 250/60 do banco de 48 V. Cada controlador tem um único rastreador MPPT.

Em cada subarranjo, os 4 módulos foram ligados em série, formando uma única string (arranjo 4S1P):

* **MPPT 1 (teto):** 4 módulos Trina em série (Voc \= 40,6 V, Vmp \= 33,7 V, Imp \= 15,14 A e Isc \= 15,93 A por módulo), resultando em Voc \= 4 · 40,6 \= 162,4 V e Vmp \= 4 · 33,7 \= 134,8 V na string.  
* **MPPT 2 (abas):** 4 módulos Sungi em série, 2 em cada aba (Voc \= 35,63 V, Vmp \= 29,44 V, Imp \= 13,59 A e Isc \= 14,36 A por módulo), resultando em Voc \= 4 · 35,63 \= 142,52 V e Vmp \= 4 · 29,44 \= 117,76 V na string.

A ligação em série foi escolhida porque o controlador é um conversor abaixador: ele só inicia a carga quando a tensão dos painéis supera a tensão da bateria em 5 V, e a tensão de operação não pode passar de 245 V (250 V é o máximo absoluto). A série também mantém a corrente baixa. Não foi necessário ligar strings em paralelo, pois a corrente de curto-circuito de uma string fica abaixo do limite de 35 A do controlador.

A verificação considerou temperaturas ambientes de \-10 °C a 45 °C e fator de segurança FS \= 1,25. A temperatura da célula foi estimada com o mesmo modelo da Seção 2.3, com a irradiância horária máxima do dia de referência (Gmáx \= 714,58 W/m²):

Tcél \= Tamb \+ \[α · Gmáx · (1 \- ηnom)\] / Uc \= Tamb \+ \[0,9 · 714,58 · (1 \- 0,229)\] / 40 \= Tamb \+ 12,40 °C

Assim, Tcél,mín \= 2,40 °C e Tcél,máx \= 57,40 °C. A tensão de circuito aberto máxima ocorre na célula mais fria e deve ficar abaixo de 245 V (βVoc \= 0,24 %/°C no Trina e 0,23 %/°C no Sungi):

Voc,máx \= Ns · Voc · \[1 \- βVoc · (Tcél,mín \- 25)\] · FS

Teto: 162,4 · \[1 \+ 0,0024 · 22,60\] · 1,25 \= 171,21 · 1,25 \= 214,01 V ≤ 245 V

Abas: 142,52 · \[1 \+ 0,0023 · 22,60\] · 1,25 \= 149,93 · 1,25 \= 187,41 V ≤ 245 V

A tensão de máxima potência mínima ocorre na célula mais quente e deve superar a tensão máxima do banco mais 5 V (58,38 \+ 5 \= 63,38 V) para o controlador iniciar a carga. Adotou-se para Vmp o coeficiente βVmp \= γP \+ αIsc (0,33 %/°C no Trina e 0,335 %/°C no Sungi), com o fator (2 \- FS) \= 0,75:

Vmp,mín \= Ns · Vmp · \[1 \- βVmp · (Tcél,máx \- 25)\] · (2 \- FS)

Teto: 134,8 · \[1 \- 0,0033 · 32,40\] · 0,75 \= 120,39 · 0,75 \= 90,29 V ≥ 63,38 V

Abas: 117,76 · \[1 \- 0,00335 · 32,40\] · 0,75 \= 104,98 · 0,75 \= 78,74 V ≥ 63,38 V

A corrente de curto-circuito de cada string, com o fator de segurança, e a potência máxima real de cada subarranjo (maior valor horário da simulação, também multiplicada pelo fator de segurança FS \= 1,25) também ficam dentro dos limites do controlador (35 A e 3.440 W em 48 V):

Teto: Isc · FS \= 15,93 · 1,25 \= 19,91 A ≤ 35 A ; P \= 4 · 353,83 · 1,25 \= 1.769,15 W ≤ 3.440 W

Abas: Isc · FS \= 14,36 · 1,25 \= 17,95 A ≤ 35 A ; P \= 4 · 277,13 · 1,25 \= 1.385,65 W ≤ 3.440 W

Portanto, o arranjo fica com duas strings independentes de 4 módulos em série (4S1P), uma no teto e outra nas abas, cada uma ligada a um MPPT 250/60. Como os 4 módulos das abas formam uma única string, ela só gera energia com as duas abas abertas; com o veículo em movimento e as abas recolhidas, apenas o MPPT do teto opera.

**3\. BATERIA**

**3.1. Banco de bateria de alta tensão (HV)**

O banco de baterias de tração do motorhome foi dimensionado para operar na tensão nominal do motor e suprir a potência exigida pelo conjunto em aceleração e aclive, armazenar a energia e atender às restrições volumétricas do chassi.

**3.1.1. Comparativo entre as tecnologias avaliadas**

Para a definição do sistema de armazenamento, foram avaliadas três químicas comerciais de íons de lítio:

* **LFP (Lítio-Ferro-Fosfato):** Baseada em células prismáticas industriais da linha EVE Energy. Destaca-se pela elevada estabilidade química e térmica, alto limiar contra disparo térmico, ausência de níquel e cobalto e longa vida útil (entre 3.500 e 6.000 ciclos até 80% SoH). Em contrapartida, apresenta menor tensão nominal por célula e menor densidade energética gravimétrica e volumétrica que a NCM (160 a 200 Wh/kg e 320 a 420 Wh/L), exigindo maior volume para armazenar a mesma energia.

* **NCM/NCMA (Óxido de Lítio-Níquel-Cobalto-Manganês/Alumínio):** Baseada nas células automotivas tipo pouch da LG Energy Solution. Oferece a maior densidade energética entre as alternativas analisadas (até 670 Wh/L e 300 Wh/kg) e maior tensão nominal por célula, maximizando a capacidade energética (kWh) e a autonomia dentro do compartimento disponível. A adição de alumínio na estrutura NCMA aumenta a estabilidade estrutural frente ao NCM convencional, embora demande gerenciamento térmico ativo mais rigoroso que LFP e LTO.

* **LTO (Titanato de Lítio):** Baseada na linha prismática Toshiba SCiB. Substitui o ânodo de grafite por titanato de lítio, eliminando a formação de dendritos e garantindo altíssima segurança térmica, recarga ultrarrápida, elevadas taxas de descarga contínua e durabilidade superior a 15.000 ciclos. Sua principal desvantagem é a baixa tensão nominal por célula e a reduzida densidade energética (70 a 100 Wh/kg e 170 a 200 Wh/L), resultando em maior número de células e menor autonomia para o mesmo volume.

  **3.1.2. Memorial de cálculo e dimensionamento do banco**

A potência de pico que o banco precisa fornecer é definida pelo limite térmico de corrente da fiação, obtido por simulação térmica (Imáx \= 400 A), que restringe a potência mecânica no eixo do motor a Pbat \= 209,83 kW. Com a eficiência do conjunto motor-inversor (ηmot+inv \= 0,95) e a tensão nominal do barramento de tração (Vbar \= 700 V), a corrente mínima que o banco deve fornecer é:

Imín \= Pbat / (ηmot+inv · Vbar) \= 209.830 / (0,95 · 700\) \= 315,53 A

O número de células conectadas em série (Ns) é obtido pela razão entre a tensão do barramento e a tensão nominal unitária da célula selecionada (Vcél), arredondada para o inteiro mais próximo:

Ns \= Vbar / Vcél \= 700 / 3,67 \= 190,7 → 191 células

O compartimento disponível no veículo possui dimensões de 1.400 × 2.000 × 260 mm e volume bruto Vdisp \= 0,73 m³. Considerando um fator de empacotamento volumétrico ηvol \= 0,75 para estrutura, barramentos, isolamento e sistema de arrefecimento, o volume útil destinado às células é Vútil \= 0,73 · 0,75 \= 0,5475 m³. Como as células do tipo pouch não podem ser distribuídas livremente pelo volume, o número de ramos em paralelo (Np) foi determinado pelo arranjo geométrico das células (354 × 101,65 × 11,44 mm) dentro do compartimento, que comporta no máximo 941 células, arredondando para o valor inferior para não exceder o espaço disponível:

Np \= Ncél,máx / Ns \= 941 / 191 \= 4,93 → 4 ramos

A capacidade energética total armazenada no banco e a energia efetivamente disponível, limitada pela profundidade útil de descarga adotada (DoD \= 90%), são:

Etotal \= (Ns · Np · Vcél · Ccél) / 1000 \= (191 · 4 · 3,67 · 72,6) / 1000 \= 203,56 kWh

Eútil \= Etotal · DoD \= 203,56 · 0,90 \= 183,21 kWh

A corrente máxima de descarga admissível pelo conjunto (Ipack), adotada como limite do pack, é a corrente de descarga unitária da célula a 2C (Icél \= 145,2 A, considerando a bateria quente) multiplicada pelo número de ramos em paralelo:

Ipack \= Icél · Np \= 145,2 · 4 \= 580,8 A

Para verificar o banco, a potência elétrica no pack soma a potência de tração (dividida pela eficiência do motor-inversor) e a entrada do conversor DC/DC que alimenta o banco de baixa tensão (2,24 kW, Seção 3.2.2), e a corrente é avaliada na faixa de tensão do pack (191 · 3,00 \= 573 V a 191 · 4,17 \= 796,5 V), usando no pico a tensão sob a corrente máxima (Vcarga \= 552,18 V, Seção 1.2), em que a parcela de tração corresponde exatamente aos 400 A da fiação:

Ipack,pico \= (Pbat / ηmot+inv \+ PDC/DC,in) / Vpack \= 223,1 kW / 552,18 V \= 404,05 A  (318,29 A em 700,97 V)

Ipack,cont \= (Pcruz / ηmot+inv \+ PDC/DC,in) / Vpack \= 43,4 kW / 573 V \= 75,76 A  (61,93 A em 700,97 V)

Ambas ficam abaixo do limite do pack (580,8 A); no pico, os 404,05 A correspondem a 400 A de tração e 4,05 A do conversor, com taxa de pico por célula de no máximo 1,39C. Como verificação de pior caso para fusíveis e cabos, se o limite de 400 A não fosse imposto e o motor entregasse toda a sua potência de pico de datasheet (400 kW), a corrente chegaria a 766,6 A em 552,18 V, acima do limite do pack, o que confirma a necessidade de manter o limite de 400 A no inversor. Ressalta-se que os 580,8 A são uma estimativa a 2C; o limite real da célula diminui com a temperatura e com o estado de carga.

Para o regime de cruzeiro a 90 km/h (25 m/s), a força resistiva total com fator de segurança (Fcruz \= 1.455,03 N) a eficiência do conjunto motor-inversor (ηmot+inv \= 0,95) e a eficiência da transmissão (ηtrans \= 0,93) resultam no consumo específico de energia drenada do banco:

Cesp \= Fcruz / (3,6 · ηmot+inv · ηtrans) \= 1.455,03 / (3,6 · 0,95 · 0,93) \= 457,47 Wh/km

Com a energia útil do banco e o saldo diário do banco de baixa tensão (Esaldo \= \-6,14 kWh/dia, Seção 2.3), que é retirado do banco de alta tensão pelo conversor DC/DC (ηDC/DC \= 0,98), determinam-se a autonomia do banco (dbat) e a variação diária de autonomia devida ao balanço solar (Δdsolar):

dbat \= (Eútil · 1000\) / Cesp \= (183,21 · 1000\) / 457,47 \= 400,48 km

Δdsolar \= (Esaldo · 1000 / ηDC/DC) / Cesp \= (-6,14 · 1000 / 0,98) / 457,47 \= \-13,69 km/dia

O valor negativo de Δdsolar indica que, com o ar-condicionado em uso, a geração solar diária não cobre o consumo dos eletrodomésticos, de modo que o déficit reduz a autonomia disponível para a tração. Se o saldo fosse positivo, o excedente seria multiplicado por ηDC/DC ao ser transferido ao banco de alta tensão.

**3.1.3. Simulação comparativa entre as químicas e resultados obtidos**

A tabela de cálculos em anexo apresenta os resultados da simulação comparativa para as três tecnologias considerando o mesmo volume útil disponível (0,5475 m³) e os parâmetros de referência avaliados.

Com base na análise comparativa e nos requisitos de autonomia, corrente de pico e integração ao chassi, optou-se pela tecnologia NCMA, utilizando células do fabricante/modelo LG Energy Solution E72B, de formato construtivo pouch. O banco final é composto por 191 células em série e 4 ramos em paralelo (arranjo 191S4P, totalizando 764 células), operando na tensão nominal de 700,97 V (573 V a 796,5 V), corrente máxima de descarga de 580,8 A (2C por célula, bateria quente), capacidade energética total de 203,56 kWh (290,4 Ah) e energia útil de 183,21 kWh (DoD \= 90%). Cada célula possui dimensões de 354 × 101,65 × 11,44 mm e massa de 0,906 kg, resultando em um conjunto montado com dimensões externas aproximadas de 1.400 × 2.000 × 260 mm e massa total de 692,18 kg.

**3.1.4. Estimativa do custo de aquisição e importação do banco de baterias**

Como as células automotivas E72B da LG Energy Solution não possuem preço de comercialização publicamente divulgado, foi adotado como referência o valor de US\$ 82,20/kWh, correspondente ao custo médio de células NCM produzidas na Polônia, conforme a referência indicada na planilha de cotação. Como cada célula armazena 72,6 Ah · 3,67 V \= 0,2664 kWh, o preço por célula e o custo das 764 células (203,56 kWh) são:

Pcélula \= 82,20 · 72,6 · 3,67 / 1000 \= US\$ 21,90   ;   Células \= 764 · 21,90 \= 203,56 · 82,20 \= US\$ 16.732,77

Com o câmbio PTAX de venda de 27/11/2026 (R\$ 5,543/US\$), o valor das células é de R\$ 92.749,75. Por se tratar de importação formal (valor acima de US\$ 3.000, NCM 8507.60.00), somou-se frete internacional de 12% do preço (R\$ 11.129,97), resultando em uma base de R\$ 103.879,72.

Sobre essa base foram aplicados os tributos da importação formal: Imposto de Importação (II) de 25%, IPI de 11,25% (sobre o valor acrescido do II), PIS \+ COFINS de 11,75% e ICMS de 18% por dentro, referente ao estado de São Paulo, além de 3% de despesas aduaneiras (despachante, armazenagem e taxa Siscomex). Dessa forma, os tributos totalizam R\$ 87.857,54 e as despesas aduaneiras R\$ 3.116,39.

PBrasil \= PR\$ · (1 \+ frete) · \[(1 \+ II) · (1 \+ IPI) \+ PIS/COFINS \+ despesas\] / (1 \- ICMS) \= 121,40 · 1,12 · (1,25 · 1,1125 \+ 0,1175 \+ 0,03) / 0,82 \= R\$ 255,04 por célula

Assim, o custo total estimado para aquisição e nacionalização das 764 células é de **R\$ 194.853,65**, equivalente a R\$ 255,04 por célula ou R\$ 957,22/kWh de capacidade nominal instalada. Ressalta-se que esse valor representa uma estimativa orçamentária, uma vez que o preço unitário não corresponde a uma cotação oficial do fabricante e os custos logísticos e tributários dependem das condições efetivas de contratação e importação, especialmente da confirmação do enquadramento fiscal da mercadoria.

Tabela 2: Composição do custo estimado do banco de baterias.

| Composição do custo | Valor estimado |
| :---: | :---: |
| Aquisição das células (US\$ 16.732,77) | R\$ 92.749,75 |
| Frete internacional (12%) | R\$ 11.129,97 |
| Imposto de Importação (25%) | R\$ 25.969,93 |
| IPI (11,25%) | R\$ 14.608,09 |
| PIS \+ COFINS (11,75%) | R\$ 12.205,87 |
| ICMS (18%, por dentro) | R\$ 35.073,65 |
| Despesas aduaneiras (3%) | R\$ 3.116,39 |
| **Custo total estimado** | **R\$ 194.853,65** |

**3.1.5. Sistema de gerenciamento do banco (BMS)**

Para o banco de alta tensão foi escolhido o Orion BMS 2 (Ewert Energy Systems), na configuração mestre \+ remoto: uma unidade principal de 108 células e um módulo remoto de 84 células, com sensor de corrente de efeito Hall de 1.000 A e interface CANdapter. A escolha atende aos seguintes requisitos do pack:

* **Número de células em série:** cada unidade do Orion BMS 2 mede até 180 células em série, e o pack tem 191 grupos em série (cada grupo de 4 células em paralelo é medido por um único canal). Por isso é necessário o módulo remoto: 108 \+ 84 \= 192 canais, o que cobre os 191 grupos com 1 canal livre.  
* **Tensão do pack:** com os módulos remotos, o Orion BMS 2 trabalha em packs de até 800 V, acima da tensão máxima do pack (191 · 4,17 \= 796,5 V). A margem é pequena (0,4%), de modo que a tensão máxima de carga por célula não deve ser ajustada acima de 4,17 V.  
* **Medição e balanceamento:** a faixa de medição de 0,5 V a 5,0 V por célula cobre a faixa de operação da E72B (3,00 V a 4,17 V), com resolução de 0,1 mV, e o balanceamento é passivo, com até 200 mA por célula.  
* **Corrente:** o sensor Hall de 1.000 A cobre a corrente máxima de operação (400 A) e também o pior caso de 766,6 A calculado na Seção 3.1.2.  
* **Segurança e integração:** o BMS detecta falha de isolação entre o pack e o chassi, tem as entradas de medição isoladas da alimentação e do chassi (2,5 kV) e fornece as saídas de habilitação de carga e descarga usadas no comando dos contatores principais e de pré-carga. Os dois barramentos CAN programáveis permitem integrá-lo à rede CAN do veículo (inversor do motor, controlador de recarga e VCU).

  **3.2. Banco de baterias de baixa tensão (LV)**

O banco de baterias de baixa tensão (LV — Low Voltage) do motorhome elétrico solar foi projetado para alimentar de forma autônoma os equipamentos residenciais e sistemas auxiliares do habitáculo (climatização, aquecimento, cocção, refrigeração, iluminação e eletrônicos). Na arquitetura elétrica adotada, os módulos fotovoltaicos carregam diretamente o banco de baixa tensão por meio de controladores de carga MPPT (ηMPPT \= 0,99), e esse banco alimenta os eletrodomésticos através do inversor DC/AC e do conversor DC/DC de 12 V. O excedente de energia solar é transferido do banco de baixa para o banco de alta tensão (HV) por um conversor DC/DC bidirecional pack → banco de baixa (700/48 V) (ηDC/DC \= 0,98); quando a geração não é suficiente, o mesmo conversor opera no sentido inverso, recarregando o banco de baixa a partir do banco de alta tensão. O barramento auxiliar opera em tensão nominal de referência Vbar \= 48 V, reduzindo as correntes de operação e as perdas por efeito Joule frente a sistemas convencionais de 12 V ou 24 V.

**3.2.1. Justificativa para adoção da tecnologia NCMA**

Para o banco auxiliar de baixa tensão, definiu-se a utilização da mesma química e da mesma célula do banco de tração, a NCMA (LG Energy Solution E72B), pelas seguintes razões técnicas e operacionais:

* **Padronização com o banco de alta tensão:** O uso da mesma célula nos dois bancos simplifica a aquisição, a importação, a reposição de peças e a manutenção, além de permitir o mesmo procedimento de montagem, de gerenciamento térmico e de calibração do BMS.

* **Elevada densidade energética:** Por ser instalado no habitáculo, o banco auxiliar disputa espaço com o mobiliário; a NCMA armazena 14,92 kWh em apenas 56 células, com cerca de 23 L e 50,7 kg de células, volume e massa bem menores que os de um banco LFP de mesma energia.

* **Compatibilidade de tensão com os conversores de 48 V:** Com 14 células em série, a tensão do banco varia de 42,0 V (3,00 V por célula) a 58,4 V (4,17 V por célula), faixa contida nas entradas do inversor (38 V a 66 V) e do conversor de 12 V (30 V a 60 V) e na saída do conversor DC/DC pack → banco de baixa (700/48 V) (38 V a 59 V).

* **Alta capacidade de corrente:** Cada célula suporta 145,2 A de descarga (2C), de modo que o banco com 4 ramos fornece até 580,8 A, valor bem acima da corrente máxima exigida pelas cargas (296,51 A).

* **Cuidados adotados:** Como a NCMA tem menor estabilidade térmica que a LFP, o banco opera com BMS dedicado, monitoramento de temperatura por célula e profundidade útil de descarga limitada a DoD \= 80%, o que reduz o estresse das células e prolonga a vida útil em ciclagem diária.

  **3.2.2. Memorial de cálculo e dimensionamento do banco LV**

O dimensionamento parte da lista de equipamentos internos, classificando cada consumidor quanto ao tipo de alimentação (AC via inversor ou DC via conversor de 12 V), potência nominal (Pnom,i, em W), potência de pico na partida (Ppico,i, em W), tempo de utilização diária (tuso,i, em h/dia) e regime de simultaneidade (Tabela 3). Além dos eletrodomésticos, a lista inclui as cargas auxiliares ligadas ao barramento de 12 V: as bombas e os ventiladores do circuito de arrefecimento, a válvula de 3 vias, as bombas auxiliares do motor e da transmissão, os contatores, os BMS, o controle do conversor DC/DC e a direção elétrica. Considerando a eficiência do inversor DC/AC (ηinv \= 0,95) e do conversor DC/DC de 12 V (η12V \= 0,95), a energia líquida diária (Elíq,i, em Wh/dia), a energia real drenada do banco (Ereal,i, em Wh/dia) e o consumo diário total (Ediário, em kWh/dia) são calculados por:

Tabela 3: Cargas consideradas no dimensionamento do banco de baixa tensão.

| Equipamento | Alimentação | Potência nominal (W) | Potência de pico (W) | Uso (h/dia) | Energia real (Wh/dia) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| Chuveiro elétrico | AC | 5.000 | 5.000 | 0,33 | 1.736,8 |
| Ar-condicionado (unidade 1\) | AC | 650 | 650 | 6 | 4.105,3 |
| Ar-condicionado (unidade 2\) | AC | 650 | 650 | 6 | 4.105,3 |
| Fogão | AC | 2.300 | 2.300 | 1 | 2.421,1 |
| Maxx Fan | DC | 30 | 30 | 12 | 378,9 |
| Ventiladores SPAL (1) | DC | 250 | 250 | 8 | 2.105,3 |
| Ventiladores SPAL (2) | DC | 250 | 250 | 8 | 2.105,3 |
| Bomba Pierburg | DC | 180 | 180 | 8 | 1.515,8 |
| Rheinmetall | DC | 54 | 54 | 8 | 454,7 |
| Geladeira 90 L | DC | 56 | 56 | 24 | 1.414,7 |
| Iluminação LED | DC | 40 | 40 | 4 | 168,4 |
| Eletrônicos | DC | 60 | 60 | 8 | 505,3 |
| Válvula de 3 vias | DC | 5 | 5 | 8 | 42,1 |
| Bomba auxiliar de manobras do motor (Stackpole) | DC | 120 | 150 | 0,25 | 31,6 |
| Bomba auxiliar da transmissão (Stackpole) | DC | 120 | 150 | 0,25 | 31,6 |
| Contator LEV200A6NAA (1) | DC | 18 | 18 | 8 | 151,6 |
| Contator LEV200A6NAA (2) | DC | 18 | 18 | 8 | 151,6 |
| BMS Orion BMS 2 | DC | 4 | 4 | 8 | 33,7 |
| Controle do Epic EPC 3k5 | DC | 3 | 3 | 8 | 25,3 |
| BMS JK PB2A16S30P | DC | 1,1 | 1,1 | 8 | 9,3 |
| Direção elétrica | DC | 50 | 50 | 8 | 421,1 |
| **Total** |  |  |  |  | **21.914,5** |

Elíq,i \= Pnom,i · tuso,i

Ereal,i \= Elíq,i / ηinv (para cargas AC)  \|  Ereal,i \= Elíq,i / η12V (para cargas DC)

Ediário \= (∑ Ereal,i) / 1000 \= 21,91 kWh/dia

Para garantir o tempo de autonomia desejado sem receber energia (taut \= 12 h), a energia necessária no banco (Enec) é:

Enec \= Ediário · (taut / 24\) \= 21,91 · (12 / 24\) \= 10,96 kWh

O número de células em série (Ns) foi fixado em 14\. A razão entre a tensão de referência do barramento e a tensão nominal da célula (13,08) serve apenas de ponto de partida; o critério de escolha é a faixa de tensão do banco caber nas entradas e saídas dos conversores de 48 V. Com 13 células, a tensão mínima seria de 39,0 V, apenas 1 V acima do corte de 38 V do inversor, e as correntes seriam maiores; com 15, a tensão máxima chegaria a 62,6 V, acima dos 60 V de entrada do conversor de 12 V e dos 59 V de saída do conversor pack → banco de baixa. Com 14 células, o banco opera de 42,0 V a 58,4 V, dentro de todas essas faixas (Seção 3.2.1):

Ns \= Vbar / Vcél \= 48 / 3,67 \= 13,08 → adotam-se 14 células em série  (Vbanco \= 14 · 3,67 \= 51,38 V)

O número de ramos em paralelo (Np) atende simultaneamente a dois critérios, a energia necessária com a profundidade de descarga adotada (DoD \= 0,80) e a corrente máxima exigida pelos conversores (Ibanco,máx, calculada adiante), e foi arredondado para cima, facilitando também a escolha dos conversores:

Np,E \= (Enec · 1000\) / (Vbanco · Ccél · DoD) \= 10.957,26 / (51,38 · 72,6 · 0,80) \= 3,67

Np,I \= Ibanco,máx / Icél,máx \= 296,51 / 145,2 \= 2,04

Np \= ARRED.PARA.CIMA\[máx(Np,E ; Np,I)\] \= ARRED.PARA.CIMA(3,67) \= 4 ramos

Ntotal \= Ns · Np \= 14 · 4 \= 56 células

A capacidade energética total instalada e a energia efetivamente disponível, considerando a profundidade de descarga, resultam em:

Ebanco \= (Ns · Np · Vcél · Ccél) / 1000 \= (14 · 4 · 3,67 · 72,6) / 1000 \= 14,92 kWh

Eútil,LV \= Ebanco · DoD \= 14,92 · 0,80 \= 11,94 kWh

taut,real \= Eútil,LV / (Ediário / 24\) \= 11,94 / 0,913 \= 13,07 h

Os conversores (Item 9\) foram dimensionados com fator de segurança FSconv \= 1,2 sobre a potência das cargas simultâneas. A corrente de entrada de cada conversor é avaliada na tensão mínima do banco (Vbanco,mín \= 42 V), que é a condição de maior corrente:

Pinv \= (∑ Pnom,AC,sim) · FSconv \= 8.600 · 1,2 \= 10.320 W  →  Iinv,in \= Pinv / (ηinv · Vbanco,mín) \= 10.320 / (0,95 · 42\) \= 258,65 A

P12V \= (∑ Pnom,DC,sim) · FSconv \= 1.259,1 · 1,2 \= 1.510,92 W  →  I12V,in \= 1.510,92 / (0,95 · 42\) \= 37,87 A

Ibanco,máx \= Iinv,in \+ I12V,in \= 258,65 \+ 37,87 \= 296,51 A

O conversor DC/DC entre os bancos deve suprir, ao longo do dia, o consumo médio dos eletrodomésticos e, ao mesmo tempo, recarregar a energia necessária do banco de baixa tensão nas horas restantes (24 \- taut \= 12 h). Assim, sua potência de saída mínima, com o fator de segurança, a potência de entrada e as correntes nos dois lados são:

PDC/DC \= \[(Ediário · 1000\) / 24 \+ (Enec · 1000\) / (24 \- taut)\] · FSconv \= (913,11 \+ 913,11) · 1,2 \= 2.191,45 W

PDC/DC,in \= PDC/DC / ηDC/DC \= 2.191,45 / 0,98 \= 2.236,18 W  →  Iin \= 2.236,18 / 573 \= 3,90 A  ;  Iout \= 2.191,45 / 51,38 \= 42,65 A

**3.2.3. Resultados e especificação final do banco LV**

Com base na seleção tecnológica e no memorial de cálculo desenvolvido, o sistema de armazenamento auxiliar de baixa tensão utiliza células do fabricante/modelo LG Energy Solution E72B (NCMA, formato pouch), com gerenciamento eletrônico via BMS JK PB2A16S30P de 300A (600 A de pico). A corrente máxima calculada para o banco (Ibanco,máx \= 296,51 A, Seção 3.2.2) fica logo abaixo dos 300 A contínuos do BMS e corresponde a um caso extremo: já inclui o fator de segurança de 1,2 dos conversores, todas as cargas simultâneas operando na potência nominal e o banco na tensão mínima (42 V). Sem o fator de segurança, a corrente seria de cerca de 247 A em 42 V e de 202 A na tensão nominal (51,38 V), dentro do limite contínuo. O banco final é configurado com 14 células em série e 4 ramos em paralelo (arranjo 14S4P, totalizando 56 células), operando na tensão nominal de 51,38 V (42,0 V a 58,4 V) e fornecendo capacidade energética total instalada de 14,92 kWh (290,4 Ah), dos quais 11,94 kWh são utilizáveis (DoD \= 80%), suficientes para 13,07 h de consumo médio. Cada célula possui dimensões de 354 x 101,65 x 11,44 mm e massa de 0,906 kg, resultando em um módulo montado com dimensões externas aproximadas de 800 x 240 x 270mm e massa de células de 50,74 kg. O banco é integrado a três inversores senoidais DC/AC Victron Phoenix 48/5000 em paralelo (12.000 W contínuos, 30.000 W de pico, eficiência de 95%), a um conversor DC/DC Daygreen 36 V/48 V para 12 V de 1.800 W, a um conversor DC/DC bidirecional Epic Power EPC 3k5 648i de 3.500 W (4.200 W de pico, entrada de 510 V a 848 V, saída de 38 V a 59 V e eficiência de 98%) entre os bancos, e a dois controladores de carga solar Victron SmartSolar MPPT 250/60 (eficiência de 99%), um para cada tipo de placa, garantindo rastreamento do ponto ótimo de potência.

**4\. FIAÇÃO ELÉTRICA**

A fiação do motorhome foi dividida em três níveis de tensão: o circuito de alta tensão do pack de tração (573 V a 796,5 V), o barramento auxiliar de 48 V do banco de baixa tensão (42,0 V a 58,4 V) e os circuitos de consumo em 12 V e 230 V CA. Os cabos de alta tensão são cabos automotivos próprios para tração elétrica (especificação LV 216-2), e seus dados foram tirados das folhas de dados do fabricante. Os cabos de baixa tensão, com isolação de PVC, foram dimensionados pela corrente máxima de cada circuito, com a capacidade de condução de corrente tomada da NBR 5410 (Tabela 36), adotada como referência embora a norma não se aplique a veículos automotores. O ponto crítico da instalação é o cabo que liga o banco de alta tensão ao inversor do motor, detalhado a seguir.

**4.1. Cabo de alta tensão do banco ao inversor de tração**

O inversor do Cascadia iM-375 é integrado ao motor e recebe apenas corrente contínua, de modo que a ligação ao pack é feita por dois condutores, positivo e negativo; a conversão para corrente trifásica ocorre dentro do próprio módulo. Foi adotado o cabo Coroplast 9-2611 FHLR2GCB2G de 70 mm², blindado, com isolação de borracha de silicone, tensão nominal de 0,6/1,0 kV (1.000 V CC), classe de temperatura T180 (-40 °C a \+180 °C) e diâmetro externo de 18,2 mm. A tensão nominal cobre com folga a tensão máxima do pack (796,5 V), e a blindagem (trança de cobre estanhado e folha de alumínio) contém a interferência eletromagnética gerada pelo chaveamento do inversor.

A corrente de projeto do cabo é o limite Imáx \= 400 A adotado para a fiação de alta tensão, obtido na análise térmica apresentada na aba térmica. É esse limite que restringe a potência de pico no eixo a 209,83 kW (Seção 1.2). Em cruzeiro a 90 km/h, a corrente total do pack é de apenas 75,76 A (Seção 3.1.2), bem abaixo desse valor.

O comprimento de cada condutor foi estimado em 2,9 m, do pack, no piso duplo, até o motor junto ao eixo traseiro, incluindo o desvio lateral, a subida até o motor e a folga na caixa de junção. São 5,8 m de cabo para os dois polos. Com a resistência máxima do condutor a 20 °C informada pelo fabricante (r \= 0,259 mΩ/m), verificam-se a queda de tensão e a perda por efeito Joule no circuito:

Rcabo \= r · L \= 0,259 · 5,8 \= 1,50 mΩ

ΔVpico \= Imáx · Rcabo \= 400 · 0,00150 \= 0,60 V  (0,11% de 552,18 V)

Ppico \= Imáx² · Rcabo \= 400² · 0,00150 \= 240 W

ΔVcont \= 75,76 · 0,00150 \= 0,11 V   e   Pcont \= 75,76² · 0,00150 \= 8,6 W

A queda de tensão é desprezível frente à faixa de entrada do inversor (200 V a 850 V), e a perda de 240 W só ocorre durante as acelerações de pico. O limite de 400 A é imposto pelo controle do inversor; o fusível principal Eaton FWE-500A (500 A, 1.000 V CC) protege o circuito contra curto-circuito, e os contatores principais TE Kilovac LEV200 (500 A, 900 V) suportam a corrente de projeto. Na montagem fixa, o raio de curvatura mínimo do cabo é de 3 vezes o diâmetro externo, cerca de 55 mm.

**4.2. Demais circuitos**

Os demais circuitos foram dimensionados pela corrente máxima de cada equipamento, conforme a Tabela 4; nos cabos de PVC, a capacidade de condução de corrente foi tomada da NBR 5410, e nos cabos de alta tensão, das folhas de dados do fabricante. No barramento de 48 V, cada inversor Victron Phoenix 48/5000 é ligado diretamente ao banco por um par próprio de cabos de 35 mm², seção recomendada pelo fabricante para até 5 m, de modo que a corrente dos três inversores não se soma em um único condutor. Os comprimentos dos cabos de potência foram medidos no CAD do veículo; os dos circuitos de consumo de 12 V e 230 V são estimativas. As quantidades compradas constam da planilha de cotação. Além dos cabos, o circuito de alta tensão inclui o sistema de pré-carga (contator Littelfuse DCNLEV50 e dois resistores de 22 Ω em série, que limitam a corrente inicial a cerca de 18 A enquanto os capacitores do inversor carregam), o fusível e os contatores principais citados na Seção 4.1 e a tomada de recarga CCS2 de 200 A, ligada ao pack pelos contatores de recarga TE Kilovac LEV200 e comandada pelo controlador de recarga Foccci. A corrente do pack é medida por um sensor Hall de 1.000 A ligado ao BMS Orion.

Tabela 4: Resumo da fiação dos demais circuitos.

| Circuito | Cabo | Corrente máxima necessária | Comprimento |
| :---: | :---: | :---: | :---: |
| Inlet CCS2 → contatores de recarga | Coroplast 35 mm² blindado | ≈ 140 A (recarga de 80 kW) | 2 × 3,1 m |
| Caixa de alta tensão → Epic (lado de alta) | Coroplast 4 mm² blindado | ≈ 6 A | 2 × 3,0 m |
| Pré-carga (2 resistores de 22 Ω em série) | Coroplast 4 mm² blindado | 18,1 A (transitória) | 3 m |
| Banco 48 V → Phoenix 48/5000 (3 unid.) | Sil 35 mm² | ≈ 96 A por inversor | 6 × 1,5 m |
| Epic (lado de 48 V) → banco | Sil 16 mm² | ≈ 83 A | 2 × 3,0 m |
| MPPT (2 unid.) → banco | Sil 16 mm² | 60 A por controlador | 4 × 1,5 m |
| Painéis → MPPT | Cabo solar 6 mm² | 19,91 A (Isc) | ≈ 23 m |
| Banco → Daygreen (entrada 48 V) | Corfio 10 mm² | ≈ 45 A | 2 × 1,5 m |
| Daygreen (saída 12 V) → fusíveis 12 V | Sil 35 mm² | até 150 A | ≈ 4 m |
| Cargas de 12 V | Automotivo 1,5 e 2,5 mm² | — | ≈ 130 m (estimativa) |
| Cargas de 230 V CA (tomadas e cooktop) | Sil 2,5 e 4 mm² | — | ≈ 129 m (estimativa) |
| CAN, HVIL e sinais | Cat5e FTP blindado e 0,5 mm² | sinal | ≈ 22 m |

**5\. AUTONOMIA SOLAR DIÁRIA A 40 km/h E 80 km/h (Item 25\)**

A autonomia diária do motorhome utilizando somente a energia solar convertida em eletricidade durante um dia foi determinada para o regime urbano (velocidade média de 40 km/h) e para o regime de estrada (velocidade média de 80 km/h), considerando a condição de céu limpo do dia 21 de junho de 2026 na cidade de São Carlos-SP, pista plana (θ \= 0°), vento nulo e deslocamento em velocidade constante.

**5.1. Estratégia de operação e energia solar disponível**

Adotou-se como estratégia de operação que o veículo permaneça estacionado durante o período diurno, com as abas laterais de painéis fotovoltaicos abertas, e que o deslocamento ocorra no período noturno. Durante o dia, os painéis carregam o banco de baixa tensão por meio do MPPT, esse banco supre os eletrodomésticos e o excedente é transferido ao banco de alta tensão pelo conversor DC/DC pack → banco de baixa (700/48 V). Nessa condição, o ar-condicionado não é utilizado durante a viagem, enquanto os demais eletrodomésticos e cargas internas operam normalmente. Dessa forma, a geração real diária do arranjo completo (teto e abas), calculada na Seção 2.3, é dada por:

Esolar,dia \= Σ Ereal(t) (de 07h às 17h) \= 15.937,78 Wh/dia \= 15,94 kWh/dia

O consumo diário dos eletrodomésticos sem o ar-condicionado (Eeletro,s/AC) é obtido descontando-se, do consumo diário total do banco de baixa tensão (Eeletro, Seção 3.2.2), a parcela referente às unidades de ar-condicionado (EAC), considerando o número de unidades (nAC), a potência nominal unitária (PAC), o tempo de uso diário (tAC) e a eficiência do inversor DC para AC (ηinv):

EAC \= (nAC · PAC · tAC) / ηinv \= (2 · 650 · 6\) / 0,95 \= 8.210,53 Wh/dia

Eeletro,s/AC \= Eeletro \- (EAC / 1000\) \= 21,91 \- 8,21 \= 13,70 kWh/dia

Assim, aplicando a eficiência do MPPT (ηMPPT \= 0,99) à geração solar e a eficiência do conversor DC/DC pack → banco de baixa (700/48 V) (ηDC/DC \= 0,98) ao excedente transferido para o banco de alta tensão, a energia líquida disponível para a tração (Edisp) ao final do dia é:

Edisp \= (Esolar,dia · ηMPPT \- Eeletro,s/AC) · ηDC/DC \= (15,94 · 0,99 \- 13,70) · 0,98 \= 2,03 kWh/dia

**5.2. Memorial de cálculo da autonomia**

Em regime permanente (a \= 0 m/s²) e em pista plana (θ \= 0°), as forças inerciais e de aclive são nulas, de modo que a força de tração nas rodas se iguala à soma das forças resistivas de rolamento e aerodinâmica:

Fres(v) \= Frolamento \+ Farrasto \= frr · mveículo · g \+ (1/2) · Cd · Afrontal · ρar · v²

A potência elétrica drenada do banco de alta tensão (Pelét) é obtida dividindo-se a potência resistiva nas rodas pelas eficiências da transmissão (ηtrans) e do conjunto motor-inversor (ηmot+inv); as perdas do MPPT e do conversor DC/DC já estão contabilizadas em Edisp:

Pelét(v) \= (Fres(v) · v) / (ηtrans · ηmot+inv)

O tempo de rodagem possível com a energia disponível (tsolar) e a autonomia solar diária (dsolar) em cada velocidade resultam em:

tsolar(v) \= (Edisp · 1000\) / Pelét(v)

dsolar(v) \= tsolar(v) · v \= \[(Edisp · 1000\) / Pelét(v)\] · v

em que v é expresso em m/s no cálculo da potência e em km/h no cálculo da autonomia. Considerando os parâmetros de referência do veículo (mveículo \= 5.200 kg, g \= 9,81 m/s², frr \= 0,012, Cd \= 0,36, Afrontal \= 5,1 m², ρar \= 1,1383 kg/m³, ηtrans \= 0,93, ηmot+inv \= 0,95, ηMPPT \= 0,99 e ηDC/DC \= 0,98), a simulação fornece os seguintes resultados nos dois regimes solicitados:

**5.3. Resultados obtidos**

* **Regime urbano (v \= 40 km/h \= 11,11 m/s):** Resulta em Frolamento \= 612,14 N, Farrasto \= 129,01 N e força resistiva total de 741,15 N, exigindo potência elétrica de Pelét \= 9,32 kW do banco de baterias. Com a energia disponível de 2,03 kWh, obtém-se tempo de rodagem de tsolar \= 0,218 h (13,1 min) e autonomia de:

dsolar,urb \= (2,03 · 1000 / 9.321) · 40 \= 8,72 km

* **Regime de estrada (v \= 80 km/h \= 22,22 m/s):** Resulta em Frolamento \= 612,14 N, Farrasto \= 516,03 N e força resistiva total de 1.128,17 N, exigindo potência elétrica de Pelét \= 28,38 kW do banco de baterias. Com a mesma energia disponível, obtém-se tempo de rodagem de tsolar \= 0,072 h (4,3 min) e autonomia de:

dsolar,est \= (2,03 · 1000 / 28.376) · 80 \= 5,73 km

Tabela 5: Resumo da autonomia solar diária nos regimes urbano e de estrada.

| Regime | Velocidade \[km/h\] | Potência elétrica \[kW\] | Tempo de rodagem \[h\] | Autonomia \[km\] |
| :---: | :---: | :---: | :---: | :---: |
| Urbano | 40 | 9,32 | 0,218 | 8,72 |
| Estrada | 80 | 28,38 | 0,072 | 5,73 |

Para avaliar o comportamento da autonomia em toda a faixa de operação do veículo, a simulação foi repetida para velocidades de 0,2 km/h a 120 km/h, com passo de 0,2 km/h, mantendo-se a mesma energia disponível. O resultado é apresentado na Figura 5\.

![][image5]  
Figura 5 — Autonomia solar diária em função da velocidade do veículo

Observa-se que, em baixas velocidades, a força de rolamento é predominante e a autonomia tende ao valor limite em que toda a energia disponível é consumida apenas para vencer a resistência ao rolamento:

dlim \= (Edisp · 3600 · ηtrans · ηmot+inv) / (frr · mveículo · g) \= (2,03 · 3600 · 0,8835) / 612,14 \= 10,56 km

Com o aumento da velocidade, a força de arrasto cresce com o quadrado da velocidade e a potência aerodinâmica com o cubo, reduzindo progressivamente a autonomia. Assim, a autonomia em estrada (5,73 km) é 34,3% inferior à autonomia urbana (8,72 km), e na velocidade máxima de 120 km/h a autonomia cai para 3,65 km.

Ressalta-se que o cálculo considera velocidade constante igual à velocidade média de cada regime. Em um ciclo urbano real, as sucessivas acelerações e paradas tendem a reduzir a autonomia calculada, efeito que pode ser parcialmente compensado pela frenagem regenerativa, não considerado neste projeto.

**6\. DISTÂNCIA PERCORRIDA POR CONSUMO DE ENERGIA ELÉTRICA (Item 26\)**

A eficiência energética do motorhome foi avaliada por meio da distância percorrida por unidade de energia elétrica consumida da bateria de alta tensão, em km/kWh, para o regime urbano (40 km/h) e para o regime de estrada (80 km/h). Assim como no item anterior, considerou-se pista plana (θ \= 0°), vento nulo e deslocamento em velocidade constante. Diferentemente do Item 25, neste item considera-se que o veículo trafega durante o dia com todos os eletrodomésticos em operação, incluindo o ar-condicionado, e que a energia gerada pelos painéis do teto durante o deslocamento é utilizada para abater o consumo desses equipamentos.

**6.1. Memorial de cálculo do consumo específico**

Em regime permanente (a \= 0 m/s²) e em pista plana, a força de tração nas rodas se iguala à soma das forças resistivas de rolamento e aerodinâmica, conforme apresentado na Seção 5.2:

Fres(v) \= frr · mveículo · g \+ (1/2) · Cd · Afrontal · ρar · v²

A energia de tração já se encontra armazenada no banco de alta tensão. Assim, a potência elétrica de tração drenada da bateria (Pbat) considera apenas as eficiências da transmissão (ηtrans) e do conjunto motor-inversor (ηmot+inv):

Pbat(v) \= (Fres(v) · v) / (ηtrans · ηmot+inv)

O consumo dos eletrodomésticos, incluindo as duas unidades de ar-condicionado, foi representado por uma potência auxiliar média (Paux) obtida a partir do consumo diário total do banco de baixa tensão (Eeletro, Seção 3.2.2) distribuído ao longo das 24 horas do dia:

Paux \= (Eeletro · 1000\) / 24 \= (21,91 · 1000\) / 24 \= 913,11 W

Com o veículo em movimento, as abas laterais permanecem recolhidas e somente os módulos do teto geram energia. A geração diária do teto em operação (Esolar,teto \= 8,94 kWh/dia), distribuída no período de insolação (tsol \= 11 h, das 07h às 17h) e corrigida pela eficiência do MPPT (ηMPPT \= 0,99), fornece a potência solar média entregue ao banco de baixa tensão durante o deslocamento (Psolar):

Psolar \= (Esolar,teto · 1000 · ηMPPT) / tsol \= (8,94 · 1000 · 0,99) / 11 \= 804,38 W

A energia solar captada é utilizada prioritariamente para suprir os eletrodomésticos. Como a geração não é suficiente para atendê-los integralmente, a parcela restante é retirada da bateria de alta tensão através do conversor DC/DC pack → banco de baixa (700/48 V) (ηDC/DC \= 0,98), somando-se à potência de tração. Separam-se dois períodos: com sol (até 11 h de rodagem) e após o sol (depois das 11 h), quando toda a potência auxiliar passa a vir do banco de alta tensão:

Paux,HV,sol \= máx(0 ; Paux \- Psolar) / ηDC/DC \= (913,11 \- 804,38) / 0,98 \= 110,94 W

Paux,HV,após \= Paux / ηDC/DC \= 913,11 / 0,98 \= 931,74 W

Ptotal,sol(v) \= Pbat(v) \+ Paux,HV,sol   ;   Ptotal,após(v) \= Pbat(v) \+ Paux,HV,após

A distância percorrida por unidade de energia consumida da bateria (Desp, em km/kWh) e o consumo específico equivalente (Cesp, em Wh/km) são obtidos pela razão entre a velocidade do veículo (em km/h) e a potência elétrica total drenada (em W):

Desp(v) \= (v · 1000\) / Ptotal(v)

Cesp(v) \= Ptotal(v) / v \= 1000 / Desp(v)

em que v é expresso em m/s no cálculo da potência e em km/h no cálculo de Desp e Cesp. Considerando os parâmetros de referência do veículo (mveículo \= 5.200 kg, g \= 9,81 m/s², frr \= 0,012, Cd \= 0,36, Afrontal \= 5,1 m², ρar \= 1,1383 kg/m³, ηtrans \= 0,93, ηmot+inv \= 0,95, ηMPPT \= 0,99 e ηDC/DC \= 0,98), obtêm-se os resultados apresentados a seguir.

**6.2. Resultados obtidos**

* **Regime urbano (v \= 40 km/h \= 11,11 m/s):** Resulta em Frolamento \= 612,14 N, Farrasto \= 129,01 N e força resistiva total de 741,15 N, exigindo potência elétrica de tração de Pbat \= 9,32 kW. Com sol, a potência total drenada da bateria é Ptotal,sol \= 9,43 kW (Desp \= 4,24 km/kWh); após o sol, Ptotal,após \= 10,25 kW (Desp \= 3,90 km/kWh):

Desp,urb,sol \= (40 · 1000\) / 9.432 \= 4,24 km/kWh   ;   

Desp,urb,após \= (40 · 1000\) / 10.253 \= 3,90 km/kWh

* **Regime de estrada (v \= 80 km/h \= 22,22 m/s):** Resulta em Frolamento \= 612,14 N, Farrasto \= 516,03 N e força resistiva total de 1.128,17 N, exigindo potência elétrica de tração de Pbat \= 28,38 kW. Com sol, Ptotal,sol \= 28,49 kW (Desp \= 2,81 km/kWh); após o sol, Ptotal,após \= 29,31 kW (Desp \= 2,73 km/kWh):

Desp,est,sol \= (80 · 1000\) / 28.487 \= 2,81 km/kWh   ;   

Desp,est,após \= (80 · 1000\) / 29.308 \= 2,73 km/kWh

Tabela 6: Distância percorrida por consumo de energia elétrica da bateria (com ar-condicionado e geração solar).

| Regime | Velocidade \[km/h\] | Potência total com sol \[kW\] | Potência total após o sol \[kW\] | Distância por consumo com sol \[km/kWh\] | Distância por consumo após o sol \[km/kWh\] |
| :---: | :---: | :---: | :---: | :---: | :---: |
| Urbano | 40 | 9,43 | 10,25 | 4,24 | 3,90 |
| Estrada | 80 | 28,49 | 29,31 | 2,81 | 2,73 |

Observa-se que, ao dobrar a velocidade de 40 km/h para 80 km/h, a distância percorrida por kWh é reduzida em cerca de 34%, enquanto a potência elétrica de tração aumenta aproximadamente 3,04 vezes. Esse comportamento decorre do crescimento da força de arrasto com o quadrado da velocidade: enquanto a força de rolamento permanece constante (612,14 N), a parcela aerodinâmica passa de 17,4% da força resistiva total a 40 km/h para 45,7% a 80 km/h. Com sol, a geração do teto supre cerca de 88,1% do consumo médio dos eletrodomésticos, e a parcela retirada da bateria (110,94 W) representa no máximo 1,2% da potência total; após o sol, a potência auxiliar sobe para 931,74 W, reduzindo a distância por kWh em 8,0% no regime urbano e em 2,8% no de estrada.

**6.3. Consumo médio rodando até esgotar a bateria**

Para obter o consumo médio ao longo de todo o tempo de rodagem, considerou-se o veículo partindo com o banco de alta tensão carregado e rodando até consumir toda a energia útil (Eútil \= 183,21 kWh, Seção 3.1.2). Enquanto houver sol (até tsol \= 11 h), a potência drenada é Ptotal,sol; depois desse período, passa a ser Ptotal,após. O tempo de rodagem (trod) é:

trod \= Eútil / Ptotal,sol(v)   (se Eútil / Ptotal,sol ≤ 11 h)

trod \= 11 \+ \[Eútil \- Ptotal,sol(v) · 11\] / Ptotal,após(v)   (caso contrário)

A distância total (dbat), a distância média por consumo (Desp,méd) e o consumo médio (Cesp,méd) ao longo de toda a rodagem resultam em:

dbat \= trod · v   ;   Desp,méd \= dbat / Eútil   ;   Cesp,méd \= (Eútil · 1000\) / dbat

trod,urb \= 11 \+ (183,21 \- 9,432 · 11\) / 10,253 \= 18,75 h  →  dbat,urb \= 18,75 · 40 \= 750,0 km

trod,est \= 183,21 / 28,487 \= 6,43 h  →  dbat,est \= 6,43 · 80 \= 514,5 km

Tabela 7: Consumo médio rodando até esgotar a energia útil do banco de alta tensão.

| Regime | Tempo de rodagem \[h\] | Distância \[km\] | Distância média por consumo \[km/kWh\] | Consumo médio \[Wh/km\] | Solar / eletrodomésticos \[kWh\] |
| :---: | :---: | :---: | :---: | :---: | :---: |
| Urbano (40 km/h) | 18,75 | 750,0 | 4,09 | 244,3 | 8,85 / 17,12 |
| Estrada (80 km/h) | 6,43 | 514,5 | 2,81 | 356,1 | 5,17 / 5,87 |

No regime urbano, o tempo de rodagem supera as 11 horas de insolação: são captados 8,85 kWh de energia solar, enquanto os eletrodomésticos consomem 17,12 kWh ao longo das 18,75 h de viagem, dos quais 8,44 kWh são retirados do banco de alta tensão (já incluídas as perdas do DC/DC). O consumo médio da viagem completa fica em 4,09 km/kWh (244,3 Wh/km), entre os valores com sol e após o sol. No regime de estrada, todo o deslocamento ocorre dentro do período de insolação, com 5,17 kWh captados pelo teto frente a 5,87 kWh consumidos pelos eletrodomésticos (0,71 kWh retirados do banco HV), de modo que o consumo médio coincide com o valor com sol, 2,81 km/kWh (356,1 Wh/km).

Ressalta-se que os valores obtidos correspondem ao deslocamento em pista plana e velocidade constante, sem considerar acelerações, paradas ou aclives, e que a potência dos eletrodomésticos foi representada pelo seu valor médio diário, representando, portanto, o limite superior de eficiência do veículo em cada regime.

**7\. AUTONOMIA MÁXIMA DIÁRIA (Item 27\)**

A autonomia máxima diária do motorhome foi determinada em pista plana (θ \= 0°) e sem vento, considerando que o veículo parte com o banco de baterias de alta tensão totalmente carregado e encerra o dia com 30% de sua carga máxima. Para representar de forma realista a velocidade ao longo do trajeto e a potência instantânea exigida do motor, foi elaborado um ciclo de condução misto (urbano e rodoviário) com duração de 1 hora, repetido sucessivamente até que toda a energia útil diária seja consumida. Assim como no Item 26, considera-se o funcionamento de todos os eletrodomésticos durante a viagem, incluindo o ar-condicionado, com a geração solar do teto abatendo o seu consumo.

**7.1. Ciclo de condução adotado**

O ciclo é composto por trechos urbanos com paradas em semáforos, uma via arterial de acesso, um longo trecho de rodovia em velocidade de cruzeiro e o retorno ao meio urbano até a parada final. No trecho de rodovia, a velocidade alvo oscila senoidalmente em torno do valor de cruzeiro, representando as variações naturais de tráfego. A sequência de fases é apresentada na Tabela 8\.

Tabela 8: Fases do ciclo de condução de 1 hora.

| Fase | Intervalo de tempo \[s\] | Velocidade alvo \[km/h\] |
| :---: | :---: | :---: |
| Parado inicial | 0 – 30 | 0 |
| Urbano leve | 30 – 150 | 40 |
| Semáforo 1 | 150 – 180 | 0 |
| Urbano avenida | 180 – 360 | 50 |
| Semáforo 2 | 360 – 390 | 0 |
| Via arterial | 390 – 600 | 60 |
| Rodovia (cruzeiro) | 600 – 2880 | 85 ± 3 (período de 120 s) |
| Saída da rodovia | 2880 – 3180 | 60 |
| Semáforo 3 | 3180 – 3210 | 0 |
| Urbano destino | 3210 – 3450 | 40 |
| Semáforo 4 | 3450 – 3480 | 0 |
| Bairro / manobra | 3480 – 3570 | 30 |
| Parada final | 3570 – 3600 | 0 |

A velocidade real do veículo segue a velocidade alvo respeitando os limites de aceleração (amáx \= 0,9 m/s²) e de desaceleração (amín \= \-1,1 m/s²) adotados para conforto dos passageiros, sendo atualizada a cada passo de tempo Δt \= 5 s:

vi \= vi-1 \+ máx\[amín · Δt ; mín(amáx · Δt ; valvo,i \- vi-1)\]

ai \= (vi \- vi-1) / Δt

**7.2. Memorial de cálculo**

Em cada passo de tempo, a força total nas rodas (Froda) considera a resistência ao rolamento, o arrasto aerodinâmico avaliado na velocidade média do intervalo e a força inercial associada à massa equivalente do veículo (meq), que incorpora as inércias rotacionais das rodas e do rotor do motor refletidas na roda:

meq \= mveículo \+ (nrodas · Jroda) / rroda² \+ (nmotor · Jmotor · N² · ηtrans) / rroda² \= 5.393,03 kg

Froda,i \= frr · mveículo · g \+ (1/2) · ρar · Cd · Afrontal · \[(vi² \+ vi-1²) / 2\] \+ meq · ai

A potência mecânica no eixo do motor (Pmec) e a potência elétrica instantânea de tração drenada da bateria (Pelét) são obtidas por:

Pmec,i \= máx\[0 ; Froda,i · (vi \+ vi-1) / (2 · ηtrans)\]

Pelét,i \= Pmec,i / ηmot+inv

em que a função máximo anula a potência nos trechos de desaceleração, uma vez que a frenagem regenerativa não foi considerada. A distância percorrida (d) e a energia de tração consumida (E) ao longo do ciclo são acumuladas por integração numérica:

di \= di-1 \+ \[(vi \+ vi-1) / 2\] · Δt

Ei \= Ei-1 \+ Pelét,i · Δt

O consumo dos eletrodomésticos e a geração solar durante o deslocamento são tratados da mesma forma que no Item 26 (Seção 6.1): a potência auxiliar média (Paux \= 913,11 W) é abatida pela potência solar entregue pelo MPPT (Psolar \= 804,38 W), e o déficit é retirado da bateria de alta tensão através do conversor DC/DC (ηDC/DC \= 0,98). Como o tempo de condução resulta inferior às 11 horas de insolação, a geração solar está disponível durante toda a viagem, e a energia auxiliar retirada da bateria em cada ciclo de 1 hora é:

Eaux,HV \= \[(Paux \- Psolar) / ηDC/DC\] · 1 h \= \[(913,11 \- 804,38) / 0,98\] · 1 \= 110,94 Wh/ciclo

A energia útil disponível no dia (Eútil), limitada pela carga mínima de 30% ao final do dia, o tempo de condução calculado a partir da energia consumida por ciclo e a autonomia máxima diária (dmáx) resultam em:

Eútil \= Etotal · (1 \- SoCfinal) \= 203,56 · (1 \- 0,30) \= 142,49 kWh

tcond \= Eútil / (Eciclo \+ Eaux,HV) \= 142,49 / (25,085 \+ 0,111) \= 5,66 h

dmáx \= tcond · dciclo \= 5,655 · 69,50 \= 393,0 km

Considerando os parâmetros de referência do veículo (mveículo \= 5.200 kg, rroda \= 0,39 m, nrodas \= 4, Jroda \= 4 kg·m², Jmotor \= 0,085 kg·m², N \= 13, frr \= 0,012, Cd \= 0,36, Afrontal \= 5,1 m², ρar \= 1,1383 kg/m³, ηtrans \= 0,93 e ηmot+inv \= 0,95) e a capacidade total do banco de alta tensão (Etotal \= 203,56 kWh), obtêm-se os resultados apresentados a seguir.

**7.3. Velocidade ao longo do trajeto e potência instantânea do motor**

A Figura 6 apresenta a velocidade do veículo ao longo do ciclo de condução, e a Figura 7 apresenta a potência mecânica e elétrica instantânea exigida do motor.

![][image6]  
Figura 6 — Velocidade do veículo ao longo do ciclo de condução

![][image7]  
Figura 7 — Potência mecânica e potência elétrica instantânea do motor ao longo do ciclo

* **Trechos urbanos (30 a 50 km/h):** As maiores demandas de potência ocorrem nas arrancadas após os semáforos, atingindo até 71,35 kW durante a aceleração, enquanto em velocidade constante a potência elétrica se reduz para 6,46 kW (bairro, 30 km/h) a 17,02 kW (via arterial, 60 km/h). Nas paradas, a potência de tração é nula.

* **Via arterial e entrada na rodovia:** O pico de potência elétrica do ciclo ocorre em t \= 600 s, durante a aceleração de 60 km/h para 76,2 km/h na entrada da rodovia, atingindo Pelét,pico \= 125,15 kW (Pmec \= 118,89 kW), valor inferior à potência contínua do motor nessa rotação (cerca de 184 kW a 6.740 rpm) e ao limite da bateria (209,83 kW).

* **Rodovia em cruzeiro (85 ± 3 km/h):** Trecho de maior duração e maior consumo energético do ciclo, com potência elétrica oscilando entre 25,38 kW e 38,65 kW em função da variação senoidal da velocidade.

Os principais resultados do ciclo e a autonomia máxima diária são resumidos na Tabela 9\.

Tabela 9: Resumo do ciclo de condução e autonomia máxima diária.

| Grandeza | Valor |
| :---: | :---: |
| Distância percorrida no ciclo de 1 h \[km\] | 69,50 |
| Energia de tração consumida no ciclo de 1 h \[kWh\] | 25,09 |
| Energia auxiliar retirada da bateria no ciclo de 1 h \[kWh\] | 0,111 |
| Consumo médio total \[Wh/km\] | 362,6 |
| Eficiência energética média \[km/kWh\] | 2,76 |
| Potência elétrica média de tração \[kW\] | 25,05 |
| Potência elétrica de pico \[kW\] | 125,15 |
| Energia útil diária (100% → 30%) \[kWh\] | 142,49 |
| Energia solar captada durante a viagem \[kWh\] | 4,55 |
| Consumo dos eletrodomésticos durante a viagem \[kWh\] | 5,16 |
| Tempo de condução diário \[h\] | 5,66 |
| Autonomia máxima diária \[km\] | 393,0 |

Dessa forma, partindo com o banco de baterias totalmente carregado e encerrando o dia com 30% da carga máxima (61,07 kWh), o motorhome percorre aproximadamente 393,0 km em 5,66 horas de condução no ciclo misto adotado. Durante a viagem, os painéis do teto captam 4,55 kWh, suprindo a maior parte dos 5,16 kWh consumidos pelos eletrodomésticos, de modo que o ar-condicionado e as demais cargas reduzem a autonomia em apenas cerca de 1,7 km em relação ao caso sem consumo auxiliar (394,8 km). Ressalta-se que todas as simulações deste item foram feitas em pista plana e sem vento, e que o cálculo desconsidera a frenagem regenerativa.

**8\. VELOCIDADE MÁXIMA E ACELERAÇÃO DE 0 A 100 km/h (Item 28\)**

A velocidade máxima do veículo e o tempo de aceleração de 0 a 100 km/h foram determinados em pista plana (θ \= 0°) e sem vento, a partir das curvas reais de torque e potência do motor selecionado (Seção 1.4), avaliadas tanto no regime de pico quanto no regime contínuo.

**8.1. Memorial de cálculo da velocidade máxima**

A velocidade máxima do veículo é limitada por dois fatores. O primeiro é a rotação máxima do motor (nmáx), que, por meio da relação de transmissão (N) e do raio dinâmico da roda (rroda), impõe um limite cinemático à velocidade:

vlim,rpm \= (nmáx · 2π · rroda) / (60 · N) \= (12.000 · 2π · 0,39) / (60 · 13\) \= 37,70 m/s \= 135,72 km/h

O segundo fator é a potência disponível nas rodas, sendo a velocidade limite por potência (vlim,pot) aquela em que a força de tração se iguala à força resistiva total:

(Pmáx · ηtrans · nmotor) / v \= frr · mveículo · g \+ (1/2) · ρar · Cd · Afrontal · v²

Considerando a potência máxima no eixo limitada pela corrente da bateria (Pcorte \= 209,83 kW, Seção 1.2), obtém-se vlim,pot \= 193,5 km/h. A velocidade máxima real do veículo corresponde ao menor dos dois limites:

vmáx \= mín(vlim,rpm ; vlim,pot) \= mín(135,72 ; 193,5) \= 135,72 km/h

**8.2. Memorial de cálculo da aceleração de 0 a 100 km/h**

A aceleração do veículo foi simulada em incrementos de velocidade Δv \= 1 km/h. Diferentemente da verificação da Seção 1.2, aqui não se aplica fator de segurança, pois o objetivo é estimar o desempenho esperado do motor já selecionado. Para cada velocidade, a rotação do motor (n) é obtida pela relação cinemática da transmissão, e o torque e a potência disponíveis são interpolados nas curvas reais do motor:

n \= (v · N · 60\) / (2π · rroda)

A força de tração nas rodas é limitada pelo torque disponível do motor, pela potência máxima de corte e pela aderência dos pneus traseiros (Fader), sendo esta última calculada considerando a transferência longitudinal de carga para o eixo traseiro durante a aceleração:

Ftração(v) \= mín\[Fader ; (Tmotor(n) · N · ηtrans · nmotor) / rroda ; (Pcorte · ηtrans · nmotor) / v\]

Fader \= \[μs · mveículo · g · (bd / L)\] / \[1 \- μs · (mveículo / meq) · (hcg / L)\] \= 27.688,48 N

A aceleração em cada velocidade e o tempo necessário para cada incremento são obtidos por:

a(v) \= \[Ftração(v) \- Fres(v)\] / meq

Δti \= Δv / \[(ai \+ ai-1) / 2\]

t0-100 \= Σ Δti (de 0 a 100 km/h)

**8.3. Resultados obtidos**

* **Velocidade máxima:** O limite por rotação do motor (135,72 km/h) é inferior ao limite por potência (193,5 km/h), de modo que a velocidade máxima do veículo é de vmáx \= 135,72 km/h, limitada pela rotação máxima do motor (12.000 rpm) associada à relação de transmissão. Nessa condição, a força resistiva total é de 2.097,3 N e a potência demandada de 79,1 kW.

* **Aceleração em regime de pico:** Na arrancada, a força de tração máxima é de 18.290 N, limitada pelo torque de pico do motor (590 N·m) e bem abaixo do limite de aderência (27.688,48 N), resultando em aceleração máxima de 3,28 m/s². A partir de cerca de 39 km/h, a tração passa a ser limitada pelos 209,83 kW da bateria. O veículo atinge 100 km/h em t0-100 \= 13,60 s, com aceleração média de 2,04 m/s².

* **Aceleração em regime contínuo:** Utilizando a curva de torque contínuo, a força de tração na arrancada é de 11.036 N (aceleração máxima de 1,93 m/s²), e o veículo atinge 100 km/h em t0-100 \= 18,44 s, com aceleração média de 1,51 m/s².

A 100 km/h, o motor opera a 8.842 rpm, com força resistiva total de 1.418,44 N e potência demandada de 42,37 kW. Os resultados são resumidos na Tabela 10 e a curva de velocidade em função do tempo é apresentada na Figura 8\.

Tabela 10: Resumo do desempenho de velocidade máxima e aceleração.

| Grandeza | Regime de pico | Regime contínuo |
| :---: | :---: | :---: |
| Velocidade máxima \[km/h\] | 135,72 | 135,72 |
| Fator limitante | Rotação máxima | Rotação máxima |
| Tempo de 0 a 100 km/h \[s\] | 13,60 | 18,44 |
| Tração máxima na arrancada \[N\] | 18.290 | 11.036 |
| Aceleração máxima \[m/s²\] | 3,28 | 1,93 |
| Aceleração média de 0 a 100 km/h \[m/s²\] | 2,04 | 1,51 |
| Aderência na arrancada | OK | OK |

![][image8]  
Figura 8 — Velocidade em função do tempo na aceleração de 0 a 100 km/h

**9\. VELOCIDADE ÓTIMA PARA A VIAGEM DE BELÉM/PA A CHUÍ/RS (Item 29\)**

Foi determinada a velocidade ótima para percorrer os 7.000 km da viagem pelo litoral do Brasil, de Belém/PA a Chuí/RS, no menor tempo possível, utilizando somente a carga inicial da bateria e a energia solar, com no máximo 8 horas de viagem por dia. Considerou-se pista plana, vento nulo e velocidade constante durante os períodos de condução.

**9.1. Premissas adotadas**

Seguindo a estratégia de operação definida na Seção 5.1, nos períodos em que o veículo está parado as abas laterais ficam abertas, e os equipamentos auxiliares operam normalmente, com exceção do ar-condicionado. O saldo solar líquido diário entregue ao banco de alta tensão (Slíq) é o mesmo valor de Edisp calculado no Item 25: considera a geração real do arranjo completo, a eficiência do MPPT, o consumo dos eletrodomésticos e a eficiência do conversor DC/DC pack → banco de baixa (700/48 V):

Slíq \= (Esolar,dia · ηMPPT \- Eeletro,s/AC) · ηDC/DC \= (15,94 · 0,99 \- 13,70) · 0,98 \= 2,03 kWh/dia

A viagem inicia com o banco de alta tensão totalmente carregado (Etotal \= 203,56 kWh), e a energia remanescente não pode ser inferior à energia mínima permitida pela profundidade útil de descarga:

Emín \= Etotal · (1 \- DoD) \= 203,56 · (1 \- 0,90) \= 20,36 kWh

Para cada velocidade de cruzeiro avaliada (de 0,1 km/h a 90 km/h, com passo de 0,1 km/h), a potência elétrica de tração drenada da bateria é:

Pelét(v) \= \[frr · mveículo · g \+ (1/2) · ρar · Cd · Afrontal · v²\] · v / (ηtrans · ηmot+inv)

Foram simuladas três estratégias de operação, descritas a seguir.

**9.2. Estratégia 1: carga inicial e energia solar, rodando todos os dias**

Nesta estratégia, o veículo roda 8 horas por dia em velocidade constante, utilizando a carga inicial da bateria e o saldo solar acumulado a cada dia. O tempo total de condução, o número de dias de viagem e a energia consumida no percurso são:

tcond(v) \= 7000 / v   ;   Ndias(v) \= tcond(v) / 8   ;   Econs(v) \= Pelét(v) · tcond(v)

A energia solar total acumulada ao longo da viagem e a energia final da bateria no destino são dadas por:

Esolar,total(v) \= Ndias(v) · Slíq

Efinal(v) \= mín\[Etotal ; Etotal \+ Esolar,total(v) \- Econs(v)\]

Como o tempo de viagem diminui com o aumento da velocidade, a velocidade ótima (vót) corresponde à maior velocidade para a qual a energia final no destino ainda atende ao limite mínimo da bateria:

vót \= máx { v \| Efinal(v) ≥ Emín }

A simulação resulta em velocidade ótima de vót \= 1,5 km/h, com tempo total de condução de 4.666,7 h, correspondente a 583,3 dias de viagem com 8 horas diárias de condução (12 km/dia). Nessa condição, a energia consumida no percurso é de 1.347,63 kWh, a energia solar acumulada é de 1.185,87 kWh e a bateria chega ao Chuí/RS com 41,80 kWh. Já em 1,6 km/h a energia final cairia para −32,37 kWh, abaixo do mínimo. A velocidade em que o consumo diário se iguala ao saldo solar (velocidade de equilíbrio) é de 1,3 km/h.

Observa-se que somente a resistência ao rolamento exige cerca de 1.347,2 kWh da bateria para percorrer os 7.000 km, valor muito superior à energia útil do banco (183,21 kWh). Assim, a maior parte da energia da viagem precisa ser suprida pela geração solar acumulada ao longo dos dias, o que restringe a velocidade de cruzeiro a valores muito baixos e torna o número de dias de viagem o fator dominante no tempo total. A Figura 9 apresenta o tempo total de viagem e a energia final da bateria em função da velocidade de cruzeiro.

![][image9]  
Figura 9 — Tempo total de viagem e energia final da bateria em função da velocidade (carga inicial \+ solar)

**9.3. Estratégia 2: rodar, parar para recarregar com o sol e voltar à viagem (ciclos de recarga solar)**

Como a estratégia 1 leva a velocidades incompatíveis com uma rodovia, foi simulada uma estratégia mais realista: o veículo parte com a bateria a 100% e roda em velocidade de estrada, 8 horas por dia, até a carga cair para 10%; em seguida, permanece estacionado, com as abas abertas e os eletrodomésticos em uso (exceto o ar-condicionado), enquanto o saldo solar diário recarrega a bateria, e então retoma a viagem. Cada recarga leva a bateria de volta a no máximo 90%, e a última recarga repõe apenas a energia que falta para chegar ao destino, já que não é necessário recarregar após a chegada. Impôs-se velocidade mínima de 45 km/h, compatível com o tráfego em rodovia. A energia útil de cada ciclo de recarga e os tempos de cada etapa são:

Eciclo \= Etotal · (0,90 \- 0,10) \= 203,56 · 0,80 \= 162,85 kWh

Ndias,rod(v) \= Eciclo / \[Pelét(v) · 8\]   ;   dciclo(v) \= Ndias,rod(v) · 8 · v

Ndias,rec \= Eciclo / Slíq \= 162,85 / 2,03 \= 80,11 dias

A energia total da viagem, os dias rodando e os dias parados para recarga resultam em (a carga inicial de 100% até 10% fornece Einicial \= 203,56 · 0,90 \= 183,21 kWh):

Eviagem(v) \= Pelét(v) · 7000 / v   ;   Ndias,rod,total(v) \= 7000 / (8 · v)

Ndias,parado(v) \= max(0 ; Eviagem(v) \- Einicial) / Slíq

Ttotal(v) \= Ndias,rod,total(v) \+ Ndias,parado(v)

Considera-se viável a velocidade que respeita o mínimo de 45 km/h e cujo consumo em um dia de 8 h não ultrapassa a energia do ciclo (Pelét · 8 ≤ Eciclo), o que limita a velocidade a 66,6 km/h. Como o consumo por quilômetro cresce com a velocidade, mais ciclos e, portanto, mais dias de recarga são necessários em velocidades maiores, de modo que o menor tempo total ocorre na menor velocidade viável:

vót \= 45 km/h  →  Pelét \= 10,97 kW  ;  87,77 kWh/dia  ;  Ndias,rod \= 1,86 dia  ;  dciclo \= 668,0 km

Eviagem \= 10,97 · 7000 / 45 \= 1.706,57 kWh   ;   Nrecargas \= (1.706,57 \- 183,21) / 162,85 \= 9,35

Ndias,parado \= (1.706,57 \- 183,21) / 2,03 \= 749,35 dias   ;   Ttotal \= 19,44 \+ 749,35 \= 768,8 dias

Assim, a viagem leva 19,44 dias rodando e 749,4 dias parado para recarga (9 recargas completas de 80,11 dias e uma última parcial), totalizando 768,8 dias. O tempo é maior que o da estratégia 1, porque, em velocidade de estrada, o arrasto aerodinâmico aumenta o consumo por quilômetro (244 Wh/km a 45 km/h contra 193 Wh/km a 1,5 km/h) e, nos dias em que roda, o saldo solar não é contabilizado. Por outro lado, a estratégia é praticável em rodovia. A Figura 10 apresenta o tempo total de viagem em função da velocidade.

![][image10]  
Figura 10 — Tempo total de viagem em função da velocidade (partida a 100% e ciclos de recarga solar)

**9.4. Estratégia 3: recarga diária completa (referência)**

Para fins de comparação, avaliou-se também um cenário em que o banco de baterias é recarregado integralmente em pontos de recarga externos ao final de cada dia de viagem, condição que não atende à restrição do enunciado, mas representa uma viagem convencional. Nesse caso, a restrição passa a ser diária:

Etotal \- Pelét(v) · 8 \+ Slíq ≥ Emín

resultando em velocidade ótima de 71,7 km/h, com 573,6 km percorridos por dia, tempo total de viagem de 12,20 dias e 20,44 kWh na bateria ao final de cada dia.

![][image11]  
Figura 11 — Tempo total de viagem em função da velocidade (recarga diária completa)

**9.5. Comparação dos resultados**

Tabela 11: Resumo da viagem de Belém/PA a Chuí/RS nas três estratégias.

| Grandeza | Estratégia 1 (carga inicial \+ solar) | Estratégia 2 (ciclos de recarga solar) | Estratégia 3 (recarga diária) |
| :---: | :---: | :---: | :---: |
| Velocidade ótima \[km/h\] | 1,5 | 45 | 71,7 |
| Potência elétrica de tração \[kW\] | 0,29 | 10,97 | 23,14 |
| Distância por dia rodando (8 h) \[km\] | 12 | 360 | 573,6 |
| Dias rodando | 583,3 | 19,44 | 12,20 |
| Dias parado para recarga solar | 0 | 749,4 | 0 |
| Tempo total de viagem \[dias\] | 583,3 | 768,8 | 12,20 |
| Atende ao enunciado (só bateria e sol) | Sim | Sim | Não |

A comparação evidencia que a viagem exclusivamente com energia solar é viável, porém com tempo muito maior que uma viagem convencional: a geração diária líquida de 2,03 kWh corresponde a apenas cerca de 8,3 km por dia em velocidade de estrada. Entre as estratégias que atendem ao enunciado, a estratégia 1 tem o menor tempo total, enquanto a estratégia 2 é a única com velocidade compatível com rodovias.

**10\. REFERÊNCIAS**

**10.1. Painel Fotovoltaico**

[https\://taiyangnews.info/topmodules/top-solar-modules-listing-october-2026](https://taiyangnews.info/topmodules/top-solar-modules-listing-october-2026)

[https\://power.larc.nasa.gov/data-access-viewer/](https://power.larc.nasa.gov/data-access-viewer/)

[https\://www\.sciencedirect.com/science/article/pii/S2667113126000136](https://www.sciencedirect.com/science/article/pii/S2667113126000136)

[https\://cdn.shopify.com/s/files/1/0803/0719/2150/files/Trina\_Vertex\_S\_NEG18R.28\_Datasheet\_EN.pdf](https://cdn.shopify.com/s/files/1/0803/0719/2150/files/Trina_Vertex_S_NEG18R.28_Datasheet_EN.pdf)

[https\://sungisolar.com/wp-content/uploads/2026/01/SNG-ECOLIVING\_HC\_380-400W\_16BB\_BLACK\_FRAME\_compressed.pdf](https://sungisolar.com/wp-content/uploads/2026/01/SNG-ECOLIVING_HC_380-400W_16BB_BLACK_FRAME_compressed.pdf)

**10.2. Motor Elétrico**

[https\://www\.cascadiamotion.com/ss-320-144](https://www.cascadiamotion.com/ss-320-144)

[https\://www\.go-ev.com/motors-hyper.html\#HyPer\_12\_Section](https://www.go-ev.com/motors-hyper.html#HyPer_12_Section)

[https\://www\.engiro.de/produkte/motoren-und-generatoren](https://www.engiro.de/produkte/motoren-und-generatoren)

[https\://www\.borgwarner.com/technologies/electric-drive-motors](https://www.borgwarner.com/technologies/electric-drive-motors)

**10.3. Bateria**

[https\://www\.evemall.eu/power-battery](https://www.evemall.eu/power-battery)

[https\://www\.global.toshiba/content/dam/toshiba/ww/products-solutions/battery/scib/pdf/ToshibaRechargeableBattery-en.pdf](https://www.global.toshiba/content/dam/toshiba/ww/products-solutions/battery/scib/pdf/ToshibaRechargeableBattery-en.pdf)

[https\://mooreu.com/product-detail/550310969](https://mooreu.com/product-detail/550310969)

[https\://www\.lgensol.com/assets/file/LGES\_spec\_sheet\_cells\_2024.pdf](https://www.lgensol.com/assets/file/LGES_spec_sheet_cells_2024.pdf)

[https\://www\.orionbms.com/downloads/documents/orionbms2\_specifications.pdf](https://www.orionbms.com/downloads/documents/orionbms2_specifications.pdf)

[https\://evshop.eu/en/bms/624-master-remote-orion-2-bms-configurator.html](https://evshop.eu/en/bms/624-master-remote-orion-2-bms-configurator.html)

[https\://cdn.shopify.com/s/files/1/0255/9659/2205/files/Datablad\_Victron\_mppt\_200\_x.pdf](https://cdn.shopify.com/s/files/1/0255/9659/2205/files/Datablad_Victron_mppt_200_x.pdf)

[https\://cdn.shopify.com/s/files/1/0656/3128/9563/files/Victron-Energy-Phoenix-Inverter-3000VA-5000VA-Manual.pdf](https://cdn.shopify.com/s/files/1/0656/3128/9563/files/Victron-Energy-Phoenix-Inverter-3000VA-5000VA-Manual.pdf)

[https\://epicpowerconverters.com/product/epc-3k5-648i/](https://epicpowerconverters.com/product/epc-3k5-648i/)

[https\://cdn.shopifycdn.net/s/files/1/1598/0223/files/A4D12C150\_36V\_48V\_to\_12V\_150A\_1800W.pdf?v=1600762823](https://cdn.shopifycdn.net/s/files/1/1598/0223/files/A4D12C150_36V_48V_to_12V_150A_1800W.pdf?v=1600762823)

**10.4. Fiação Elétrica**

[https\://www\.hilltop-products.co.uk/media/Coroplast\_FEV-D-0003\_35mm\_Spec.pdf?srsltid=AY6E9638kYgQ0CKgwJR12VoRCBHe-2kDFyoqYbYsUmc1WQ1ESMCGHoVI](https://www.hilltop-products.co.uk/media/Coroplast_FEV-D-0003_35mm_Spec.pdf?srsltid=AY6E9638kYgQ0CKgwJR12VoRCBHe-2kDFyoqYbYsUmc1WQ1ESMCGHoVI)

[https\://hilltop-products.co.uk/amfile/file/download/file/60/product/30144/?srsltid=AY6E961uojp2M936GRg4JTmOhIjKOWvslaugaUaMucTWcOGnoTScWQap](https://hilltop-products.co.uk/amfile/file/download/file/60/product/30144/?srsltid=AY6E961uojp2M936GRg4JTmOhIjKOWvslaugaUaMucTWcOGnoTScWQap)

[https\://d2iompx231jv6o.cloudfront.net/userfiles/documents/products/co/ro/pl/as/t/coroplast.pdf](https://d2iompx231jv6o.cloudfront.net/userfiles/documents/products/co/ro/pl/as/t/coroplast.pdf)

[https\://www\.sil.com.br/media/84905/Cabo%20FlexSil%20750%20V\_1.pdf](https://www.sil.com.br/media/84905/Cabo%20FlexSil%20750%20V_1.pdf)

[image1]: [figura 1 — ver o PDF]

[image2]: [figura 2 — ver o PDF]

[image3]: [figura 3 — ver o PDF]

[image4]: [figura 4 — ver o PDF]

[image5]: [figura 5 — ver o PDF]

[image6]: [figura 6 — ver o PDF]

[image7]: [figura 7 — ver o PDF]

[image8]: [figura 8 — ver o PDF]

[image9]: [figura 9 — ver o PDF]

[image10]: [figura 10 — ver o PDF]

[image11]: [figura 11 — ver o PDF]