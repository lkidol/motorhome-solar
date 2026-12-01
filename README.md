# Nômade — motorhome elétrico solar

Projeto em grupo da disciplina de Sistemas Térmicos e Fluídicos: um motorhome elétrico com energia solar, o **Nômade**. Este repositório reúne o site 3D do esquemático, a planilha de materiais, massas e custos, os cálculos de massa e estrutura, os STL para o CAD e o Fluent, e a simulação aerodinâmica.

Entrega: 02/12/2026.

Site: <https://motorhome-solar.nomadesolar.workers.dev/> · apresentação: <https://motorhome-solar.nomadesolar.workers.dev/apresentacao.html>

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `plan/` | `Inventario_de_Massas_Motorhome_Solar.xlsx`: materiais, massas, centro de gravidade e custos. A aba **Custos elétricos** traz a cotação da Planilha Final – Elétrica (R$ 537.297 com frete e impostos de importação, preços de 27/11/2026 revisados em 30/11) e a aba **Pneus, suspensão e direção** dimensiona a pressão dos pneus, as molas, os amortecedores, as barras estabilizadoras e a direção |
| `docs/` | `PROJETO.md` (estado e decisões), `LEVANTAMENTO_MATERIAIS.md` (materiais e preços por subárea), `FLUENT.md` (passo a passo e resultados do Ansys Fluent) e `RENDER_BLENDER.md` |
| `mec/` | Massa, centro de gravidade e estrutura: `massa.py` lê a planilha e gera `massa.json`/`massa.txt`; `estrut.py` usa esse arquivo para as longarinas; `casca.py` mede a casca |
| `cad/` | Vistas cotadas (`cad/desenhos/`: lateral, superior e frontal em PDF A3 e PNG), STL de todas as peças (`cad/stl/`, uma por arquivo) e conjuntos prontos para o Fluent (`cad/cfd/`: aerodinâmica, radiador e placa fria); resultados do Fluent da aerodinâmica (Cd 0,366, Cl −0,088) com gráficos em `cad/cfd/01_aerodinamica/resultados_fluent/` |
| `cfd_python/` | Simulação aerodinâmica independente em Python (Lattice Boltzmann 3D com LES, numba): `lbm_aero.py` (Cd/Cl, ainda em validação), `anima.py` e o vídeo 3D do escoamento (`video_sim.py`, `video_prep.py`, `video_render.js`). Serve para visualizar o escoamento; o valor de projeto é o do Fluent |
| `site/` | Site publicado: portal (`index.html`), configurador 3D (`configurador.html`), fotos (`img/`), vídeo do topo (`video/`), texturas (`tex/`), modelos do interior (`modelos/`, GLB meshopt), objetos decorativos (`props/`, Poly Haven CC0) e as malhas da carroceria (`malha.json`, `detalhes.json`, `relevos.json`) |
| `ferramentas/` | Scripts de apoio: vídeo do topo do site (`filme.js`, `filme.sh`), exportação para CAD/CFD (`exporta_stl.js`, `gera_cfd.py`), vistas cotadas (`vistas.py`), desenho técnico ABNT (`desenho_abnt.py`), `geometria/` (seções da carroceria, traçado do LED e relevos) e `glb/` (otimização dos GLB com gltf-transform/meshopt) |

## Como rodar

**Site (local e deploy):** a pasta `site/` é um site estático autocontido. Para rodar localmente, execute `python -m http.server` dentro de `site/` e acesse `http://localhost:8000/`. O deploy em produção publica `./site` no Cloudflare Workers Static Assets conforme `wrangler.jsonc` (os arquivos de `site/.assetsignore` ficam de fora).

**Desempenho:** a página inicial abre com cerca de 2 MB (vídeo, pôster e fotos visíveis). O 3D embutido só começa a baixar quando a seção dele se aproxima da tela, os objetos do interior só quando alguém entra no carro, e o 3D só redesenha quando algo muda. Ao trocar texturas, mantenha as de `site/tex/` em até 1024 px e as dos objetos em 512 px.

**Planilha:** as abas Resumo, Materiais, Custos elétricos e Pneus, suspensão e direção são ligadas por fórmulas. Ao mudar a aba Materiais, rode as massas de novo:
```bash
python3 mec/massa.py > mec/massa.txt
```
```bash
python3 mec/estrut.py > mec/estrut.txt
```
`massa.py` lê a aba Materiais e refaz os cenários vazio, em ordem de marcha e carregado em `mec/massa.json`; `estrut.py` usa esse arquivo para as longarinas. A planilha oficial é a do Google ("Inventário de Massas — Nômade"); se ela for alterada, baixe como .xlsx (Arquivo → Fazer download → Microsoft Excel) e substitua o arquivo de `plan/`.

