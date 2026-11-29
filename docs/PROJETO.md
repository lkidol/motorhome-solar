# Estado do projeto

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
- **Bateria** (`bat`): bloco de 1,60 × 1,30 × 0,26 m renomeado para NCM de 203,6 kWh, com as duas camadas de células e as 2 placas frias de 1250 × 1560 × 6 mm.
- **Trem de força** (Planilha Final – Elétrica, 29/11/2026): Cascadia iM-375 (motor e inversor integrados, 73 kg) sobre o redutor 13:1 com diferencial, os dois como volumes reservados até sair o desenho da Cascadia e a escolha do redutor. Do pack saem só os dois cabos CC laranja (`cabosCC`), entre os tanques de água.
- **Baixa tensão e conversão**, debaixo da cama: banco de 48 V com 56 × LG E72B (`bat48`, lado direito), 3 × Victron Phoenix 48/5000 (`inv230`: dois atrás da caixa de roda esquerda e um atrás do redutor) e o rack de conversores (`conv`: 2 MPPT Victron 250/60, Epic EPC 3k5, Daygreen 48 → 12 V, Foccci e ESP32). Tudo conferido contra a carcaça e as caixas de roda com 3 cm de folga.
- **Solar**: 4 × Trina Vertex S+ 509 W no painel fixo (2,0 kWp) e 2 × Sungi 400 W em cada gaveta (3,6 kWp no total), desenhados módulo a módulo.
- **Películas**: CR 70 nas portas da cabine e CR 30 (vidro mais escuro) na porta de entrada e na janela da sala.
- Posições tiradas da montagem atualizada da pasta Térmica e Fluidos (coordenadas Y = s − 3,5 e Z = h − 1,1). Tudo conferido contra a carcaça e contra as outras peças.

### Pendências

- No STL: trocar os volumes reservados do iM-375 e do redutor 13:1 pelas peças reais quando a Cascadia mandar o desenho e o redutor for escolhido; prever ventilação para os inversores e o rack de conversores debaixo da cama; aumentar a altura da tomada de ar do radiador; abrir o furo de 356 × 356 mm do MaxxFan; traçar as mangueiras e posicionar bombas, válvula de 3 vias e reservatório (no 3D do site eles ainda não aparecem).
- Elétrica: falta um carregador de bordo se a recarga em CA continuar no projeto; a Planilha Final ainda conta um chuveiro de 5 kW (o projeto usa boiler); a massa da dinâmica (5.200 kg) passa do PBT proposto (5.000 kg).
- Vídeo do HyperFrames (projeto `5dc46289-e875-4bce-8ca8-197d01d23a26`) não será refeito.

## Massa e planilha

Fonte: planilha do Google "Inventário de Massas — Motorhome Solar" (exportada em `plan/Inventario_de_Massas_Motorhome_Solar.xlsx`). `mec/massa.py` lê a exportação e chega aos mesmos números da aba Resumo.

| Cenário | Massa | CG do solo | Eixo dianteiro / traseiro |
|---|---|---|---|
| Vazio | 4.228 kg | 0,859 m | 1.759 / 2.470 kg |
| Em ordem de marcha | 4.323 kg | 0,861 m | 1.819 / 2.504 kg |
| Carregado de projeto | 4.742 kg | 0,855 m | 1.897 / 2.845 kg |
| PBT proposto | 5.000 kg | | margem de 258 kg |

- Por subárea: Mecânica 2.080 kg, Elétrica 1.358 kg, Térmica 154 kg, Hidráulica 26 kg, Interiores 548 kg, Acessórios externos 63 kg e Carga útil 514 kg.
- A Térmica foi detalhada conforme o inventário térmico (itens 11 e 30 a 35): 2 FreshWell, radiador, ventiladores, bombas, placas frias, gap filler, fluido, mangueiras, MaxxFan e óleos. As caixas de roda passaram para a parede sanduíche.
- A Elétrica segue a Planilha Final – Elétrica (29/11/2026): iM-375 com 73 kg, redutor 13:1 com 40 kg estimados, 3 inversores Phoenix (90 kg) e banco de 48 V (50,7 kg de células). Ainda a acertar (aba Pendências): a caixa do pack (143,2 kg) ainda é a do pack LFP, que incluía uma placa fria.
- `mec/estrut.py`: com o pack de 883 kg (células, caixa, placas frias e gap filler), a longarina chega a 30 MPa (75 MPa com fator 2,5) e 5,2 mm de flecha.
- Isolamento térmico está zerado na planilha porque entra na casca (≈41 kg).
- Ocupantes: 2 × 75 kg no cenário carregado.
- Boiler de 10 L fica no site, não na planilha.

## Próximos passos

1. Fazer no STL os ajustes pendentes da Térmica (lista acima). Depois de mudar a planilha do Google, exportar o xlsx para `plan/` e rodar `python3 mec/massa.py`.
2. Renderização final em Cycles (ver `docs/RENDER_BLENDER.md`), se o vídeo for refeito no Blender.
