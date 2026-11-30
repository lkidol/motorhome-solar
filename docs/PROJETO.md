# Estado do projeto — Nômade

Última atualização: 25/11/2026.

## Site 3D do esquemático

- Versão atual: `site/configurador.html` (portal em `site/index.html`), com o interior da **v11.3** ("altura da sala e banheiro reorganizado"): modelos GLB, tablado da sala e banheiro reorganizado, mais os objetos Poly Haven (frutas, almofadas, cesta etc.).
- Transições de câmera em arco em volta do carro; bancos giratórios recolhem a coluna de direção antes de girar; todos os volumes do interior, inclusive portas abertas e bancos girados, foram conferidos contra a carcaça.
- Motor: three.js r160. O configurador (`site/configurador.html`) carrega os modelos GLB de `site/modelos/` (compressão meshopt).
- Coordenadas do projeto: `s` é a distância da frente (0 a 7 m), `x` a lateral (positivo à esquerda) e `h` a altura a partir do fundo. `W(s,x,h)` converte para o mundo, com VAO de 0,19 m.

### Interior

- **Cabine:** banco do passageiro (`banco_cab`, base giratória), volante e poltronas do motorista e do passageiro.
- **Sala:** banquetas booth fixas e estofadas (não são as poltronas dos bancos da frente). Tablado de 15,5 cm na sala. Assentos a 0,42 m do tablado e tampo a 0,71 m.
- **Banheiro:** chuveiro reposicionado na parede de trás (barra e ducha), vaso ajustado (`modo: livre`, escala Y de 1,17), cortina em trilho no teto e argola de toalha na parede da frente.

### Térmica e fluidos no 3D (itens 11, 30 a 35)

- **Radiador sob medida** (`rad`): módulo de 880 × 175 × 420 mm atrás da tomada de ar, núcleo de 800 × 400 × 66 mm e 2 ventiladores SPAL VA18 de 16″. Substitui a caixa "radiador/chiller".
- **Climatização** (`ac`): 2 Dometic FreshWell 3000 lado a lado sob o painel (no lugar da caixa 71), com os dutos subindo até o painel e 4 grelhas do condensador no fundo (`grelhaCond`). MaxxFan Deluxe no teto traseiro (`maxxfan`, s = 6,37–6,79 m) e grelha de entrada de ar na lateral direita (`grelhaAr`).
- **Bateria** (`bat`): conjunto montado de 1,40 × 2,00 × 0,26 m (largura × comprimento × altura, relatório 3.1.3 e aba Parâmetros da Elétrica), NCM de 203,6 kWh, no piso duplo entre as longarinas (vão interno de 1,40 m), de s = 1,8 a 3,8 m e h = 0,03 a 0,29 m. Por dentro: as duas camadas de células sobre as 2 placas frias de 1250 × 1560 × 6 mm e, nas pontas, barramentos e estrutura. Antes o bloco tinha 1,60 × 1,30 m.
- **Rodas** (`rodas`): 225/75 R16C em roda aro 16 com tampa aerodinâmica, simples na frente (x = ±0,85 m) e rodado duplo atrás (pneus a x = ±0,6525 e ±0,8975 m), centro a 0,182 m do fundo para manter o vão livre de 0,19 m. As caixas de roda traseiras da carcaça foram alargadas para dentro (parede interna de x = ±0,57 para ±0,51 m, 2,4 cm de folga para o pneu interno); o rack de conversores, o banco de 48 V, o painel do banco da sala e as colunas do estrado foram recuados e o estepe passou a Ø 0,744 m.
- **Caixa de alta tensão** (`hv`) logo atrás da bateria (s = 3,805–4,095 m) e **tanques de água** em s = 4,11–4,61 m, como na planilha; os cabos CC saem pela face interna da caixa e passam entre os tanques. O piso elevado (painel de 20 mm) apoia na tampa da bateria e subiu 10 mm: topo a 0,31 m.
- **Trem de força** (Planilha Final – Elétrica, 29/11/2026): Cascadia iM-375 (motor e inversor integrados, 73 kg) sobre o redutor Cascadia SR-309 (3,09:1) e um diferencial Ford 9″ de 4,11:1 numa carcaça independente (12,70:1, perto dos 13:1 da Elétrica; η ≈ 0,93). Não há caixa comercial única de 13:1 com diferencial para o iM-375. Os dois são volumes reservados até sair o desenho da Cascadia. Do pack saem só os dois cabos CC laranja (`cabosCC`), entre os tanques de água. O iM-375 tem óleo ATF interno (≈ 1,8 L) com bomba auxiliar Stackpole de 120 W; o redutor tem lubrificação própria (Mobilube 1 SHC 75W-90, ≈ 2,7 L) com outra bomba Stackpole, que liga acima de 90 °C, e trocador óleo-água Alfa Laval CB20-18H.
- **Baixa tensão e conversão**, debaixo da cama: banco de 48 V com 56 × LG E72B (`bat48`, lado direito), 3 × Victron Phoenix 48/5000 (`inv230`: dois atrás da caixa de roda esquerda e um atrás do redutor) e o rack de conversores (`conv`: 2 MPPT Victron 250/60, Epic EPC 3k5, Daygreen 48 → 12 V, Foccci). Tudo conferido contra a carcaça e as caixas de roda com 3 cm de folga.
- **Solar**: 4 × Trina Vertex S+ 510 W no painel fixo (2,0 kWp) e 2 × Sungi 400 W em cada gaveta (3,6 kWp no total), desenhados módulo a módulo.
- **Películas**: CR 70 nas portas da cabine e CR 30 (vidro mais escuro) na porta de entrada e na janela da sala.
- Posições tiradas da montagem atualizada da pasta Térmica e Fluidos (coordenadas Y = s − 3,5 e Z = h − 1,1). Tudo conferido contra a carcaça e contra as outras peças.

