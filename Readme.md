# IA TaxI Simulator

Simulador de frota de táxis com algoritmos de inteligência artificial aplicados ao contexto urbano de Braga, Portugal.

## Sobre o Projeto

O **IA TaxI Simulator** simula a operação de uma central de táxis, gerindo uma frota de veículos elétricos e de combustão numa rede de estradas baseada em dados reais de Braga. O sistema utiliza algoritmos de pesquisa para encontrar os melhores caminhos e atribuir veículos aos pedidos dos clientes, tendo em conta prioridades, autonomia do veículo, congestionamento e emissões de CO2.

O projeto inclui duas formas de execução: uma simulação textual com métricas detalhadas e uma visualização gráfica em tempo real com PyGame.

## Funcionalidades

### Algoritmos de Pesquisa
- **A\*** — Pesquisa heurística com distância equiretangular
- **Dijkstra** — Caminho mais curto por tempo de viagem
- **Greedy** — Pesquisa gulosa baseada apenas na heurística

### Gestão da Frota
- 20 veículos (10 elétricos e 10 de combustão), com diferentes autonomias e lotações
- Consumo de combustível/bateria em tempo real
- Reabastecimento automático (5 min combustão / 60 min elétrico)
- Rastreio de emissões de CO2 por veículo

### Pedidos e Prioridades
| Prioridade | Proporção | Tempo de espera máx. |
|------------|-----------|----------------------|
| Normal     | 60%       | 3–15 min             |
| Premium    | 30%       | 3–15 min             |
| Urgente    | 10%       | 3–15 min             |

- Função de custo que considera lotação disponível, tempo de entrega, autonomia e tipo de veículo
- Preferência de despacho: Urgente > Premium > Normal

### Simulação
- Ciclo de 24 horas (86 400 segundos simulados)
- Congestionamento dinâmico nas estradas (criação e resolução aleatórias)
- Métricas em tempo real: taxa de ocupação, pedidos perdidos/concluídos, distância média, CO2 total
- Geração de pedidos a cada 45–120 segundos

### Visualização (PyGame)
- Mapa interativo com a rede rodoviária de Braga
- Ícones de veículos (azul = elétrico, vermelho = combustão)
- Ícones de passageiros com indicação de prioridade
- Estações de abastecimento (Galp e Repsol)
- Painel lateral com estado de cada veículo
- Velocidade de simulação ajustável (0.5x–5.0x)
- Seletor de algoritmo de pesquisa em tempo real
- Cor das estradas por velocidade (verde = rápida, laranja = média, vermelho = lenta)

## Estrutura do Projeto

```
IA_TaxI_Simulator/
├── main.py           # Menu interativo para testar algoritmos
├── simulacao.py      # Simulação visual com PyGame
├── Estado.py         # Gestão central do estado da simulação
├── Carro.py          # Classe de veículo com movimento e combustível
├── Graph.py          # Estrutura do grafo e algoritmos de pesquisa
├── Pedidos.py        # Classe de pedido do cliente
├── Abastecimento.py  # Lógica de reabastecimento
├── node.py           # Nó do grafo
├── edge.py           # Aresta do grafo com congestionamento
├── braga.json        # Rede rodoviária (16 nós)
└── carros.json       # Configuração da frota (20 veículos)
```

## Instalação

**Pré-requisitos:** Python 3.x

```bash
pip install pygame networkx osmnx matplotlib
```

## Execução

### Menu Interativo (testes e simulação textual)

```bash
python main.py
```

Opções disponíveis no menu:
1. Imprimir estrutura do grafo
2. Desenhar grafo
3. Listar nós
4. Listar arestas
5. Pesquisa BFS/DFS
6. Testar A\*
7. Testar Dijkstra
8. Testar Greedy
9. Simular 24 horas de serviço
10. Aleatorizar posições dos veículos

> Na inicialização é perguntado se deseja carregar o grafo realista de Braga via OpenStreetMap (requer ligação à internet; fica em cache após a primeira execução).

### Simulação Visual (PyGame)

```bash
python simulacao.py
```

## Tecnologias

| Tecnologia | Uso |
|------------|-----|
| Python 3   | Linguagem principal |
| PyGame     | Interface gráfica e animação |
| NetworkX   | Representação e análise de grafos |
| OSMnx      | Dados geográficos reais (OpenStreetMap) |
| Matplotlib | Visualização de grafos |

## Métricas Avaliadas

- **Taxa de ocupação da frota** — percentagem média de veículos em serviço
- **Pedidos concluídos vs. perdidos** — eficiência do despacho
- **Tempo médio de resposta** — desde o pedido até à chegada do táxi
- **Distância média por pedido**
- **Emissões totais de CO2** — comparação entre frota elétrica e de combustão
