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
- **Caixa de alta tensão** (`hv`) logo atrás da bateria (s = 3,805–4,095 m) e **tanques de água** em s = 4,11–4,61 m, como na planilha; os cabos CC saem pela face interna da caixa e passam entre os tanques. O piso elevado ficou com 10 mm sobre a tampa da bateria (ver Pendências).
- **Trem de força** (Planilha Final – Elétrica, 29/11/2026): Cascadia iM-375 (motor e inversor integrados, 73 kg) sobre o redutor Cascadia SR-309 (3,09:1) e um diferencial Ford 9″ de 4,11:1 numa carcaça independente (12,70:1, perto dos 13:1 da Elétrica; η ≈ 0,93). Não há caixa comercial única de 13:1 com diferencial para o iM-375. Os dois são volumes reservados até sair o desenho da Cascadia. Do pack saem só os dois cabos CC laranja (`cabosCC`), entre os tanques de água. O iM-375 tem óleo ATF interno (≈ 1,8 L) com bomba auxiliar Stackpole de 120 W; o redutor tem lubrificação própria (Mobilube 1 SHC 75W-90, ≈ 2,7 L) com outra bomba Stackpole, que liga acima de 90 °C, e trocador óleo-água Alfa Laval CB20-18H.
- **Baixa tensão e conversão**, debaixo da cama: banco de 48 V com 56 × LG E72B (`bat48`, lado direito), 3 × Victron Phoenix 48/5000 (`inv230`: dois atrás da caixa de roda esquerda e um atrás do redutor) e o rack de conversores (`conv`: 2 MPPT Victron 250/60, Epic EPC 3k5, Daygreen 48 → 12 V, Foccci). Tudo conferido contra a carcaça e as caixas de roda com 3 cm de folga.
- **Solar**: 4 × Trina Vertex S+ 510 W no painel fixo (2,0 kWp) e 2 × Sungi 400 W em cada gaveta (3,6 kWp no total), desenhados módulo a módulo.
- **Películas**: CR 70 nas portas da cabine e CR 30 (vidro mais escuro) na porta de entrada e na janela da sala.
- Posições tiradas da montagem atualizada da pasta Térmica e Fluidos (coordenadas Y = s − 3,5 e Z = h − 1,1). Tudo conferido contra a carcaça e contra as outras peças.

### Pendências

- No STL: trocar os volumes reservados do iM-375 e do redutor SR-309 + diferencial 9″ pelas peças reais quando a Cascadia mandar os desenhos; prever ventilação para os inversores e o rack de conversores debaixo da cama; aumentar a altura da tomada de ar do radiador; abrir o furo de 356 × 356 mm do MaxxFan; traçar as mangueiras e posicionar bombas, válvula de 3 vias e reservatório (no 3D do site eles ainda não aparecem).
- Elétrica: falta um carregador de bordo se a recarga em CA continuar no projeto. Água quente por chuveiro elétrico de 5 kW (sem boiler) e PBT de 5.200 kg, iguais aos da Planilha Final.
- Piso duplo: fundo de 30 mm + bateria de 260 mm + painel colmeia de 20 mm = 310 mm, 1 cm acima do topo do piso (0,30 m). No CAD o painel ficou com 10 mm sobre a bateria; decidir entre subir o piso para 0,31 m ou usar painel de 10 mm sobre o pack.
- Berço e chapa de proteção da bateria: a planilha ainda usa 47 kg, a massa do berço de 1,6 m. Com 2,0 m e chapa de 5 mm ficaria com ≈ 57 kg.
- Vídeo do HyperFrames (projeto `5dc46289-e875-4bce-8ca8-197d01d23a26`) não será refeito.

## Massa e planilha

Fonte: planilha do Google "Inventário de Massas — Nômade" (exportada em `plan/Inventario_de_Massas_Motorhome_Solar.xlsx`). `mec/massa.py` lê a exportação e chega aos mesmos números da aba Resumo.

A cópia em `plan/` (exportada em 30/11) tem estas correções de texto que ainda não estão na planilha do Google, sem mudar nenhuma massa: berço da bateria com 2,00 m (s = 1,8–3,8 m); Projeto → Freios com 266 °C; Projeto → Água sem boiler; Propriedades → gap filler Bergquist TGP 2000; Pendências → caixa do pack resolvida, ajuste do STL da bateria feito e nova pendência da altura do piso duplo.

