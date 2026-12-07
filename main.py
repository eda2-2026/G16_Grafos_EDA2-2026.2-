"""Recomendador demonstrativo de filmes usando um grafo de similaridade."""

from __future__ import annotations

import tkinter as tk
from collections import deque
from dataclasses import dataclass
from tkinter import ttk
from typing import Dict, Iterable, List, Sequence, Set, Tuple


@dataclass(frozen=True)
class Movie:
    title: str
    genres: Tuple[str, ...]


@dataclass(frozen=True)
class Recommendation:
    movie: Movie
    score: float
    reasons: Tuple[Tuple[str, Tuple[str, ...], float], ...]


MOVIES: Tuple[Movie, ...] = (
    Movie("Interestelar", ("Ficção científica", "Aventura", "Drama")),
    Movie("Matrix", ("Ficção científica", "Ação", "Thriller")),
    Movie("Duna", ("Ficção científica", "Aventura", "Drama")),
    Movie("A Origem", ("Ficção científica", "Ação", "Thriller")),
    Movie("Blade Runner 2049", ("Ficção científica", "Thriller", "Drama")),
    Movie("Gravidade", ("Ficção científica", "Thriller", "Drama")),
    Movie("Mad Max: Estrada da Fúria", ("Ação", "Aventura", "Ficção científica")),
    Movie("O Senhor dos Anéis", ("Fantasia", "Aventura", "Drama")),
    Movie("Harry Potter e a Pedra Filosofal", ("Fantasia", "Aventura", "Família")),
    Movie("Pantera Negra", ("Ação", "Aventura", "Ficção científica")),
    Movie("Parasita", ("Drama", "Thriller")),
    Movie("Whiplash", ("Drama", "Música")),
    Movie("Coco", ("Animação", "Família", "Música")),
    Movie("Divertida Mente", ("Animação", "Família", "Aventura")),
    Movie("Toy Story", ("Animação", "Família", "Aventura")),
    Movie("Entre Facas e Segredos", ("Mistério", "Comédia", "Drama")),
    Movie("Corra!", ("Thriller", "Terror", "Mistério")),
    Movie("John Wick", ("Ação", "Thriller")),
)


MOVIE = "filme"
GENRE = "gênero"
Node = Tuple[str, str]  # (tipo do nó, nome) — ex.: ("filme", "Matrix")


class BipartiteGraph:
    """Grafo bipartido não direcionado representado por lista de adjacência.

    As duas partições são os filmes e os gêneros. Só existem arestas
    filme–gênero, nunca filme–filme ou gênero–gênero.
    """

    def __init__(self) -> None:
        self.adjacency: Dict[Node, Set[Node]] = {}

    def add_node(self, node: Node) -> None:
        self.adjacency.setdefault(node, set())

    def add_edge(self, first: Node, second: Node) -> None:
        if first[0] == second[0]:
            raise ValueError("Arestas só podem ligar partições diferentes.")
        self.add_node(first)
        self.add_node(second)
        self.adjacency[first].add(second)
        self.adjacency[second].add(first)

    def neighbors(self, node: Node) -> Set[Node]:
        return self.adjacency.get(node, set())

    def has_node(self, node: Node) -> bool:
        return node in self.adjacency

    def degree(self, node: Node) -> int:
        return len(self.neighbors(node))

    def nodes_of(self, kind: str) -> List[Node]:
        return [node for node in self.adjacency if node[0] == kind]

    def bfs_distances(self, sources: Iterable[Node], max_depth: int) -> Dict[Node, int]:
        """Busca em largura a partir de várias origens, até ``max_depth`` saltos."""
        distances: Dict[Node, int] = {}
        queue: deque = deque()
        for source in sources:
            if self.has_node(source) and source not in distances:
                distances[source] = 0
                queue.append(source)

        while queue:
            current = queue.popleft()
            if distances[current] == max_depth:
                continue
            for neighbor in self.neighbors(current):
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)
        return distances


