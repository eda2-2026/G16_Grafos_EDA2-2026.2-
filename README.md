# G16 - CineGraph

**Projeto de Estrutura de Dados 2 (EDA 2)**

CineGraph é um recomendador demonstrativo de filmes desenvolvido em Python. A aplicação utiliza um grafo bipartido filme–gênero para sugerir títulos com base nas escolhas do usuário.

## Integrantes

| Matrícula | Integrante |
|:---------:|:-----------|
| 231012156 | Bryan |
| 222014910 | Pablo |

## Sobre o projeto

Filmes e gêneros são os nós de um grafo bipartido: cada filme se liga por arestas aos seus gêneros, e não existem arestas filme–filme nem gênero–gênero. Dois filmes são "parecidos" quando estão ligados por caminhos de dois saltos (filme → gênero → filme). Quando o usuário seleciona um ou mais favoritos, o programa percorre o grafo e calcula o grau de afinidade entre esses filmes e os demais títulos da coleção.

A interface gráfica permite:

- selecionar um ou mais filmes favoritos;
- visualizar recomendações em uma tabela;
- ver os gêneros em comum que justificam cada sugestão;
- visualizar os favoritos e as recomendações em um grafo de similaridade, com a porcentagem de similaridade em cada aresta.

## Estrutura de dados

O grafo é implementado na classe `BipartiteGraph` (`main.py`) com **lista de adjacência**: um dicionário que associa cada nó ao conjunto dos seus vizinhos. Cada nó é uma tupla `(tipo, nome)`, por exemplo `("filme", "Matrix")` ou `("gênero", "Ação")`. A função `build_genre_graph` monta o grafo a partir da coleção de filmes.

Operações disponíveis: inserção de nós e arestas (só entre partições diferentes), consulta de vizinhos, grau e busca em largura (BFS) com profundidade máxima.

## Algoritmo de recomendação

1. **Busca em largura (BFS)** a partir de todos os favoritos ao mesmo tempo, até a profundidade 2. Na distância 1 estão os gêneros dos favoritos e na distância 2 estão os outros filmes que compartilham pelo menos um gênero com eles: esses são os candidatos.
2. Para cada candidato, calcula-se a **similaridade de Jaccard** entre a vizinhança dele (seus gêneros) e a vizinhança de cada favorito:

$$
J(A,B) = \frac{|N(A) \cap N(B)|}{|N(A) \cup N(B)|}
$$

3. A afinidade do candidato é a média das similaridades com todos os favoritos.
4. Os resultados são ordenados pela maior afinidade e, em caso de empate, pelo título.

Os gêneros em comum mostrados na tabela são os nós intermediários dos caminhos de dois saltos entre o favorito e o candidato. As recomendações são limitadas às cinco melhores.

## Tecnologias utilizadas

- Python 3
- Tkinter para a interface gráfica
- Dataclasses do Python para representar filmes e recomendações
- Grafo bipartido com lista de adjacência, busca em largura (BFS) e similaridade de Jaccard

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
2. Selecione um ou mais títulos na lista de favoritos.
3. Clique em **Encontrar recomendações**.
4. Consulte a tabela com a afinidade, os gêneros em comum e o grafo gerado.

## Estrutura do projeto

```text
.
├── README.md
└── main.py
```

## Apresentação

Vídeo da apresentação: em breve.