### Pendências

- No STL: trocar os volumes reservados do iM-375 e do redutor SR-309 + diferencial 9″ pelas peças reais quando a Cascadia mandar os desenhos; prever ventilação para os inversores e o rack de conversores debaixo da cama; aumentar a altura da tomada de ar do radiador; abrir o furo de 356 × 356 mm do MaxxFan; traçar as mangueiras e posicionar bombas, válvula de 3 vias e reservatório (no 3D do site eles ainda não aparecem).
- Elétrica: falta um carregador de bordo se a recarga em CA continuar no projeto. Água quente por chuveiro elétrico de 5 kW (sem boiler) e PBT de 5.200 kg, iguais aos da Planilha Final.
- Piso duplo (resolvido em 30/11): fundo de 30 mm + bateria de 260 mm + painel colmeia de 20 mm = 310 mm. O piso subiu 10 mm, com topo a 0,31 m; bancos, cozinha, banheiro e sala subiram junto e o pé-direito da sala passou a 1,86 m.
- Berço e chapa de proteção da bateria (resolvido em 30/11): 2,00 × 1,40 m e 56,7 kg (chapa de Al 5083 de 5 mm + quadro 6061); a caixa do pack caiu para 236,7 kg e o pack segue com 1.064,9 kg, então a massa total não mudou.
- Vídeo do HyperFrames (projeto `5dc46289-e875-4bce-8ca8-197d01d23a26`) não será refeito.

## Massa e planilha

Fonte: planilha do Google "Inventário de Massas — Nômade" (exportada em `plan/Inventario_de_Massas_Motorhome_Solar.xlsx`). `mec/massa.py` lê a exportação e chega aos mesmos números da aba Resumo.

| Cenário | Massa | CG do solo | Eixo dianteiro / traseiro |
|---|---|---|---|
| Vazio | 4.294 kg | 0,841 m | 1.800 / 2.494 kg |
| Em ordem de marcha | 4.389 kg | 0,843 m | 1.860 / 2.530 kg |
| Carregado de projeto | 4.798 kg | 0,839 m | 1.929 / 2.869 kg |
| PBT proposto | 5.200 kg | | margem de 402 kg |

