# G16 - CineGraph

**Projeto de Estrutura de Dados e Algoritmos 2 (EDA 2)**

CineGraph é um recomendador demonstrativo de filmes desenvolvido em Python. A aplicação utiliza um grafo bipartido construído a partir da similaridade entre os gêneros dos filmes para sugerir títulos com base nas escolhas do usuário.

## Integrantes

| Matrícula | Integrante |
|:---------:|:-----------|
| 231012156 | Bryan |
| 222014910 | Pablo |

## Sobre o projeto

Cada filme é representado como um nó e as conexões são determinadas pela quantidade de gêneros compartilhados. Quando o usuário seleciona um ou mais favoritos, o programa calcula o grau de afinidade entre esses filmes e os demais títulos da coleção.

A interface gráfica permite:

- selecionar um ou mais filmes favoritos;
- visualizar recomendações em uma tabela;
- ver os gêneros em comum que justificam cada sugestão;
- visualizar os favoritos e as recomendações em um grafo de similaridade.

## Algoritmo de recomendação

O projeto usa a **similaridade de Jaccard** para comparar os conjuntos de gêneros de dois filmes:

\[
J(A,B) = \frac{|A \cap B|}{|A \cup B|}
\]

Para cada candidato que ainda não foi escolhido como favorito:

1. são comparados os gêneros do candidato com todos os filmes favoritos;
2. candidatos sem gêneros em comum são descartados;
3. calcula-se a média das similaridades com os favoritos;
4. os resultados são ordenados pela maior afinidade e, em caso de empate, pelo título.

As recomendações são limitadas às cinco melhores.

## Tecnologias utilizadas

- Python 3
- Tkinter para a interface gráfica
- Dataclasses do Python para representar filmes e recomendações
- Estruturas baseadas em grafos e similaridade de Jaccard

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