| Cenário | Massa | CG do solo | Eixo dianteiro / traseiro |
|---|---|---|---|
| Vazio | 4.343 kg | 0,838 m | 1.838 / 2.505 kg |
| Em ordem de marcha | 4.438 kg | 0,840 m | 1.898 / 2.541 kg |
| Carregado de projeto | 4.847 kg | 0,837 m | 1.967 / 2.880 kg |
| PBT proposto | 5.200 kg | | margem de 353 kg |

- Por subárea: Mecânica 2.110 kg, Elétrica 1.449 kg, Térmica 152 kg, Hidráulica 26 kg, Interiores 544 kg, Acessórios externos 63 kg e Carga útil 504 kg.
- A Térmica foi detalhada conforme o inventário térmico (itens 11 e 30 a 35): 2 FreshWell, radiador, ventiladores, bombas, placas frias, gap filler, fluido, mangueiras, MaxxFan, óleos, 2 bombas de óleo Stackpole e trocador do redutor. O boiler saiu: a água quente vem de um chuveiro elétrico de 5 kW com bomba d'água de 12 V (3 kg). As caixas de roda passaram para a parede sanduíche.
- A Elétrica segue o bloco que a equipe refez na planilha do Google a partir da Planilha Final – Elétrica: iM-375 com 73 kg, redutor SR-309 + diferencial Ford 9″ com 60 kg estimados, caixa do pack de 246,4 kg (razão célula/pack de 65 %, descontados placas frias, gap filler Bergquist, caixa AT, berço e fluido), 3 inversores Phoenix (90 kg), conversores e BMS do 48 V (15,7 kg), banco de 48 V (50,7 kg de células) e chicotes de 38 kg pela lista de cabos.
- **Pneus, suspensão e direção** (aba nova da planilha, ligada ao Resumo): pneu Falken RI151 245/70 R17.5 143/141M (2.725 kg por roda, folga de 430 kg na roda mais carregada), 5,0 bar na frente e 8,0 bar atrás a frio. Suspensão independente com 1,3 e 1,45 Hz: molas de ≈ 125 e 226 N/mm, amortecimento ζ = 0,25, barras estabilizadoras de ≈ 30 e 21 mm (3,5°/g). Direção 18:1 com 4 voltas, diâmetro de giro de 14,2 m entre meios-fios e ≈ 4,8 kN na cremalheira parado.
- **Freios** (kit Iveco Daily 65C/70C, verificado no catálogo Brembo): disco ventilado de 301 × 30 mm com pinça de 2 pistões de 52 mm na frente e de 306 × 28 mm com freio de estacionamento atrás. A 0,8 g pedem ≈ 4,2 e 3,2 kN·m por roda e ≈ 100 bar na linha. Sem vácuo, o pedal ficaria com ≈ 1,3 kN (limite da ECE R13: 700 N), então falta um servofreio sem vácuo (aba Pendências). Item 33 revisado: 586 kJ por disco e 266 °C no fim da frenagem de 30 para 10 m/s, sem regeneração (Ansys: 267 °C).
- **Vistas cotadas** em `cad/desenhos/` (`ferramentas/vistas.py`): 7.094 mm de comprimento (7.000 de carcaça), 2.294 de largura (2.341 nos alargadores, 2.581 nos retrovisores), 2.470 de altura com o painel solar, entre-eixos de 4.000, bitola de 1.700, vão livre de 190, ataque de 11° e saída de 29°.
- `mec/estrut.py`: com o pack de 991 kg (células, caixa, placas frias e gap filler), a longarina chega a 31 MPa (77 MPa com fator 2,5) e 5,4 mm de flecha.
- Isolamento térmico está zerado na planilha porque entra na casca (≈41 kg).
- Ocupantes: 2 × 75 kg no cenário carregado.

## Próximos passos

1. Fazer no STL os ajustes pendentes da Térmica (lista acima). Depois de mudar a planilha do Google, exportar o xlsx para `plan/` e rodar `python3 mec/massa.py`.
2. Renderização final em Cycles (ver `docs/RENDER_BLENDER.md`), se o vídeo for refeito no Blender.