- Por subárea: Mecânica 2.071 kg, Elétrica 1.439 kg, Térmica 152 kg, Hidráulica 26 kg, Interiores 544 kg, Acessórios externos 63 kg e Carga útil 504 kg.
- A Térmica foi detalhada conforme o inventário térmico (itens 11 e 30 a 35): 2 FreshWell, radiador, ventiladores, bombas, placas frias, gap filler, fluido, mangueiras, MaxxFan, óleos, 2 bombas de óleo Stackpole e trocador do redutor. O boiler saiu: a água quente vem de um chuveiro elétrico de 5 kW com bomba d'água de 12 V (3 kg). As caixas de roda passaram para a parede sanduíche.
- A Elétrica segue o bloco que a equipe refez na planilha do Google a partir da Planilha Final – Elétrica: iM-375 com 73 kg, redutor SR-309 + diferencial Ford 9″ com 60 kg estimados, caixa do pack de 236,7 kg (razão célula/pack de 65 %, descontados placas frias, gap filler Bergquist, caixa AT, berço de 56,7 kg e fluido), 3 inversores Phoenix (90 kg), conversores e BMS do 48 V (15,7 kg), banco de 48 V (50,7 kg de células) e chicotes de 38 kg pela lista de cabos.
- **Pneus, suspensão e direção** (aba da planilha, ligada ao Resumo): pneu **Michelin Agilis 3 225/75 R16C 121/120R** (índice R, 170 km/h) em roda de aço 16 × 6J da Iveco Daily 70C, simples na frente e **rodado duplo atrás** (30/11; o 245/70 R17.5 143/141M só ia até 130 km/h e nenhum pneu de carga aro 17,5 ou 19,5 passa do índice M). Capacidade de 1.450 kg por roda na frente e 4 × 1.400 kg atrás a 575 kPa; pressão a frio de 5,75 bar na frente e 5,5 bar atrás; folga de 433 kg no par traseiro mais carregado. Na curva de 0,6 g a roda dianteira externa passa 85 kg (6 %) da capacidade, carga momentânea (estática no PBT ≈ 990 kg e frenagem a 0,8 g ≈ 1.360 kg ficam dentro). Bitola de 1,70 m na frente e 1,55 m entre os pares traseiros. Suspensão independente com 1,3 e 1,45 Hz: molas de ≈ 144 e 229 N/mm, amortecimento ζ = 0,25, barras estabilizadoras de ≈ 30 e 25 mm (3,5°/g). Direção 18:1 com 4 voltas, diâmetro de giro de 14,2 m entre meios-fios e ≈ 4,3 kN na cremalheira parado.
- **Freios** (kit Iveco Daily 65C/70C, verificado no catálogo Brembo): disco ventilado de 301 × 30 mm com pinça de 2 pistões de 52 mm na frente e de 306 × 28 mm com freio de estacionamento atrás. Cabem na roda aro 16 original da Daily 70C. Com o raio dinâmico de 0,36 m, a 0,8 g pedem ≈ 3,9 e 2,9 kN·m por roda e ≈ 93 bar na linha. Sem vácuo, o pedal ficaria com ≈ 1,2 kN (limite da ECE R13: 700 N), então falta um servofreio sem vácuo (aba Pendências). Item 33 revisado: 586 kJ por disco e 266 °C no fim da frenagem de 30 para 10 m/s, sem regeneração (Ansys: 267 °C).
- **Vistas cotadas** em `cad/desenhos/` (`ferramentas/vistas.py`): 7.094 mm de comprimento (7.000 de carcaça), 2.294 de largura (2.341 nos alargadores, 2.581 nos retrovisores), 2.470 de altura com o painel solar, entre-eixos de 4.000, bitola de 1.700 na frente e 1.550 atrás (rodado duplo), pneu de Ø 744, vão livre de 190, ataque de 11° e saída de 29°.
- `mec/estrut.py`: com o pack de 991 kg (células, caixa, placas frias e gap filler), a longarina chega a 31 MPa (77 MPa com fator 2,5) e 5,5 mm de flecha. Com a bitola média de 1,625 m o fator de estabilidade estática (SSF) fica em 0,97.
- Isolamento térmico está zerado na planilha porque entra na casca (≈41 kg).
- Ocupantes: 2 × 75 kg no cenário carregado.

## Próximos passos

1. Fazer no STL os ajustes pendentes da Térmica (lista acima). Depois de mudar a planilha do Google, exportar o xlsx para `plan/` e rodar `python3 mec/massa.py`.
2. Renderização final em Cycles (ver `docs/RENDER_BLENDER.md`), se o vídeo for refeito no Blender.