def build_genre_graph(movies: Sequence[Movie]) -> BipartiteGraph:
    """Monta o grafo bipartido filme–gênero a partir da coleção de filmes."""
    graph = BipartiteGraph()
    for movie in movies:
        movie_node = (MOVIE, movie.title)
        graph.add_node(movie_node)
        for genre in movie.genres:
            graph.add_edge(movie_node, (GENRE, genre))
    return graph


def genre_similarity(graph: BipartiteGraph, first: str, second: str) -> float:
    """Similaridade de Jaccard entre as vizinhanças (gêneros) de dois filmes."""
    first_genres = graph.neighbors((MOVIE, first))
    second_genres = graph.neighbors((MOVIE, second))
    union = first_genres | second_genres
    if not union:
        return 0.0
    return len(first_genres & second_genres) / len(union)


def shared_genres(graph: BipartiteGraph, first: str, second: str) -> Tuple[str, ...]:
    """Gêneros que ligam dois filmes por um caminho de dois saltos."""
    common = graph.neighbors((MOVIE, first)) & graph.neighbors((MOVIE, second))
    return tuple(sorted(name for _kind, name in common))


def recommend_movies(
    graph: BipartiteGraph,
    favorite_titles: Iterable[str],
    limit: int = 5,
) -> List[Recommendation]:
    """Recomenda filmes a dois saltos dos favoritos no grafo filme–gênero.

    1. BFS a partir dos favoritos até profundidade 2
       (favorito → gênero → outro filme);
    2. cada filme alcançado na distância 2 é um candidato;
    3. a afinidade é a média da similaridade de Jaccard com os favoritos.
    """
    if limit < 1:
        raise ValueError("O limite de recomendações deve ser maior que zero.")

    favorites = [
        title
        for title in dict.fromkeys(favorite_titles)
        if graph.has_node((MOVIE, title))
    ]
    if not favorites:
        return []

    distances = graph.bfs_distances(((MOVIE, title) for title in favorites), 2)
    candidates = [
        node[1]
        for node, distance in distances.items()
        if node[0] == MOVIE and distance == 2
    ]

    recommendations: List[Recommendation] = []
    for candidate in candidates:
        connections = []
        for favorite in favorites:
            similarity = genre_similarity(graph, favorite, candidate)
            if similarity > 0:
                connections.append(
                    (favorite, shared_genres(graph, favorite, candidate), similarity)
                )

        score = sum(connection[2] for connection in connections) / len(favorites)
        movie = Movie(
            candidate,
            tuple(sorted(name for _kind, name in graph.neighbors((MOVIE, candidate)))),
        )
        recommendations.append(Recommendation(movie, score, tuple(connections)))

    recommendations.sort(key=lambda result: (-result.score, result.movie.title.casefold()))
    return recommendations[:limit]


