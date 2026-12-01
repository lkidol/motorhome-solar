# Modelos 3D do carro (STL)

Exportado do modelo 3D do site (`site/configurador.html`), que já tem as mudanças da Térmica e da Elétrica:
- radiador sob medida com 2 ventiladores SPAL;
- 2 FreshWell 3000 com dutos;
- MaxxFan;
- grelhas;
- bateria NCM com placas frias;
- cabos CC de alta tensão;
- Vistas cotadas do carro em `../desenhos/` (gerar com `python3 ferramentas/vistas.py`).
- Desenho técnico NMD-002 em `../desenhos/NMD-002_gavetas_abertas.pdf`: carro estacionado com as gavetas solares abertas (curso de 1400 mm, largura de 4860 mm); as peças que mudam nesse estado ficam em `stl_estacionado/`.
- Desenho técnico NMD-001 em `../desenhos/NMD-001_conjunto_externo.pdf` (A3, 1:50, quatro vistas e perspectiva isométrica, normas ABNT: NBR 10068, 10582, 8403, 10067, 8196, 10126 e 8402; gerar com `python3 ferramentas/desenho_abnt.py`). Arestas tiradas dos STL com remoção de linhas ocultas, em vetor.
- Cascadia iM-375 com o redutor SR-309 e o eixo traseiro rígido do Daily 70C (redução de 13:1), banco de 48 V, 3 inversores Victron e rack de conversores debaixo da cama (Planilha Final – Elétrica).

Todos os arquivos estão em metros, nas coordenadas da equipe no Fusion:

| Eixo | Definição | Sentido positivo |
|---|---|---|
| X | lateral | esquerda (lado do motorista) |
| Y | s − 3,5 | para trás (frente do carro em −3,5) |
| Z | h − 1,1 | para cima (chão em −1,29) |

| Pasta | Conteúdo |
|---|---|
| `stl/` | O carro inteiro, uma peça por arquivo (87 peças), com portas, janela, toldo e gavetas solares fechados. Lista com medidas em `stl/INDICE.md` |
| `stl_estacionado/` | Peças que mudam com o carro estacionado (gavetas solares abertas e degrau estendido), usadas no NMD-002 |
| `../simulacoes/fluent/01_aerodinamica/` | Carro fechado (`veiculo`), rodas dianteiras e traseiras separadas, túnel virtual com faces nomeadas, plano de simetria para meio carro, caixa de refino da esteira e a área frontal (5,314 m²) |
| `../simulacoes/fluent/02_radiador/` | Tomada de ar 840 × 280 mm → bocal → núcleo 800 × 400 × 66 mm → coifa → plano dos ventiladores |
| `../simulacoes/fluent/03_placa_fria/` | Fatia de um canal da placa fria (10 × 3 mm, passo de 13 mm, 1,25 m) com o alumínio em volta |

Passo a passo no Fluent: `docs/FLUENT.md`.

Para gerar de novo depois de mudar o modelo, com o site servido em `localhost:8765`:

```bash
node ferramentas/exporta_stl.js
```
```bash
python3 ferramentas/gera_cfd.py
```

**Pendências do CAD** (detalhes em `docs/PROJETO.md`):
- A carroceria é a malha simplificada do site; substitua `stl/carcaca/carcaca.stl` pelo STL do Fusion quando ele estiver atualizado.
- O nariz ainda não tem o recorte da tomada de ar.
- O furo do MaxxFan ainda não foi aberto.
- Bombas, válvula, reservatório e mangueiras ainda não estão modelados.