**Imagens e vídeo do site:** as fotos de `site/img/` saem do próprio configurador. Com o site servido, `configurador.html?shot=<nome>` monta cada cena (lista em `SHOTS`, no fim do arquivo) e o título da página vira `PRONTO` quando a imagem pode ser capturada em 2400 × 1350. O vídeo do topo usa `configurador.html?filme`: o carro fica parado e a estrada corre por baixo, em três tomadas. Para refazê-lo:
```bash
node ferramentas/filme.js /tmp/quadros
```
```bash
ferramentas/filme.sh /tmp/quadros
```
O primeiro grava os quadros (1280 × 720, 30 fps, cerca de uma hora sem GPU); o segundo junta as tomadas com fusões e gera `site/video/heroi.mp4`, `heroi.webm` e o pôster.

**Desenho técnico (ABNT):** `python3 ferramentas/desenho_abnt.py` gera `cad/desenhos/NMD-001_conjunto_externo.pdf` e `NMD-002_gavetas_abertas.pdf` (carro estacionado, com as gavetas solares abertas; peças em `cad/stl_estacionado/`, exportadas com `ABERTO=1 SAIDA=<pasta temporária> node ferramentas/exporta_stl.js`, de onde só se copiam `solar/gav0`, `solar/gav1`, `solar/solar` e `detalhes/degrauExt`). O NMD-001 é folha A3 em 1:50 no 1º diedro com perspectiva isométrica, legenda, quadro de revisões, cotas gerais, dados e notas (NBR 10068, 10582, 8403, 10067, 8196, 10126 e 8402). As arestas saem dos STL externos com remoção de linhas ocultas; a fonte é a osifont (ISO 3098, LGPL com exceção para fontes), em `ferramentas/fontes/`.

**Vistas cotadas:** `python3 ferramentas/vistas.py` lê os STL externos de `cad/stl/`, mede as cotas na própria geometria e gera `cad/desenhos/vistas_cotadas.pdf` (folha geral em 1:50 e uma folha por vista em 1:25) e os PNG.

**Apresentação:** `apresentacao.html` (ou `configurador.html?apresentacao`) abre os 13 slides da apresentação final sobre o 3D: capa, as 11 falas do roteiro e o encerramento. Setas, Page Up/Down e espaço passam os slides (funciona com passador), H esconde o texto, F põe em tela cheia e `&s=4` abre direto num slide. O carro continua girável com o mouse em todos os slides.

**STL e Fluent:** `node ferramentas/exporta_stl.js` exporta as peças do configurador para `cad/stl/` e `python3 ferramentas/gera_cfd.py` monta os conjuntos de `cad/cfd/`. O passo a passo do Fluent está em `docs/FLUENT.md`.

**Vídeo 3D do escoamento (Python):** `cfd_python/video.sh` refaz `cfd_python/resultados/escoamento_3d.mp4` (10 s, 1920 × 1080, 30 fps): simulação LBM (`video_sim.py`), texturas do plano de simetria (`video_prep.py`), render com three.js no Chromium headless (`video_render.js`) e montagem com ffmpeg.
```bash
python3 -m venv .venv && .venv/bin/pip install -r cfd_python/requirements.txt
```
```bash
PYTHON=.venv/bin/python cfd_python/video.sh --teste
```
O `--teste` (grade de 12 cm, 60 quadros) leva cerca de 3 min em 4 núcleos e gera `escoamento_3d_teste.mp4`; sem a opção, a grade é de 6 cm e a simulação leva cerca de 45 min. Precisa também de Node com o pacote `playwright` disponível, do ffmpeg e do three.js de `site/node_modules` (o script roda `npm ci --prefix site` se faltar). Os parâmetros ficam todos no topo de `video_sim.py`. A velocidade é 100 km/h, mas o Reynolds da simulação é o de rede, 2 × 10⁴ (o real é cerca de 1,2 × 10⁷; com valores maiores a conta diverge nessa grade). Por isso o vídeo é qualitativo: mostra o padrão do escoamento, e o Cd de projeto continua sendo o do Fluent (≈ 0,365).

**Geometria:** os scripts de `ferramentas/geometria/` leem `site/malha.json` e precisam do `trimesh` (`pip install trimesh`). `mapa.py` gera `lado.npy`, que o `gen_relevos.py` usa para refazer `site/relevos.json`.

## Créditos dos modelos 3D

- NVIDIA SimReady (modelos de interior): licença da NVIDIA.
- Sketchfab: modelos sob CC BY, com autor citado no site.
- 3dassets.dev: CC0.
- DCINTERIOR "BOOTH DOBLE": CC BY.
- Poly Haven (objetos decorativos): CC0.

Confira os autores e licenças de cada modelo na seção "Modelos 3D reais no interior" do site antes de reutilizar os arquivos.