class MovieRecommenderApp:
    BACKGROUND = "#11141c"
    PANEL = "#1a1f2b"
    PANEL_LIGHT = "#222938"
    BORDER = "#30394a"
    TEXT = "#eef2f8"
    MUTED = "#a1adbf"
    ACCENT = "#8b7cff"
    GREEN = "#64d6a5"

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("CineGraph — Recomendador de filmes")
        self.root.geometry("1120x790")
        self.root.minsize(900, 650)
        self.root.configure(bg=self.BACKGROUND)
        self.graph = build_genre_graph(MOVIES)
        self.current_favorites: List[str] = []
        self.current_recommendations: List[Recommendation] = []
        self._configure_styles()
        self._build_interface()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=self.PANEL,
            fieldbackground=self.PANEL,
            foreground=self.TEXT,
            rowheight=31,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=self.PANEL_LIGHT,
            foreground=self.MUTED,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Treeview",
            background=[("selected", "#39345e")],
            foreground=[("selected", self.TEXT)],
        )
        style.configure(
            "Vertical.TScrollbar",
            background=self.PANEL_LIGHT,
            troughcolor=self.PANEL,
            bordercolor=self.PANEL,
            arrowcolor=self.MUTED,
        )

    def _build_interface(self) -> None:
        outer = tk.Frame(self.root, bg=self.BACKGROUND, padx=24, pady=20)
        outer.pack(fill="both", expand=True)
        outer.grid_columnconfigure(1, weight=1)
        outer.grid_rowconfigure(1, weight=1)

        header = tk.Frame(outer, bg=self.BACKGROUND)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 18))
        tk.Label(
            header,
            text="◈",
            fg=self.ACCENT,
            bg=self.BACKGROUND,
            font=("Segoe UI Symbol", 28, "bold"),
        ).pack(side="left", padx=(0, 12))
        title_block = tk.Frame(header, bg=self.BACKGROUND)
        title_block.pack(side="left")
        tk.Label(
            title_block,
            text="CineGraph",
            fg=self.TEXT,
            bg=self.BACKGROUND,
            font=("Segoe UI", 21, "bold"),
        ).pack(anchor="w")

        self._build_favorites_panel(outer)
        self._build_results_panel(outer)

    def _build_favorites_panel(self, parent: tk.Widget) -> None:
        panel = tk.Frame(
            parent,
            bg=self.PANEL,
            highlightbackground=self.BORDER,
            highlightthickness=1,
            padx=15,
            pady=15,
            width=300,
        )
        panel.grid(row=1, column=0, sticky="ns", padx=(0, 16))
        panel.grid_propagate(False)
        panel.grid_rowconfigure(2, weight=1)

        tk.Label(
            panel,
            text="Seus filmes favoritos",
            fg=self.TEXT,
            bg=self.PANEL,
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            panel,
            text="Selecione um ou mais filmes para começar.",
            fg=self.MUTED,
            bg=self.PANEL,
            font=("Segoe UI", 9),
            wraplength=250,
            justify="left",
        ).grid(row=1, column=0, sticky="w", pady=(5, 12))

        list_frame = tk.Frame(panel, bg=self.PANEL)
        list_frame.grid(row=2, column=0, sticky="nsew")
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        self.movie_list = tk.Listbox(
            list_frame,
            selectmode=tk.EXTENDED,
            exportselection=False,
            bg="#131822",
            fg=self.TEXT,
            selectbackground="#51489b",
            selectforeground="#ffffff",
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.BORDER,
            font=("Segoe UI", 9),
            activestyle="none",
        )
        scrollbar = ttk.Scrollbar(
            list_frame, orient="vertical", command=self.movie_list.yview
        )
        self.movie_list.configure(yscrollcommand=scrollbar.set)
        self.movie_list.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        for movie in MOVIES:
            self.movie_list.insert(tk.END, movie.title)

        self.recommend_button = tk.Button(
            panel,
            text="Encontrar recomendações",
            command=self._update_recommendations,
            bg="#675bd0",
            activebackground="#786ce0",
            fg="#ffffff",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            padx=12,
            pady=10,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        )
        self.recommend_button.grid(row=3, column=0, sticky="ew", pady=(14, 8))
        tk.Label(
            panel,
            text="O exemplo usa gêneros como relações entre filmes.\n"
            "Nenhum dado é enviado ou salvo.",
            fg=self.MUTED,
            bg=self.PANEL,
            font=("Segoe UI", 8),
            justify="left",
        ).grid(row=4, column=0, sticky="w")

    def _build_results_panel(self, parent: tk.Widget) -> None:
        content = tk.Frame(parent, bg=self.BACKGROUND)
        content.grid(row=1, column=1, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(2, weight=1)

        tk.Label(
            content,
            text="Recomendações",
            fg=self.TEXT,
            bg=self.BACKGROUND,
            font=("Segoe UI", 13, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        table_frame = tk.Frame(
            content,
            bg=self.PANEL,
            highlightbackground=self.BORDER,
            highlightthickness=1,
        )
        table_frame.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        table_frame.grid_columnconfigure(0, weight=1)
        self.results = ttk.Treeview(
            table_frame,
            columns=("score", "reason"),
            show="tree headings",
            height=6,
        )
        self.results.heading("#0", text="Filme")
        self.results.heading("score", text="Afinidade")
        self.results.heading("reason", text="Conexão encontrada")
        self.results.column("#0", width=205, minwidth=140)
        self.results.column("score", width=85, minwidth=75, anchor="center")
        self.results.column("reason", width=310, minwidth=180)
        self.results.grid(row=0, column=0, sticky="ew")
        table_scroll = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.results.yview
        )
        self.results.configure(yscrollcommand=table_scroll.set)
        table_scroll.grid(row=0, column=1, sticky="ns")

        graph_panel = tk.Frame(
            content,
            bg=self.PANEL,
            highlightbackground=self.BORDER,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        graph_panel.grid(row=2, column=0, sticky="nsew")
        graph_panel.grid_columnconfigure(0, weight=1)
        graph_panel.grid_rowconfigure(1, weight=1)
        graph_header = tk.Frame(graph_panel, bg=self.PANEL)
        graph_header.grid(row=0, column=0, sticky="ew", pady=(0, 7))
        tk.Label(
            graph_header,
            text="Grafo de similaridade",
            fg=self.TEXT,
            bg=self.PANEL,
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left")

        self.graph_canvas = tk.Canvas(
            graph_panel,
            height=300,
            bg="#141923",
            highlightthickness=0,
        )
        self.graph_canvas.grid(row=1, column=0, sticky="nsew")
        graph_scroll = ttk.Scrollbar(
            graph_panel, orient="vertical", command=self.graph_canvas.yview
        )
        graph_scroll.grid(row=1, column=1, sticky="ns")
        self.graph_canvas.configure(yscrollcommand=graph_scroll.set)
        self.graph_canvas.bind("<Configure>", self._redraw_graph)
        self.status = tk.Label(
            content,
            text="Selecione seus favoritos para ver recomendações.",
            fg=self.MUTED,
            bg=self.BACKGROUND,
            font=("Segoe UI", 9),
            anchor="w",
        )
        self.status.grid(row=3, column=0, sticky="ew", pady=(9, 0))

    def _update_recommendations(self) -> None:
        selected = [
            self.movie_list.get(index) for index in self.movie_list.curselection()
        ]
        if not selected:
            for row_id in self.results.get_children():
                self.results.delete(row_id)
            self.current_favorites = []
            self.current_recommendations = []
            self._draw_empty_graph()
            self.status.configure(
                text="Selecione pelo menos um filme favorito.", fg="#ffca75"
            )
            return

        self.current_favorites = selected
        self.current_recommendations = recommend_movies(self.graph, selected, limit=5)
        for row_id in self.results.get_children():
            self.results.delete(row_id)
        for item in self.current_recommendations:
            favorite_names = [connection[0] for connection in item.reasons]
            genres = sorted(
                {
                    genre
                    for connection in item.reasons
                    for genre in connection[1]
                }
            )
            reason = "Gêneros em comum: " + ", ".join(genres)
            if len(favorite_names) > 1:
                reason += " • conecta a " + str(len(favorite_names)) + " favoritos"
            self.results.insert(
                "",
                tk.END,
                text=item.movie.title,
                values=(f"{item.score:.0%}", reason),
            )

        if self.current_recommendations:
            self.status.configure(
                text=f"{len(self.current_recommendations)} recomendações ordenadas "
                "pela força das conexões com seus favoritos.",
                fg=self.GREEN,
            )
        else:
            self.status.configure(
                text="Não foram encontrados filmes com gêneros em comum.",
                fg="#ffca75",
            )
        self._draw_graph()

    def _redraw_graph(self, _event: tk.Event) -> None:
        self._draw_graph()

    def _draw_empty_graph(self) -> None:
        canvas = self.graph_canvas
        canvas.delete("all")
        width = max(canvas.winfo_width(), 420)
        canvas.create_text(
            width / 2,
            125,
            text="Escolha filmes favoritos para construir o grafo",
            fill=self.MUTED,
            font=("Segoe UI", 10),
        )

    def _draw_graph(self) -> None:
        canvas = self.graph_canvas
        canvas.delete("all")
        favorites = self.current_favorites
        recommendations = self.current_recommendations
        if not favorites or not recommendations:
            self._draw_empty_graph()
            return

        width = max(canvas.winfo_width(), 500)
        height = max(canvas.winfo_height(), 280)
        left_x = 18
        card_width = min(205, max(155, width // 3))
        right_x = width - card_width - 18
        node_height = 30
        top = 38
        row_gap = 38
        favorite_positions: Dict[str, Tuple[float, float]] = {}
        recommendation_positions: Dict[str, Tuple[float, float]] = {}

        canvas.create_text(
            left_x,
            16,
            text="FAVORITOS",
            fill=self.GREEN,
            anchor="w",
            font=("Segoe UI", 8, "bold"),
        )
        canvas.create_text(
            right_x,
            16,
            text="RECOMENDAÇÕES",
            fill=self.ACCENT,
            anchor="w",
            font=("Segoe UI", 8, "bold"),
        )

        for index, title in enumerate(favorites):
            y = top + index * row_gap
            favorite_positions[title] = (left_x, y)
        for index, item in enumerate(recommendations):
            y = top + index * row_gap
            recommendation_positions[item.movie.title] = (right_x, y)

        edge_labels: List[Tuple[float, float, str]] = []
        for item in recommendations:
            rec_x, rec_y = recommendation_positions[item.movie.title]
            for favorite_title, _shared, similarity in item.reasons:
                if favorite_title not in favorite_positions:
                    continue
                fav_x, fav_y = favorite_positions[favorite_title]
                start_x = fav_x + card_width
                start_y = fav_y + node_height / 2
                end_x = rec_x
                end_y = rec_y + node_height / 2
                canvas.create_line(
                    start_x,
                    start_y,
                    end_x,
                    end_y,
                    fill="#7770b5",
                    width=1 + similarity * 4,
                )
                edge_labels.append(
                    (
                        (start_x + end_x) / 2,
                        (start_y + end_y) / 2,
                        f"{similarity:.0%}",
                    )
                )

        for x, y, text in edge_labels:
            self._draw_edge_label(x, y, text)

        for title, (x, y) in favorite_positions.items():
            self._draw_node(x, y, card_width, node_height, title, self.GREEN)
        for title, (x, y) in recommendation_positions.items():
            self._draw_node(x, y, card_width, node_height, title, self.ACCENT)

        needed_height = top + max(len(favorites), len(recommendations)) * row_gap + 18
        if needed_height > height:
            canvas.configure(scrollregion=(0, 0, width, needed_height))
        else:
            canvas.configure(scrollregion=(0, 0, width, height))

    def _draw_edge_label(self, x: float, y: float, text: str) -> None:
        canvas = self.graph_canvas
        label = canvas.create_text(
            x, y, text=text, fill=self.TEXT, font=("Segoe UI", 7, "bold")
        )
        x1, y1, x2, y2 = canvas.bbox(label)
        background = canvas.create_rectangle(
            x1 - 3, y1 - 1, x2 + 3, y2 + 1, fill="#141923", outline="#7770b5"
        )
        canvas.tag_lower(background, label)

    def _draw_node(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        title: str,
        color: str,
    ) -> None:
        canvas = self.graph_canvas
        canvas.create_rectangle(
            x,
            y,
            x + width,
            y + height,
            fill="#222938",
            outline=color,
            width=1,
        )
        canvas.create_oval(
            x + 8,
            y + 11,
            x + 16,
            y + 19,
            fill=color,
            outline=color,
        )
        max_chars = max(13, int((width - 34) / 7))
        label = title if len(title) <= max_chars else title[: max_chars - 1] + "…"
        canvas.create_text(
            x + 23,
            y + height / 2,
            text=label,
            fill=self.TEXT,
            anchor="w",
            font=("Segoe UI", 8),
        )


def main() -> None:
    root = tk.Tk()
    MovieRecommenderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
