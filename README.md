# Nômade — motorhome elétrico solar

Projeto em grupo da disciplina de Sistemas Térmicos e Fluídicos: um motorhome elétrico com energia solar, o **Nômade**. Este repositório reúne o site 3D do esquemático, a planilha de materiais, massas e custos, os cálculos de massa e estrutura, os STL para o CAD e o Fluent, e a simulação aerodinâmica.

Entrega: 02/12/2026.

Site: <https://motorhome-solar.nomadesolar.workers.dev/> · apresentação: <https://motorhome-solar.nomadesolar.workers.dev/apresentacao.html>

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `site/` | Site publicado: portal (`index.html`), configurador 3D (`configurador.html`), fotos (`img/`), vídeo do topo (`video/`), texturas (`tex/`), modelos do interior (`modelos/`, GLB meshopt), objetos decorativos (`props/`, Poly Haven CC0) e as malhas da carroceria (`malha.json`, `detalhes.json`, `relevos.json`) |
| `relatorios/` | Relatórios das áreas. `eletrica/`: Relatório da Elétrica (PDF e versão em texto, exportados do Google Docs da equipe em 01/12; versão de 30/11) |
| `planilhas/` | `Inventario_de_Massas_Motorhome_Solar.xlsx`: materiais, massas, centro de gravidade e custos. A aba **Custos elétricos** traz a cotação da Planilha Final – Elétrica (R$ 537.297 com frete e impostos de importação, preços de 27/11/2026 revisados em 30/11) e a aba **Pneus, suspensão e direção** dimensiona a pressão dos pneus, as molas, os amortecedores, as barras estabilizadoras e a direção |
| `modelos_3d/` | Modelos 3D do carro em STL: `stl/` (todas as peças, uma por arquivo, lista com medidas em `stl/INDICE.md`) e `stl_estacionado/` (peças que mudam com as gavetas solares abertas). Coordenadas e pendências em `modelos_3d/LEIAME.md` |
| `desenhos/` | Desenhos técnicos ABNT (NMD-001 e NMD-002) e vistas cotadas (lateral, superior e frontal), em PDF A3 e PNG |
| `simulacoes/fluent/` | Conjuntos prontos para o Ansys Fluent (`01_aerodinamica/`, `02_radiador/`, `03_placa_fria/`) e os resultados da aerodinâmica (Cd 0,366, Cl −0,088) com gráficos em `01_aerodinamica/resultados_fluent/` |
| `simulacoes/python_lbm/` | Simulação aerodinâmica independente em Python (Lattice Boltzmann 3D com LES, numba): `lbm_aero.py` (Cd/Cl, ainda em validação), `anima.py` e o vídeo 3D do escoamento (`video_sim.py`, `video_prep.py`, `video_render.js`). Serve para visualizar o escoamento; o valor de projeto é o do Fluent |
| `calculos/` | Massa, centro de gravidade e estrutura: `massa.py` lê a planilha e gera `massa.json`/`massa.txt`; `estrut.py` usa esse arquivo para as longarinas; `casca.py` mede a casca |
| `docs/` | `PROJETO.md` (estado e decisões), `LEVANTAMENTO_MATERIAIS.md` (materiais e preços por subárea), `FLUENT.md` (passo a passo e resultados do Ansys Fluent) e `RENDER_BLENDER.md` |
| `ferramentas/` | Scripts de apoio: vídeo do topo do site (`filme.js`, `filme.sh`), exportação para CAD/CFD (`exporta_stl.js`, `gera_cfd.py`), vistas cotadas (`vistas.py`), desenho técnico ABNT (`desenho_abnt.py`), `geometria/` (seções da carroceria, traçado do LED e relevos) e `glb/` (otimização dos GLB com gltf-transform/meshopt) |
| `midia/` | Imagens de divulgação do carro (`heroi_d.png`, `heroi_m.png`) |

## Como rodar

**Site (local e deploy):** a pasta `site/` é um site estático autocontido. Para rodar localmente, execute `python -m http.server` dentro de `site/` e acesse `http://localhost:8000/`. O deploy em produção publica `./site` no Cloudflare Workers Static Assets conforme `wrangler.jsonc` (os arquivos de `site/.assetsignore` ficam de fora).

**Desempenho:** a página inicial abre com cerca de 2 MB (vídeo, pôster e fotos visíveis). O 3D embutido só começa a baixar quando a seção dele se aproxima da tela, os objetos do interior só quando alguém entra no carro, e o 3D só redesenha quando algo muda. Ao trocar texturas, mantenha as de `site/tex/` em até 1024 px (exceto os panoramas de 360°) e as dos objetos em 512 px.

**Planilha:** as abas Resumo, Materiais, Custos elétricos e Pneus, suspensão e direção são ligadas por fórmulas. Ao mudar a aba Materiais, rode as massas de novo:
```bash
python3 calculos/massa.py > calculos/massa.txt
```
```bash
python3 calculos/estrut.py > calculos/estrut.txt
```
`massa.py` lê a aba Materiais e refaz os cenários vazio, em ordem de marcha e carregado em `calculos/massa.json`; `estrut.py` usa esse arquivo para as longarinas. A planilha oficial é a do Google ("Inventário de Massas — Nômade"); se ela for alterada, baixe como .xlsx (Arquivo → Fazer download → Microsoft Excel) e substitua o arquivo de `planilhas/`.

