# G16 - CineGraph

**Projeto de Estrutura de Dados 2 (EDA 2)**

CineGraph é um recomendador demonstrativo de filmes desenvolvido em Python. A aplicação representa uma base de 300 filmes (clássicos e lançamentos recentes) como um **grafo** e usa **busca em largura (BFS)**, **busca em profundidade (DFS)** e **ordenação topológica** para sugerir títulos e montar maratonas.

## Integrantes

| Matrícula | Integrante |
|:---------:|:-----------|
| 231012156 | Bryan |
| 222014910 | Pablo |

## [Link do Vídeo ](https://www.youtube.com/watch?v=LSGP3lhCjtA)

## Sobre o projeto

Cada filme é um **nó**. Dois filmes são ligados por uma **aresta** quando são parecidos, e o peso da aresta é a similaridade entre os seus gêneros. Quando o usuário escolhe um ou mais favoritos, o programa percorre o grafo a partir deles para encontrar os filmes mais próximos.

A interface gráfica permite:

- buscar filmes por nome (sem diferenciar maiúsculas nem acentos);
- identificar quais filmes fazem parte de uma franquia (marcados com ◆) e filtrar só esses;
- selecionar um ou mais filmes favoritos (a seleção é mantida durante a busca);
- visualizar as recomendações em uma tabela, com o grupo do filme, a afinidade e a conexão que justifica a sugestão;
- ver os favoritos e as recomendações em um grafo de similaridade;
- ver a ordem para maratonar as franquias ligadas aos seus filmes.

## Grafos e algoritmos

| Algoritmo | Grafo | Uso no app |
|---|---|---|
| **BFS** | grafo de filmes (não direcionado, ponderado) | recomendação por níveis: vizinhos diretos dos favoritos (distância 1) e vizinhos dos vizinhos (distância 2) |
| **DFS** | grafo de filmes | componentes conexas, ou seja, os "grupos" de filmes parecidos |
| **Ordenação topológica** | grafo de franquias (direcionado e acíclico) | ordem para assistir cada franquia |

### Grafo de filmes

Implementado na classe `MovieGraph` (`main.py`) com **lista de adjacência**: um dicionário que associa cada filme aos seus vizinhos e ao peso de cada aresta.

O peso é a **similaridade de Jaccard** entre os conjuntos de gêneros dos dois filmes:

$$
J(A,B) = \frac{|A \cap B|}{|A \cup B|}
$$

A função `build_movie_graph` liga dois filmes quando a similaridade é de pelo menos **60%** (`SIMILARITY_THRESHOLD`). Com esse limiar, o grafo tem 300 nós, cerca de 3.100 arestas (grau médio ≈ 21) e 10 componentes conexas. Um limiar menor deixaria o grafo quase completo; um maior deixaria muitos filmes isolados.

### Recomendação com BFS

1. Uma **BFS** começa ao mesmo tempo em todos os favoritos (várias origens) e vai até a profundidade 2.
2. Cada filme alcançado que não é favorito vira candidato. A BFS guarda a **distância** e o **pai** de cada filme, o que permite reconstruir o caminho (ex.: *O Senhor dos Anéis → O Retorno do Rei → Harry Potter e a Câmara Secreta*).
3. A afinidade do candidato é a média da similaridade de Jaccard com todos os favoritos.
4. A ordenação é por menor distância e depois por maior afinidade. Nos empates, os favoritos se alternam (rodízio) e, por último, vale a ordem alfabética.

As recomendações são limitadas às cinco melhores. Complexidade da BFS: **O(V + E)**.

### Grupos com DFS

`connected_components` executa uma **DFS** (recursiva) a partir de cada filme ainda não visitado. Cada DFS encontra uma componente conexa, isto é, um grupo de filmes ligados entre si por caminhos de filmes parecidos. A tabela mostra o grupo de cada recomendação, e a barra de status informa quantos grupos existem e em quantos deles estão os favoritos. Complexidade: **O(V + E)**.

### Ordem de maratona com ordenação topológica

A constante `WATCH_ORDER` descreve 26 franquias como arestas "assistir antes" (ex.: *O Poderoso Chefão → Parte II → Parte III*). Juntas elas formam um **grafo direcionado acíclico (DAG)**, implementado na classe `DirectedGraph`.

O método `topological_sort` usa **DFS com três cores**:
- **branco**: ainda não visitado;
- **cinza**: na pilha da recursão;
- **preto**: terminado.

A ordem final é a **pós-ordem invertida**. Encontrar um vizinho cinza significa que existe um ciclo, e nesse caso o método lança um erro. O Universo Marvel é um exemplo de DAG com ramificações (vários filmes levam a *Os Vingadores*), o que mostra que a ordem topológica nem sempre é única. Complexidade: **O(V + E)**.

## Base de filmes

A base (`MOVIES`, em `main.py`) tem 300 filmes:

- os 18 filmes originais do projeto;
- clássicos e filmes mais famosos, selecionados pelo número de artigos na Wikipédia;
- lançamentos de dezembro de 2024 a dezembro de 2026.

Os dados foram levantados no [Wikidata](https://www.wikidata.org/) e revisados manualmente (títulos em português do Brasil e no máximo 4 gêneros por filme). O programa não acessa a internet: a base fica gravada no código.

## Tecnologias utilizadas

- Python 3
- Tkinter para a interface gráfica
- Dataclasses do Python para representar filmes e recomendações
- Grafos com lista de adjacência, BFS, DFS, ordenação topológica e similaridade de Jaccard

## Requisitos

- Python 3.9 ou superior
- Tkinter instalado no sistema

O programa não utiliza bibliotecas externas.

### Observação sobre Tkinter

O Tkinter costuma acompanhar a instalação padrão do Python no Windows.

Em algumas distribuições Linux, pode ser necessário instalar o pacote do sistema. Exemplo para Ubuntu/Debian:

```bash
sudo apt install python3-tk
```

## Como executar

No terminal, dentro da pasta do projeto:

```bash
python main.py
```

No Windows, também é possível executar o arquivo pelo Python instalado ou utilizar:

```powershell
py main.py
```

## Como usar

1. Execute o programa.
2. Use o campo **Buscar filme…** ou marque **Só filmes com sequência** para encontrar títulos.
3. Clique nos filmes para marcá-los como favoritos (clique de novo para desmarcar).
4. Clique em **Encontrar recomendações**.
5. Consulte a tabela de recomendações e as abas **Grafo de similaridade** e **Ordem de maratona**.

## Estrutura do projeto

```text
.
├── README.md
└── main.py
```

## Apresentação

Vídeo da apresentação: em breve.