**Ambientes e imagens** — O visor e o configurador oferecem Estrada, Campo e Estúdio. O módulo `site/ambientes.js` projeta os panoramas de 360° em `site/tex/{serra,campo}.webp` no chão e no horizonte e calcula os reflexos. Os panoramas e as imagens editoriais são ilustrações geradas com IA. As 12 prévias do Atelier usam a geometria do próprio modelo. Para regenerá-las com Python, Playwright e Chromium, sirva `site/` na porta 3000 e execute `python3 ferramentas/render_cores.py` na raiz do projeto.

**Renderizações de estúdio e vídeo** — Com o site servido, `configurador.html?shot=<nome>` monta cada cena (lista em `SHOTS`, no fim do arquivo) e o título da página vira `PRONTO` quando a imagem pode ser capturada em 2400 × 1350. O material noturno usa `configurador.html?filme`: o carro fica parado e a estrada corre por baixo, em três tomadas. Para refazê-lo:
```bash
node ferramentas/filme.js /tmp/quadros
```
```bash
ferramentas/filme.sh /tmp/quadros
```
O primeiro grava os quadros (1280 × 720, 30 fps, cerca de uma hora sem GPU); o segundo junta as tomadas com fusões e gera `site/video/heroi.mp4`, `heroi.webm` e o pôster.

O filme de abertura tem sete tomadas em 10 segundos. Para renderizá-lo, sirva `site/` em `localhost:3000` e execute `bash ferramentas/estudio.sh` na raiz com Chromium, Playwright para Python, g++, Embree 4 e FFmpeg. O exportador `cena.py` extrai a malha do configurador. O renderizador `estudio.cpp` anima as câmeras e a iluminação, com reflexos calculados por traçado de raios. O script gera `site/video/estudio.mp4`, o recorte móvel `estudio-m.mp4` e a capa `estudio.webp`. A montagem anterior continua disponível em `ferramentas/montagem.sh`.

**Desenho técnico (ABNT):** `python3 ferramentas/desenho_abnt.py` gera `desenhos/NMD-001_conjunto_externo.pdf` e `NMD-002_gavetas_abertas.pdf` (carro estacionado, com as gavetas solares abertas; peças em `modelos_3d/stl_estacionado/`, exportadas com `ABERTO=1 SAIDA=<pasta temporária> node ferramentas/exporta_stl.js`, de onde só se copiam `solar/gav0`, `solar/gav1`, `solar/solar` e `detalhes/degrauExt`). O NMD-001 é folha A3 em 1:50 no 1º diedro com perspectiva isométrica, legenda, quadro de revisões, cotas gerais, dados e notas (NBR 10068, 10582, 8403, 10067, 8196, 10126 e 8402). As arestas saem dos STL externos com remoção de linhas ocultas; a fonte é a osifont (ISO 3098, LGPL com exceção para fontes), em `ferramentas/fontes/`.

**Vistas cotadas:** `python3 ferramentas/vistas.py` lê os STL externos de `modelos_3d/stl/`, mede as cotas na própria geometria e gera `desenhos/vistas_cotadas.pdf` (folha geral em 1:50 e uma folha por vista em 1:25) e os PNG.

**Apresentação:** `apresentacao.html` (ou `configurador.html?apresentacao`) abre os 13 slides da apresentação final sobre o 3D: capa, as 11 falas do roteiro e o encerramento. Setas, Page Up/Down e espaço passam os slides (funciona com passador), H esconde o texto, F põe em tela cheia e `&s=4` abre direto num slide. O carro continua girável com o mouse em todos os slides. Oito slides trazem um painel com os gráficos interativos das simulações (passe o mouse para ler os valores): G mostra ou esconde o painel e ↑ ↓ trocam de gráfico. Os dados ficam em `site/apr/graficos.json`, gerado por `ferramentas/apresentacao_graficos.py` a partir das séries da Planilha Final – Elétrica e dos scripts da Térmica.

**STL e Fluent:** `node ferramentas/exporta_stl.js` exporta as peças do configurador para `modelos_3d/stl/` e `python3 ferramentas/gera_cfd.py` monta os conjuntos de `simulacoes/fluent/`. O passo a passo do Fluent está em `docs/FLUENT.md`.

**Geometria:** os scripts de `ferramentas/geometria/` leem `site/malha.json` e precisam do `trimesh` (`pip install trimesh`). `mapa.py` gera `lado.npy`, que o `gen_relevos.py` usa para refazer `site/relevos.json`.

## Créditos dos modelos 3D

- NVIDIA SimReady (modelos de interior): licença da NVIDIA.
- Sketchfab: modelos sob CC BY, com autor citado no site.
- 3dassets.dev: CC0.
- DCINTERIOR "BOOTH DOBLE": CC BY.
- Poly Haven (objetos decorativos): CC0.

Confira os autores e licenças de cada modelo na seção "Modelos 3D reais no interior" do site antes de reutilizar os arquivos.
