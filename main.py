"""Recomendador demonstrativo de filmes usando grafos (BFS, DFS e ordenação topológica)."""

from __future__ import annotations

import tkinter as tk
import unicodedata
from collections import deque
from dataclasses import dataclass
from tkinter import ttk
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple


@dataclass(frozen=True)
class Movie:
    title: str
    genres: Tuple[str, ...]


@dataclass(frozen=True)
class Recommendation:
    movie: Movie
    score: float
    reasons: Tuple[Tuple[str, Tuple[str, ...], float], ...]
    distance: int = 1
    path: Tuple[str, ...] = ()


MOVIES: Tuple[Movie, ...] = (
    # Base original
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
    # Clássicos e filmes mais famosos (mais artigos na Wikipédia, via Wikidata)
    Movie("Madagascar", ("Animação", "Comédia", "Aventura", "Família")),
    Movie("Titanic", ("Drama", "Romance", "Histórico")),
    Movie("Forrest Gump: O Contador de Histórias", ("Comédia", "Drama", "Romance")),
    Movie("O Cão e a Raposa", ("Animação", "Comédia", "Drama", "Família")),
    Movie("O Poderoso Chefão", ("Crime", "Drama")),
    Movie("O Rei Leão", ("Animação", "Música", "Aventura", "Drama")),
    Movie("Avatar", ("Ficção científica", "Aventura", "Ação")),
    Movie("Branca de Neve e os Sete Anões", ("Animação", "Fantasia", "Música", "Romance")),
    Movie("A Pequena Sereia", ("Animação", "Fantasia", "Música", "Romance")),
    Movie("Bambi", ("Animação", "Fantasia", "Música", "Drama")),
    Movie("Shrek", ("Animação", "Fantasia", "Comédia", "Aventura")),
    Movie("Frozen: Uma Aventura Congelante", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Dumbo", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Gladiador", ("Ação", "Aventura", "Drama", "Histórico")),
    Movie("Pulp Fiction: Tempo de Violência", ("Crime", "Comédia", "Drama", "Thriller")),
    Movie("Casablanca", ("Guerra", "Drama", "Crime", "Romance")),
    Movie("Batman: O Cavaleiro das Trevas", ("Ação", "Drama", "Thriller", "Crime")),
    Movie("Um Sonho de Liberdade", ("Drama", "Crime")),
    Movie("Aladdin", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Cinderela", ("Animação", "Fantasia", "Música", "Romance")),
    Movie("De Volta para o Futuro", ("Ficção científica", "Comédia", "Aventura", "Drama")),
    Movie("O Silêncio dos Inocentes", ("Terror", "Drama", "Thriller", "Crime")),
    Movie("Clube da Luta", ("Drama", "Thriller")),
    Movie("A Lista de Schindler", ("Guerra", "Drama", "Biografia", "Histórico")),
    Movie("A Dama e o Vagabundo", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("O Exterminador do Futuro", ("Ficção científica", "Ação", "Thriller")),
    Movie("A Bela e a Fera", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Oliver e Seus Companheiros", ("Animação", "Música", "Comédia", "Aventura")),
    Movie("Jurassic Park: O Parque dos Dinossauros", ("Ficção científica", "Ação", "Aventura", "Thriller")),
    Movie("Pinóquio", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("V de Vingança", ("Ficção científica", "Ação", "Drama", "Thriller")),
    Movie("E o Vento Levou", ("Drama", "Romance", "Guerra", "Histórico")),
    Movie("Star Wars: Episódio IV – Uma Nova Esperança", ("Ficção científica", "Ação", "Aventura", "Drama")),
    Movie("Bernardo e Bianca", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("WALL·E", ("Animação", "Ficção científica", "Comédia", "Aventura")),
    Movie("Zootopia: Essa Cidade é o Bicho", ("Animação", "Aventura", "Comédia", "Crime")),
    Movie("Os Vingadores", ("Ação", "Aventura", "Ficção científica")),
    Movie("Três Homens em Conflito", ("Faroeste", "Aventura")),
    Movie("Harry Potter e a Câmara Secreta", ("Fantasia", "Aventura", "Família")),
    Movie("101 Dálmatas", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Mogli: O Menino Lobo", ("Animação", "Música", "Comédia")),
    Movie("Encanto", ("Animação", "Fantasia", "Música")),
    Movie("O Senhor dos Anéis: O Retorno do Rei", ("Fantasia", "Aventura")),
    Movie("Coração Valente", ("Guerra", "Ação", "Drama", "Biografia")),
    Movie("O Exterminador do Futuro 2: O Julgamento Final", ("Ficção científica", "Ação", "Thriller")),
    Movie("Procurando Nemo", ("Animação", "Comédia", "Aventura", "Família")),
    Movie("Enrolados", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Piratas do Caribe: A Maldição do Pérola Negra", ("Fantasia", "Comédia", "Ação", "Aventura")),
    Movie("Star Wars: Episódio I – A Ameaça Fantasma", ("Ficção científica", "Fantasia", "Ação", "Aventura")),
    Movie("Vingadores: Ultimato", ("Ação", "Aventura", "Ficção científica")),
    Movie("A Bela Adormecida", ("Animação", "Fantasia", "Música", "Família")),
    Movie("Harry Potter e o Cálice de Fogo", ("Fantasia", "Aventura", "Família")),
    Movie("Harry Potter e o Prisioneiro de Azkaban", ("Fantasia", "Aventura", "Família")),
    Movie("2001: Uma Odisseia no Espaço", ("Ficção científica", "Aventura", "Mistério")),
    Movie("Quem Quer Ser um Milionário?", ("Drama", "Crime", "Romance")),
    Movie("Ratatouille", ("Animação", "Comédia", "Drama")),
    Movie("Moana: Um Mar de Aventuras", ("Animação", "Música", "Comédia", "Ação")),
    Movie("Harry Potter e a Ordem da Fênix", ("Fantasia", "Aventura", "Família")),
    Movie("Harry Potter e o Enigma do Príncipe", ("Fantasia", "Aventura", "Família")),
    Movie("Toy Story 2", ("Animação", "Fantasia", "Comédia")),
    Movie("O Senhor dos Anéis: As Duas Torres", ("Fantasia", "Ação", "Aventura")),
    Movie("Monstros S.A.", ("Animação", "Comédia", "Família", "Fantasia")),
    Movie("Uma Mente Brilhante", ("Drama", "Biografia")),
    Movie("O Resgate do Soldado Ryan", ("Guerra", "Ação", "Drama")),
    Movie("Robin Hood", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Kung Fu Panda", ("Animação", "Comédia", "Ação", "Aventura")),
    Movie("Mulan", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Star Wars: Episódio III – A Vingança dos Sith", ("Ficção científica", "Fantasia", "Ação", "Aventura")),
    Movie("O Poderoso Chefão: Parte II", ("Crime", "Drama")),
    Movie("Sociedade dos Poetas Mortos", ("Drama",)),
    Movie("Vingadores: Guerra Infinita", ("Ficção científica", "Ação", "Aventura")),
    Movie("Toy Story 3", ("Animação", "Comédia", "Drama")),
    Movie("Piratas do Caribe: No Fim do Mundo", ("Fantasia", "Comédia", "Ação", "Aventura")),
    Movie("Apocalypse Now", ("Guerra", "Drama")),
    Movie("Blade Runner: O Caçador de Androides", ("Ficção científica", "Ação", "Drama", "Thriller")),
    Movie("O Segredo de Brokeback Mountain", ("Drama", "Romance")),
    Movie("Batman Begins", ("Ação", "Aventura", "Drama", "Thriller")),
    Movie("Up: Altas Aventuras", ("Animação", "Fantasia", "Comédia", "Aventura")),
    Movie("Anastasia", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Cidadão Kane", ("Drama", "Mistério", "Biografia")),
    Movie("Star Wars: Episódio V – O Império Contra-Ataca", ("Ficção científica", "Fantasia", "Ação", "Aventura")),
    Movie("Homem de Ferro", ("Ficção científica", "Ação", "Aventura")),
    Movie("Alien: O Oitavo Passageiro", ("Ficção científica", "Terror", "Thriller")),
    Movie("Homem-Aranha", ("Ficção científica", "Ação", "Drama")),
    Movie("Piratas do Caribe: O Baú da Morte", ("Fantasia", "Comédia", "Ação", "Aventura")),
    Movie("Os Incríveis", ("Animação", "Ação", "Aventura", "Família")),
    Movie("Star Wars: Episódio VI – O Retorno de Jedi", ("Ficção científica", "Fantasia", "Ação", "Aventura")),
    Movie("300", ("Guerra", "Ação", "Drama", "Histórico")),
    Movie("Harry Potter e as Relíquias da Morte: Parte 1", ("Fantasia", "Ação", "Aventura")),
    Movie("Hércules", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Fantasia", ("Animação", "Fantasia", "Música")),
    Movie("Operação Big Hero", ("Animação", "Ficção científica", "Fantasia", "Comédia")),
    Movie("Esqueceram de Mim", ("Comédia", "Aventura", "Família")),
    Movie("Star Wars: Episódio II – Ataque dos Clones", ("Ficção científica", "Fantasia", "Ação", "Aventura")),
    Movie("Vingadores: Era de Ultron", ("Ficção científica", "Ação")),
    Movie("A Era do Gelo", ("Animação", "Fantasia", "Comédia", "Aventura")),
    Movie("Carros", ("Animação", "Comédia")),
    Movie("Aristogatas", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Quanto Mais Quente Melhor", ("Música", "Comédia", "Drama", "Crime")),
    Movie("O Grande Ditador", ("Guerra", "Comédia", "Drama")),
    Movie("Harry Potter e as Relíquias da Morte: Parte 2", ("Fantasia", "Aventura")),
    Movie("Os Infiltrados", ("Drama", "Thriller", "Crime", "Mistério")),
    Movie("Oppenheimer", ("Drama", "Thriller", "Biografia", "Histórico")),
    Movie("A Princesa e o Sapo", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Beleza Americana", ("Comédia", "Drama")),
    Movie("A Vida É Bela", ("Comédia", "Drama")),
    Movie("Bastardos Inglórios", ("Guerra", "Drama", "Aventura")),
    Movie("Os Caçadores da Arca Perdida", ("Ação", "Aventura")),
    Movie("Taxi Driver: Motorista de Táxi", ("Crime", "Drama", "Thriller")),
    Movie("007: Operação Skyfall", ("Ação", "Thriller")),
    Movie("Onde os Fracos Não Têm Vez", ("Crime", "Thriller", "Faroeste", "Drama")),
    Movie("À Espera de um Milagre", ("Fantasia", "Drama")),
    Movie("O Discurso do Rei", ("Drama", "Biografia", "Histórico")),
    Movie("Capitão América: O Primeiro Vingador", ("Ficção científica", "Guerra", "Ação", "Aventura")),
    Movie("O Grande Truque", ("Fantasia", "Drama", "Thriller", "Mistério")),
    Movie("Duro de Matar", ("Ação", "Thriller")),
    Movie("Thor", ("Ficção científica", "Fantasia", "Ação", "Aventura")),
    Movie("Lawrence da Arábia", ("Guerra", "Aventura", "Drama", "Biografia")),
    Movie("O Pianista", ("Guerra", "Música", "Drama", "Biografia")),
    Movie("O Fabuloso Destino de Amélie Poulain", ("Comédia", "Drama", "Romance")),
    Movie("Psicose", ("Terror", "Drama", "Thriller", "Crime")),
    Movie("Um Estranho no Ninho", ("Drama", "Comédia")),
    Movie("Ben-Hur", ("Ação", "Drama", "Histórico")),
    Movie("12 Anos de Escravidão", ("Drama", "Biografia")),
    Movie("Valente", ("Animação", "Fantasia", "Comédia", "Drama")),
    Movie("Coringa", ("Drama", "Thriller", "Crime")),
    Movie("Alice no País das Maravilhas", ("Animação", "Fantasia", "Música", "Aventura")),
    Movie("Tarzan", ("Animação", "Música", "Comédia", "Aventura")),
    Movie("O Corcunda de Notre Dame", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Irmão Urso", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("12 Homens e uma Sentença", ("Drama",)),
    Movie("O Poderoso Chefão: Parte III", ("Crime", "Drama")),
    Movie("Prenda-me Se For Capaz", ("Comédia", "Drama", "Crime", "Biografia")),
    Movie("007 Contra o Satânico Dr. No", ("Ação", "Aventura", "Thriller")),
    Movie("Peter Pan", ("Animação", "Fantasia", "Música", "Família")),
    Movie("Toy Story 4", ("Animação", "Fantasia", "Comédia", "Ação")),
    Movie("Star Wars: O Despertar da Força", ("Ficção científica", "Fantasia", "Ação", "Aventura")),
    Movie("Rain Man", ("Comédia", "Drama")),
    Movie("O Hobbit: Uma Jornada Inesperada", ("Fantasia", "Ação", "Aventura")),
    Movie("O Iluminado", ("Terror", "Drama", "Thriller", "Mistério")),
    Movie("Troia", ("Guerra", "Ação", "Drama")),
    Movie("O Lobo de Wall Street", ("Biografia", "Comédia", "Crime")),
    Movie("La La Land: Cantando Estações", ("Música", "Comédia", "Drama", "Romance")),
    Movie("Homem-Aranha: De Volta ao Lar", ("Ação", "Aventura", "Ficção científica")),
    Movie("Detona Ralph", ("Animação", "Ficção científica", "Fantasia", "Comédia")),
    Movie("Os Simpsons: O Filme", ("Animação", "Comédia", "Ação", "Aventura")),
    Movie("Frozen 2", ("Animação", "Fantasia", "Música", "Aventura")),
    Movie("Piratas do Caribe: Navegando em Águas Misteriosas", ("Fantasia", "Ação", "Aventura", "Comédia")),
    Movie("Os Sete Samurais", ("Ação", "Aventura", "Drama", "Histórico")),
    Movie("A Rede Social", ("Drama", "Biografia")),
    Movie("Homem de Ferro 2", ("Ficção científica", "Ação", "Aventura")),
    Movie("Crepúsculo", ("Fantasia", "Terror", "Ação", "Drama")),
    Movie("Madagascar 2: A Grande Escapada", ("Animação", "Comédia", "Família")),
    Movie("Jogos Vorazes", ("Ficção científica", "Fantasia", "Ação", "Aventura")),
    Movie("Doutor Estranho", ("Ficção científica", "Fantasia", "Ação", "Aventura")),
    Movie("Meu Malvado Favorito", ("Animação", "Comédia", "Família")),
    Movie("De Volta para o Futuro: Parte II", ("Ficção científica", "Comédia", "Drama")),
    Movie("Guardiões da Galáxia", ("Ficção científica", "Comédia", "Ação", "Crime")),
    Movie("A Era do Gelo 3", ("Animação", "Fantasia", "Comédia", "Aventura")),
    Movie("Batman: O Cavaleiro das Trevas Ressurge", ("Ação", "Drama", "Thriller", "Crime")),
    Movie("Homem de Ferro 3", ("Ficção científica", "Comédia", "Ação", "Aventura")),
    Movie("007: Cassino Royale", ("Ação", "Aventura", "Thriller", "Crime")),
    Movie("Capitão América 2: O Soldado Invernal", ("Ficção científica", "Ação", "Aventura")),
    Movie("Avatar: O Caminho da Água", ("Ficção científica", "Aventura", "Ação")),
    Movie("007 Contra Spectre", ("Ação", "Aventura", "Thriller")),
    Movie("Capitão América: Guerra Civil", ("Ação", "Aventura", "Ficção científica")),
    Movie("Thor: Ragnarok", ("Ficção científica", "Fantasia", "Comédia", "Ação")),
    Movie("Shrek 2", ("Animação", "Fantasia", "Comédia", "Ação")),
    Movie("Homem-Aranha 2", ("Ficção científica", "Ação", "Drama", "Thriller")),
    Movie("Indiana Jones e o Templo da Perdição", ("Ação", "Aventura")),
    Movie("O Hobbit: A Desolação de Smaug", ("Fantasia", "Ação", "Aventura")),
    Movie("Homem-Aranha: Longe de Casa", ("Ficção científica", "Ação", "Aventura")),
    Movie("Homem-Aranha: Sem Volta para Casa", ("Ficção científica", "Ação", "Aventura")),
    Movie("A Era do Gelo 2", ("Animação", "Fantasia", "Comédia", "Aventura")),
    Movie("Minions", ("Animação", "Comédia", "Crime", "Família")),
    # Lançamentos recentes (dez/2024 a dez/2026, via Wikidata)
    Movie("A Odisseia", ("Fantasia", "Ação", "Aventura", "Histórico")),
    Movie("Zootopia 2", ("Animação", "Comédia", "Aventura", "Crime")),
    Movie("Avatar: Fogo e Cinzas", ("Ficção científica", "Ação")),
    Movie("Homem-Aranha: Um Novo Dia", ("Ação", "Aventura", "Ficção científica")),
    Movie("Guerreiras do K-Pop", ("Animação", "Fantasia", "Música", "Ação")),
    Movie("Uma Batalha Após a Outra", ("Comédia", "Ação", "Drama", "Thriller")),
    Movie("Um Filme Minecraft", ("Fantasia", "Comédia", "Ação", "Aventura")),
    Movie("Superman", ("Ficção científica", "Fantasia", "Ação", "Aventura")),
    Movie("Obsessão", ("Terror", "Thriller")),
    Movie("Toy Story 5", ("Animação", "Comédia", "Aventura", "Família")),
    Movie("Super Mario Galaxy: O Filme", ("Animação", "Comédia", "Aventura")),
    Movie("Capitão América: Admirável Mundo Novo", ("Ficção científica", "Ação", "Aventura")),
    Movie("Quarteto Fantástico: Primeiros Passos", ("Ficção científica", "Ação", "Aventura")),
    Movie("Sonic 3: O Filme", ("Animação", "Ficção científica", "Comédia", "Ação")),
    Movie("Missão: Impossível - O Acerto Final", ("Ação", "Thriller")),
    Movie("Devoradores de Estrelas", ("Ficção científica", "Ação", "Aventura")),
    Movie("Thunderbolts*", ("Ficção científica", "Ação", "Aventura", "Crime")),
    Movie("Pecadores", ("Fantasia", "Terror", "Drama", "Thriller")),
    Movie("Branca de Neve", ("Fantasia", "Música", "Aventura", "Drama")),
    Movie("F1: O Filme", ("Ação", "Drama", "Esporte")),
    Movie("Michael", ("Música", "Drama", "Biografia")),
    Movie("Jurassic World: Recomeço", ("Ficção científica", "Ação", "Aventura", "Drama")),
    Movie("Minions & Monstros", ("Animação", "Comédia", "Família")),
    Movie("Extermínio 3: A Evolução", ("Ficção científica", "Terror", "Thriller")),
    Movie("Backrooms: Um Não-Lugar", ("Ficção científica", "Terror", "Aventura", "Mistério")),
    Movie("Valor Sentimental", ("Comédia", "Drama")),
    Movie("Como Treinar o Seu Dragão", ("Fantasia", "Aventura", "Ação", "Família")),
    Movie("Elio", ("Animação", "Ficção científica", "Fantasia", "Aventura")),
    Movie("Mufasa: O Rei Leão", ("Animação", "Música", "Aventura", "Drama")),
    Movie("Bailarina", ("Ação", "Thriller", "Crime")),
    Movie("Frankenstein", ("Ficção científica", "Terror", "Aventura", "Drama")),
    Movie("Sonhos de Trem", ("Drama", "Histórico")),
    Movie("A Hora do Mal", ("Terror", "Drama", "Thriller", "Mistério")),
    Movie("Smurfs", ("Animação", "Fantasia", "Música", "Comédia")),
    Movie("Lilo & Stitch (2025)", ("Ficção científica", "Comédia", "Família", "Drama")),
    Movie("Mickey 17", ("Ficção científica", "Comédia", "Ação", "Aventura")),
    Movie("Hamnet", ("Drama", "Biografia", "Histórico")),
    Movie("Bugonia", ("Ficção científica", "Comédia", "Thriller")),
    Movie("Kraven, o Caçador", ("Ficção científica", "Ação")),
    Movie("Supergirl", ("Ação", "Aventura", "Ficção científica")),
    Movie("Dia D", ("Ficção científica", "Drama", "Thriller")),
    Movie("Bob Esponja: Em Busca da Calça Quadrada", ("Animação", "Fantasia", "Comédia", "Aventura")),
    Movie("Hoppers", ("Animação", "Ficção científica", "Comédia", "Ação")),
    Movie("Wicked: Parte 2", ("Fantasia", "Música")),
    Movie("Um Completo Desconhecido", ("Música", "Drama", "Biografia")),
    Movie("O Diabo Veste Prada 2", ("Comédia", "Drama")),
    Movie("O Homem-Cão", ("Animação", "Comédia", "Ação")),
    Movie("Foi Apenas um Acidente", ("Drama",)),
    Movie("Tron: Ares", ("Ficção científica", "Ação", "Aventura")),
    Movie("Ne Zha 2", ("Animação", "Fantasia", "Ação", "Aventura")),
    Movie("Mortal Kombat 2", ("Fantasia", "Ação", "Aventura")),
    Movie("Extermínio: O Templo dos Ossos", ("Ficção científica", "Terror")),
    Movie("Predador: Terras Selvagens", ("Ficção científica", "Ação", "Thriller")),
    Movie("Marty Supreme", ("Drama", "Esporte")),
    Movie("O Morro dos Ventos Uivantes", ("Terror", "Drama", "Romance")),
    Movie("Truque de Mestre: O 3º Ato", ("Thriller", "Crime")),
    Movie("Vivo ou Morto: Um Mistério Knives Out", ("Comédia", "Mistério")),
    Movie("Premonição 6: Laços de Sangue", ("Terror",)),
    Movie("Moana (2026)", ("Fantasia", "Aventura", "Música", "Família")),
    Movie("Pânico 7", ("Terror", "Thriller", "Mistério")),
    Movie("Acompanhante Perfeita", ("Ficção científica", "Comédia", "Thriller")),
    Movie("Jogos Vorazes: Amanhecer na Colheita", ("Ficção científica", "Ação", "Aventura", "Drama")),
    Movie("A Empregada", ("Thriller",)),
    Movie("Masters of the Universe", ("Fantasia", "Ação", "Aventura")),
    Movie("Invocação do Mal 4: O Último Ritual", ("Terror",)),
    Movie("M3GAN 2.0", ("Ficção científica", "Comédia", "Ação", "Thriller")),
    Movie("Corra que a Polícia Vem Aí!", ("Comédia", "Ação")),
    Movie("Digger", ("Comédia", "Drama")),
    Movie("Os Caras Malvados 2", ("Animação", "Comédia", "Crime")),
    Movie("O Fim da Rua", ("Ficção científica", "Aventura")),
    Movie("The Cat in the Hat", ("Animação", "Fantasia", "Família")),
    Movie("The Drama", ("Comédia", "Drama", "Romance")),
    Movie("Socorro!", ("Terror", "Aventura")),
    Movie("O Agente Secreto", ("Drama", "Thriller", "Histórico")),
    Movie("Fjord", ("Drama",)),
    Movie("Coyote vs. Acme", ("Animação", "Fantasia", "Comédia", "Aventura")),
    Movie("Karate Kid: Legends", ("Comédia", "Ação", "Drama", "Família")),
    Movie("A Noiva!", ("Ficção científica", "Terror", "Drama", "Romance")),
    Movie("Jay Kelly", ("Comédia", "Drama")),
    Movie("As Ovelhas Detetives", ("Comédia", "Aventura", "Mistério", "Família")),
    Movie("Todo Mundo em Pânico", ("Terror", "Comédia", "Drama")),
    Movie("Clayface", ("Terror", "Ação")),
    Movie("The Invite", ("Comédia",)),
    Movie("A Voz de Hind Rajab", ("Drama",)),
    Movie("Resident Evil", ("Ficção científica", "Terror")),
    Movie("Lobisomem", ("Terror", "Thriller")),
    Movie("Nuremberg", ("Drama",)),
    Movie("Bridget Jones: Louca pelo Garoto", ("Comédia", "Romance")),
    Movie("O Macaco", ("Terror",)),
    Movie("O Contador 2", ("Ação", "Thriller")),
    Movie("Resgate Implacável", ("Ação", "Thriller")),
    Movie("Amores Materialistas", ("Comédia", "Romance")),
    Movie("Um Cabra Bom de Bola", ("Animação", "Comédia", "Aventura", "Família")),
    Movie("De Volta à Ação", ("Comédia", "Ação")),
    Movie("Drácula: Uma História de Amor Eterno", ("Terror", "Drama", "Romance")),
    Movie("O Telefone Preto 2", ("Terror", "Thriller")),
    Movie("O Esquema Fenício", ("Comédia", "Aventura", "Thriller")),
    Movie("Uma Sexta-Feira Mais Louca Ainda", ("Fantasia", "Comédia")),
    Movie("Anaconda", ("Comédia", "Ação", "Aventura")),
    Movie("Enfeitiçadas: Bem-vindos a Hexe", ("Animação", "Fantasia", "Comédia", "Drama")),
    Movie("Havoc", ("Ação", "Drama", "Thriller", "Crime")),
    Movie("Bagagem de Risco", ("Ação", "Drama", "Thriller", "Crime")),
    Movie("Five Nights at Freddy's 2", ("Terror", "Mistério")),
    Movie("O Sobrevivente", ("Ficção científica", "Ação", "Thriller")),
    Movie("Justiça Artificial", ("Ficção científica", "Thriller")),
    Movie("Nouvelle Vague", ("Drama",)),
    Movie("A Longa Marcha: Caminhe ou Morra", ("Ficção científica", "Terror", "Thriller")),
)


# Dois filmes viram vizinhos no grafo quando a similaridade de Jaccard dos
# gêneros é pelo menos 60% (ex.: 3 gêneros em comum de 5 no total).
SIMILARITY_THRESHOLD = 0.6


def _chain(*titles: str) -> Tuple[Tuple[str, str], ...]:
    """Transforma uma sequência linear de filmes em arestas (a → b)."""
    return tuple(zip(titles, titles[1:]))


# Franquias: cada aresta (a, b) significa "assistir a antes de b".
# Juntas formam um grafo direcionado acíclico (DAG).
WATCH_ORDER: Dict[str, Tuple[Tuple[str, str], ...]] = {
    "O Poderoso Chefão": _chain(
        "O Poderoso Chefão",
        "O Poderoso Chefão: Parte II",
        "O Poderoso Chefão: Parte III",
    ),
    "Star Wars": _chain(
        "Star Wars: Episódio I – A Ameaça Fantasma",
        "Star Wars: Episódio II – Ataque dos Clones",
        "Star Wars: Episódio III – A Vingança dos Sith",
        "Star Wars: Episódio IV – Uma Nova Esperança",
        "Star Wars: Episódio V – O Império Contra-Ataca",
        "Star Wars: Episódio VI – O Retorno de Jedi",
        "Star Wars: O Despertar da Força",
    ),
    "Harry Potter": _chain(
        "Harry Potter e a Pedra Filosofal",
        "Harry Potter e a Câmara Secreta",
        "Harry Potter e o Prisioneiro de Azkaban",
        "Harry Potter e o Cálice de Fogo",
        "Harry Potter e a Ordem da Fênix",
        "Harry Potter e o Enigma do Príncipe",
        "Harry Potter e as Relíquias da Morte: Parte 1",
        "Harry Potter e as Relíquias da Morte: Parte 2",
    ),
    "Terra-média": _chain(
        "O Hobbit: Uma Jornada Inesperada",
        "O Hobbit: A Desolação de Smaug",
        "O Senhor dos Anéis",
        "O Senhor dos Anéis: As Duas Torres",
        "O Senhor dos Anéis: O Retorno do Rei",
    ),
    # O MCU não é uma fila simples: vários filmes levam ao mesmo encontro,
    # por isso existe mais de uma ordem topológica válida.
    "Universo Marvel (MCU)": (
        ("Homem de Ferro", "Homem de Ferro 2"),
        ("Homem de Ferro 2", "Os Vingadores"),
        ("Thor", "Os Vingadores"),
        ("Capitão América: O Primeiro Vingador", "Os Vingadores"),
        ("Os Vingadores", "Homem de Ferro 3"),
        ("Os Vingadores", "Capitão América 2: O Soldado Invernal"),
        ("Homem de Ferro 3", "Vingadores: Era de Ultron"),
        ("Capitão América 2: O Soldado Invernal", "Vingadores: Era de Ultron"),
        ("Vingadores: Era de Ultron", "Capitão América: Guerra Civil"),
        ("Capitão América: Guerra Civil", "Pantera Negra"),
        ("Capitão América: Guerra Civil", "Homem-Aranha: De Volta ao Lar"),
        ("Thor", "Thor: Ragnarok"),
        ("Vingadores: Era de Ultron", "Thor: Ragnarok"),
        ("Os Vingadores", "Guardiões da Galáxia"),
        ("Capitão América: Guerra Civil", "Doutor Estranho"),
        ("Guardiões da Galáxia", "Vingadores: Guerra Infinita"),
        ("Doutor Estranho", "Vingadores: Guerra Infinita"),
        ("Thor: Ragnarok", "Vingadores: Guerra Infinita"),
        ("Pantera Negra", "Vingadores: Guerra Infinita"),
        ("Homem-Aranha: De Volta ao Lar", "Vingadores: Guerra Infinita"),
        ("Vingadores: Guerra Infinita", "Vingadores: Ultimato"),
        ("Vingadores: Ultimato", "Homem-Aranha: Longe de Casa"),
        ("Homem-Aranha: Longe de Casa", "Homem-Aranha: Sem Volta para Casa"),
        ("Homem-Aranha: Sem Volta para Casa", "Homem-Aranha: Um Novo Dia"),
        ("Vingadores: Ultimato", "Capitão América: Admirável Mundo Novo"),
        ("Capitão América: Admirável Mundo Novo", "Thunderbolts*"),
        ("Vingadores: Ultimato", "Quarteto Fantástico: Primeiros Passos"),
    ),
    "Toy Story": _chain("Toy Story", "Toy Story 2", "Toy Story 3", "Toy Story 4", "Toy Story 5"),
    "Piratas do Caribe": _chain(
        "Piratas do Caribe: A Maldição do Pérola Negra",
        "Piratas do Caribe: O Baú da Morte",
        "Piratas do Caribe: No Fim do Mundo",
        "Piratas do Caribe: Navegando em Águas Misteriosas",
    ),
    "Batman (Nolan)": _chain(
        "Batman Begins",
        "Batman: O Cavaleiro das Trevas",
        "Batman: O Cavaleiro das Trevas Ressurge",
    ),
    "DC (Superman)": _chain("Superman", "Supergirl"),
    "Homem-Aranha (Raimi)": _chain("Homem-Aranha", "Homem-Aranha 2"),
    "007": _chain(
        "007 Contra o Satânico Dr. No",
        "007: Cassino Royale",
        "007: Operação Skyfall",
        "007 Contra Spectre",
    ),
    "Indiana Jones": _chain(
        "Os Caçadores da Arca Perdida", "Indiana Jones e o Templo da Perdição"
    ),
    "O Exterminador do Futuro": _chain(
        "O Exterminador do Futuro", "O Exterminador do Futuro 2: O Julgamento Final"
    ),
    "De Volta para o Futuro": _chain(
        "De Volta para o Futuro", "De Volta para o Futuro: Parte II"
    ),
    "Blade Runner": _chain("Blade Runner: O Caçador de Androides", "Blade Runner 2049"),
    "Avatar": _chain("Avatar", "Avatar: O Caminho da Água", "Avatar: Fogo e Cinzas"),
    "Jurassic Park": _chain(
        "Jurassic Park: O Parque dos Dinossauros", "Jurassic World: Recomeço"
    ),
    "Jogos Vorazes": _chain("Jogos Vorazes", "Jogos Vorazes: Amanhecer na Colheita"),
    "Extermínio": _chain("Extermínio 3: A Evolução", "Extermínio: O Templo dos Ossos"),
    "A Era do Gelo": _chain("A Era do Gelo", "A Era do Gelo 2", "A Era do Gelo 3"),
    "Madagascar": _chain("Madagascar", "Madagascar 2: A Grande Escapada"),
    "Shrek": _chain("Shrek", "Shrek 2"),
    "Frozen": _chain("Frozen: Uma Aventura Congelante", "Frozen 2"),
    "Zootopia": _chain("Zootopia: Essa Cidade é o Bicho", "Zootopia 2"),
    "O Rei Leão": _chain("O Rei Leão", "Mufasa: O Rei Leão"),
    "Meu Malvado Favorito": _chain(
        "Meu Malvado Favorito", "Minions", "Minions & Monstros"
    ),
}


def genre_similarity(first: Movie, second: Movie) -> float:
    """Calcula a similaridade de Jaccard entre os gêneros de dois filmes."""
    first_genres = set(first.genres)
    second_genres = set(second.genres)
    union = first_genres | second_genres
    if not union:
        return 0.0
    return len(first_genres & second_genres) / len(union)


def shared_genres(first: Movie, second: Movie) -> Tuple[str, ...]:
    """Gêneros que os dois filmes têm em comum."""
    return tuple(sorted(set(first.genres) & set(second.genres)))


class MovieGraph:
    """Grafo não direcionado e ponderado de filmes (lista de adjacência).

    Cada nó é um filme; uma aresta liga dois filmes parecidos e o peso é a
    similaridade de Jaccard entre seus gêneros.
    """

    def __init__(self) -> None:
        self.adjacency: Dict[str, Dict[str, float]] = {}
        self.movies: Dict[str, Movie] = {}

    def add_node(self, movie: Movie) -> None:
        self.movies[movie.title] = movie
        self.adjacency.setdefault(movie.title, {})

    def add_edge(self, first: str, second: str, weight: float) -> None:
        self.adjacency[first][second] = weight
        self.adjacency[second][first] = weight

    def has_node(self, title: str) -> bool:
        return title in self.adjacency

    def has_edge(self, first: str, second: str) -> bool:
        return second in self.adjacency.get(first, {})

    def neighbors(self, title: str) -> Dict[str, float]:
        return self.adjacency.get(title, {})

    def degree(self, title: str) -> int:
        return len(self.neighbors(title))

    def nodes(self) -> List[str]:
        return list(self.adjacency)

    def edge_count(self) -> int:
        return sum(len(neighbors) for neighbors in self.adjacency.values()) // 2

    def movie(self, title: str) -> Movie:
        return self.movies[title]

    def bfs(
        self, sources: Iterable[str], max_depth: int
    ) -> Tuple[Dict[str, int], Dict[str, Optional[str]]]:
        """Busca em largura a partir de várias origens, até ``max_depth`` níveis.

        Devolve a distância de cada filme alcançado e o "pai" dele na árvore da
        BFS, que permite reconstruir o caminho até a origem.
        """
        distance: Dict[str, int] = {}
        parent: Dict[str, Optional[str]] = {}
        queue: deque = deque()
        for source in sources:
            if self.has_node(source) and source not in distance:
                distance[source] = 0
                parent[source] = None
                queue.append(source)

        while queue:
            current = queue.popleft()
            if distance[current] == max_depth:
                continue
            for neighbor in self.neighbors(current):
                if neighbor not in distance:
                    distance[neighbor] = distance[current] + 1
                    parent[neighbor] = current
                    queue.append(neighbor)
        return distance, parent

    def dfs(self, start: str, visited: Optional[Set[str]] = None) -> List[str]:
        """Busca em profundidade (recursiva) a partir de ``start``.

        Devolve os filmes na ordem em que foram visitados.
        """
        if visited is None:
            visited = set()
        order: List[str] = []

        def visit(title: str) -> None:
            visited.add(title)
            order.append(title)
            for neighbor in self.neighbors(title):
                if neighbor not in visited:
                    visit(neighbor)

        if start not in visited:
            visit(start)
        return order

    def connected_components(self) -> List[List[str]]:
        """Componentes conexas: uma DFS para cada filme ainda não visitado."""
        visited: Set[str] = set()
        components: List[List[str]] = []
        for title in self.adjacency:
            if title not in visited:
                components.append(self.dfs(title, visited))
        return components


def build_movie_graph(
    movies: Sequence[Movie], min_similarity: float = SIMILARITY_THRESHOLD
) -> MovieGraph:
    """Liga cada par de filmes cuja similaridade atinge ``min_similarity``."""
    graph = MovieGraph()
    for movie in movies:
        graph.add_node(movie)
    for index, first in enumerate(movies):
        for second in movies[index + 1 :]:
            similarity = genre_similarity(first, second)
            if similarity >= min_similarity - 1e-9:
                graph.add_edge(first.title, second.title, similarity)
    return graph


def reconstruct_path(parent: Dict[str, Optional[str]], title: str) -> Tuple[str, ...]:
    """Sobe pelos pais da BFS até a origem e devolve o caminho origem → filme."""
    path = []
    current: Optional[str] = title
    while current is not None:
        path.append(current)
        current = parent[current]
    return tuple(reversed(path))


def recommend_movies(
    graph: MovieGraph,
    favorite_titles: Iterable[str],
    limit: int = 5,
) -> List[Recommendation]:
    """Recomenda filmes com uma BFS por níveis a partir dos favoritos.

    1. BFS a partir de todos os favoritos até profundidade 2;
    2. distância 1 = vizinho direto de um favorito; distância 2 = vizinho de vizinho;
    3. ordena pela menor distância, depois pela média de similaridade com os
       favoritos e, por fim, pelo título.
    """
    if limit < 1:
        raise ValueError("O limite de recomendações deve ser maior que zero.")

    favorites = [title for title in dict.fromkeys(favorite_titles) if graph.has_node(title)]
    if not favorites:
        return []

    distance, parent = graph.bfs(favorites, max_depth=2)
    recommendations: List[Recommendation] = []
    for title, level in distance.items():
        if level == 0:
            continue
        candidate = graph.movie(title)
        connections = []
        for favorite_title in favorites:
            favorite = graph.movie(favorite_title)
            similarity = genre_similarity(favorite, candidate)
            if similarity > 0:
                connections.append(
                    (favorite_title, shared_genres(favorite, candidate), similarity)
                )
        score = sum(connection[2] for connection in connections) / len(favorites)
        recommendations.append(
            Recommendation(
                candidate,
                score,
                tuple(connections),
                level,
                reconstruct_path(parent, title),
            )
        )

    recommendations.sort(
        key=lambda result: (result.distance, -result.score, result.movie.title.casefold())
    )
    # Desempate justo: entre notas iguais, alterna os favoritos de origem do
    # caminho da BFS (rodízio), para um favorito não "roubar" todas as vagas.
    turn: Dict[Tuple[int, float, str], int] = {}
    position: Dict[str, int] = {}
    for result in recommendations:
        key = (result.distance, round(result.score, 9), result.path[0])
        position[result.movie.title] = turn.get(key, 0)
        turn[key] = position[result.movie.title] + 1
    recommendations.sort(
        key=lambda result: (
            result.distance,
            -round(result.score, 9),
            position[result.movie.title],
            result.movie.title.casefold(),
        )
    )
    return recommendations[:limit]


class DirectedGraph:
    """Grafo direcionado simples (lista de adjacência), usado para as franquias."""

    def __init__(self) -> None:
        self.adjacency: Dict[str, List[str]] = {}

    def add_node(self, node: str) -> None:
        self.adjacency.setdefault(node, [])

    def add_edge(self, source: str, target: str) -> None:
        self.add_node(source)
        self.add_node(target)
        if target not in self.adjacency[source]:
            self.adjacency[source].append(target)

    def successors(self, node: str) -> List[str]:
        return self.adjacency.get(node, [])

    def topological_sort(self, nodes: Optional[Iterable[str]] = None) -> List[str]:
        """Ordenação topológica por DFS (pós-ordem invertida).

        Usa três cores: branco (não visitado), cinza (na pilha da recursão) e
        preto (terminado). Encontrar um vizinho cinza significa que há um ciclo.
        Se ``nodes`` for informado, ordena apenas o subgrafo com esses nós.
        """
        allowed = set(self.adjacency) if nodes is None else set(nodes)
        white, gray, black = 0, 1, 2
        color = {node: white for node in allowed}
        order: List[str] = []

        def visit(node: str) -> None:
            color[node] = gray
            for target in self.successors(node):
                if target not in allowed:
                    continue
                if color[target] == gray:
                    raise ValueError(f"O grafo tem um ciclo passando por '{target}'.")
                if color[target] == white:
                    visit(target)
            color[node] = black
            order.append(node)

        for node in self.adjacency:
            if node in allowed and color[node] == white:
                visit(node)
        order.reverse()
        return order


def build_franchise_dag() -> Tuple[DirectedGraph, Dict[str, str]]:
    """Monta o DAG "assistir antes" e o mapa filme → franquia."""
    dag = DirectedGraph()
    franchise_of: Dict[str, str] = {}
    for franchise, edges in WATCH_ORDER.items():
        for before, after in edges:
            dag.add_edge(before, after)
            franchise_of[before] = franchise
            franchise_of[after] = franchise
    return dag, franchise_of


def normalize_text(text: str) -> str:
    """Remove acentos e diferença de maiúsculas para a busca."""
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(char for char in decomposed if not unicodedata.combining(char)).casefold()


def short_title(title: str, limit: int = 22) -> str:
    return title if len(title) <= limit else title[: limit - 1] + "…"


class MovieRecommenderApp:
    BACKGROUND = "#11141c"
    PANEL = "#1a1f2b"
    PANEL_LIGHT = "#222938"
    BORDER = "#30394a"
    TEXT = "#eef2f8"
    MUTED = "#a1adbf"
    ACCENT = "#8b7cff"
    GREEN = "#64d6a5"
    SEQUEL = "#f2b866"
    WARNING = "#ffca75"
    SEARCH_PLACEHOLDER = "Buscar filme…"

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("CineGraph — Recomendador de filmes")
        self.root.geometry("1120x790")
        self.root.minsize(900, 650)
        self.root.configure(bg=self.BACKGROUND)

        self.graph = build_movie_graph(MOVIES)
        self.components = sorted(self.graph.connected_components(), key=len, reverse=True)
        self.component_of = {
            title: number
            for number, component in enumerate(self.components, start=1)
            for title in component
        }
        self.franchise_dag, self.franchise_of = build_franchise_dag()

        self.selected_titles: Set[str] = set()
        self.visible_titles: List[str] = []
        self.current_favorites: List[str] = []
        self.current_recommendations: List[Recommendation] = []
        self._placeholder_active = False

        self._configure_styles()
        self._build_interface()
        self._refresh_movie_list()

    # ------------------------------------------------------------------ estilo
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
        style.configure("TNotebook", background=self.BACKGROUND, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=self.PANEL_LIGHT,
            foreground=self.MUTED,
            padding=(14, 6),
            borderwidth=0,
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.PANEL)],
            foreground=[("selected", self.TEXT)],
        )
        style.configure(
            "Dark.TCheckbutton",
            background=self.PANEL,
            foreground=self.MUTED,
            font=("Segoe UI", 9),
        )
        style.map("Dark.TCheckbutton", background=[("active", self.PANEL)])

    # --------------------------------------------------------------- interface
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
            width=310,
        )
        panel.grid(row=1, column=0, sticky="ns", padx=(0, 16))
        panel.grid_propagate(False)
        panel.grid_columnconfigure(0, weight=1)
        panel.grid_rowconfigure(4, weight=1)

        tk.Label(
            panel,
            text="Seus filmes favoritos",
            fg=self.TEXT,
            bg=self.PANEL,
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            panel,
            text="Clique nos filmes para marcar ou desmarcar.",
            fg=self.MUTED,
            bg=self.PANEL,
            font=("Segoe UI", 9),
            wraplength=270,
            justify="left",
        ).grid(row=1, column=0, sticky="w", pady=(5, 10))

        # Campo de busca com placeholder e botão para limpar.
        search_frame = tk.Frame(
            panel, bg="#131822", highlightbackground=self.BORDER, highlightthickness=1
        )
        search_frame.grid(row=2, column=0, sticky="ew")
        search_frame.grid_columnconfigure(0, weight=1)
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            bg="#131822",
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="flat",
            font=("Segoe UI", 10),
        )
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(8, 0), pady=6)
        tk.Button(
            search_frame,
            text="×",
            command=self._clear_search,
            bg="#131822",
            fg=self.MUTED,
            activebackground="#131822",
            activeforeground=self.TEXT,
            relief="flat",
            bd=0,
            font=("Segoe UI", 11, "bold"),
            cursor="hand2",
        ).grid(row=0, column=1, padx=6)
        self.search_entry.bind("<FocusIn>", self._hide_placeholder)
        self.search_entry.bind("<FocusOut>", self._show_placeholder)
        self._show_placeholder()
        self.search_var.trace_add("write", lambda *_args: self._refresh_movie_list())

        self.sequel_only_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            panel,
            text="Só filmes com sequência (◆)",
            variable=self.sequel_only_var,
            command=self._refresh_movie_list,
            style="Dark.TCheckbutton",
        ).grid(row=3, column=0, sticky="w", pady=(8, 6))

        list_frame = tk.Frame(panel, bg=self.PANEL)
        list_frame.grid(row=4, column=0, sticky="nsew")
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        self.movie_list = tk.Listbox(
            list_frame,
            selectmode=tk.MULTIPLE,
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
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.movie_list.yview)
        self.movie_list.configure(yscrollcommand=scrollbar.set)
        self.movie_list.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.movie_list.bind("<<ListboxSelect>>", self._on_list_select)

        info = tk.Frame(panel, bg=self.PANEL)
        info.grid(row=5, column=0, sticky="ew", pady=(6, 0))
        info.grid_columnconfigure(0, weight=1)
        self.counter_label = tk.Label(
            info, text="", fg=self.MUTED, bg=self.PANEL, font=("Segoe UI", 8), anchor="w"
        )
        self.counter_label.grid(row=0, column=0, sticky="w")
        tk.Button(
            info,
            text="Limpar seleção",
            command=self._clear_selection,
            bg=self.PANEL,
            fg=self.ACCENT,
            activebackground=self.PANEL,
            activeforeground=self.TEXT,
            relief="flat",
            bd=0,
            font=("Segoe UI", 8, "underline"),
            cursor="hand2",
        ).grid(row=0, column=1, sticky="e")
        tk.Label(
            info,
            text="◆ faz parte de uma franquia (tem sequência)",
            fg=self.SEQUEL,
            bg=self.PANEL,
            font=("Segoe UI", 8),
            anchor="w",
        ).grid(row=1, column=0, columnspan=2, sticky="w")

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
        self.recommend_button.grid(row=6, column=0, sticky="ew", pady=(12, 8))
        tk.Label(
            panel,
            text=f"Grafo: {len(MOVIES)} filmes, {self.graph.edge_count()} arestas "
            f"(similaridade ≥ {SIMILARITY_THRESHOLD:.0%}).\n"
            f"DFS encontrou {len(self.components)} grupos de filmes.",
            fg=self.MUTED,
            bg=self.PANEL,
            font=("Segoe UI", 8),
            justify="left",
        ).grid(row=7, column=0, sticky="w")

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
            columns=("group", "score", "reason"),
            show="tree headings",
            height=6,
        )
        self.results.heading("#0", text="Filme")
        self.results.heading("group", text="Grupo")
        self.results.heading("score", text="Afinidade")
        self.results.heading("reason", text="Conexão encontrada (BFS)")
        self.results.column("#0", width=200, minwidth=140)
        self.results.column("group", width=60, minwidth=55, anchor="center")
        self.results.column("score", width=80, minwidth=70, anchor="center")
        self.results.column("reason", width=330, minwidth=180)
        self.results.grid(row=0, column=0, sticky="ew")
        table_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.results.yview)
        self.results.configure(yscrollcommand=table_scroll.set)
        table_scroll.grid(row=0, column=1, sticky="ns")

        notebook = ttk.Notebook(content)
        notebook.grid(row=2, column=0, sticky="nsew")

        # Aba 1: grafo de similaridade.
        graph_tab = tk.Frame(notebook, bg=self.PANEL, padx=12, pady=10)
        graph_tab.grid_columnconfigure(0, weight=1)
        graph_tab.grid_rowconfigure(0, weight=1)
        self.graph_canvas = tk.Canvas(graph_tab, height=300, bg="#141923", highlightthickness=0)
        self.graph_canvas.grid(row=0, column=0, sticky="nsew")
        graph_scroll = ttk.Scrollbar(graph_tab, orient="vertical", command=self.graph_canvas.yview)
        graph_scroll.grid(row=0, column=1, sticky="ns")
        self.graph_canvas.configure(yscrollcommand=graph_scroll.set)
        self.graph_canvas.bind("<Configure>", self._redraw_graph)
        notebook.add(graph_tab, text="Grafo de similaridade")

        # Aba 2: ordem de maratona (ordenação topológica).
        marathon_tab = tk.Frame(notebook, bg=self.PANEL, padx=12, pady=10)
        marathon_tab.grid_columnconfigure(0, weight=1)
        marathon_tab.grid_rowconfigure(1, weight=1)
        tk.Label(
            marathon_tab,
            text="Ordem para assistir as franquias ligadas aos seus filmes "
            "(ordenação topológica do grafo \"assistir antes\").",
            fg=self.MUTED,
            bg=self.PANEL,
            font=("Segoe UI", 9),
            anchor="w",
        ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        self.marathon = ttk.Treeview(
            marathon_tab, columns=("step", "mark"), show="tree headings"
        )
        self.marathon.heading("#0", text="Franquia / filme")
        self.marathon.heading("step", text="Ordem")
        self.marathon.heading("mark", text="")
        self.marathon.column("#0", width=360, minwidth=200)
        self.marathon.column("step", width=60, minwidth=50, anchor="center")
        self.marathon.column("mark", width=130, minwidth=100)
        self.marathon.tag_configure("franchise", foreground=self.SEQUEL)
        self.marathon.tag_configure("favorite", foreground=self.GREEN)
        self.marathon.tag_configure("recommended", foreground=self.ACCENT)
        self.marathon.grid(row=1, column=0, sticky="nsew")
        marathon_scroll = ttk.Scrollbar(
            marathon_tab, orient="vertical", command=self.marathon.yview
        )
        self.marathon.configure(yscrollcommand=marathon_scroll.set)
        marathon_scroll.grid(row=1, column=1, sticky="ns")
        notebook.add(marathon_tab, text="Ordem de maratona")

        self.status = tk.Label(
            content,
            text="Selecione seus favoritos para ver recomendações.",
            fg=self.MUTED,
            bg=self.BACKGROUND,
            font=("Segoe UI", 9),
            anchor="w",
        )
        self.status.grid(row=3, column=0, sticky="ew", pady=(9, 0))

    # ------------------------------------------------------- busca e seleção
    def _show_placeholder(self, _event: Optional[tk.Event] = None) -> None:
        if not self.search_var.get():
            self._placeholder_active = True
            self.search_entry.configure(fg=self.MUTED)
            self.search_var.set(self.SEARCH_PLACEHOLDER)

    def _hide_placeholder(self, _event: Optional[tk.Event] = None) -> None:
        if self._placeholder_active:
            self._placeholder_active = False
            self.search_entry.configure(fg=self.TEXT)
            self.search_var.set("")

    def _clear_search(self) -> None:
        self._hide_placeholder()
        self.search_var.set("")
        self.search_entry.focus_set()

    def _search_query(self) -> str:
        if self._placeholder_active:
            return ""
        return normalize_text(self.search_var.get().strip())

    def _refresh_movie_list(self) -> None:
        """Refaz a lista aplicando a busca e o filtro de sequências."""
        if not hasattr(self, "movie_list"):
            return
        query = self._search_query()
        only_sequels = self.sequel_only_var.get()
        self.movie_list.delete(0, tk.END)
        self.visible_titles = []
        for movie in MOVIES:
            in_franchise = movie.title in self.franchise_of
            if only_sequels and not in_franchise:
                continue
            if query and query not in normalize_text(movie.title):
                continue
            index = len(self.visible_titles)
            self.visible_titles.append(movie.title)
            self.movie_list.insert(
                tk.END, f"◆ {movie.title}" if in_franchise else f"    {movie.title}"
            )
            if in_franchise:
                self.movie_list.itemconfig(index, fg=self.SEQUEL)
            if movie.title in self.selected_titles:
                self.movie_list.selection_set(index)
        self._update_counter()

    def _on_list_select(self, _event: Optional[tk.Event] = None) -> None:
        selected_indexes = set(self.movie_list.curselection())
        for index, title in enumerate(self.visible_titles):
            if index in selected_indexes:
                self.selected_titles.add(title)
            else:
                self.selected_titles.discard(title)
        self._update_counter()

    def _clear_selection(self) -> None:
        self.selected_titles.clear()
        self.movie_list.selection_clear(0, tk.END)
        self._update_counter()

    def _update_counter(self) -> None:
        self.counter_label.configure(
            text=f"Mostrando {len(self.visible_titles)} de {len(MOVIES)} · "
            f"{len(self.selected_titles)} selecionado(s)"
        )

    # ---------------------------------------------------------- recomendações
    def _update_recommendations(self) -> None:
        selected = [movie.title for movie in MOVIES if movie.title in self.selected_titles]
        for row_id in self.results.get_children():
            self.results.delete(row_id)
        if not selected:
            self.current_favorites = []
            self.current_recommendations = []
            self._draw_empty_graph()
            self._update_marathon()
            self.status.configure(text="Selecione pelo menos um filme favorito.", fg=self.WARNING)
            return

        self.current_favorites = selected
        self.current_recommendations = recommend_movies(self.graph, selected, limit=5)
        for item in self.current_recommendations:
            self.results.insert(
                "",
                tk.END,
                text=item.movie.title,
                values=(
                    self.component_of[item.movie.title],
                    f"{item.score:.0%}",
                    self._describe_connection(item),
                ),
            )

        favorite_groups = {self.component_of[title] for title in selected}
        groups_text = (
            f"A base tem {len(self.components)} grupos (DFS); seus favoritos estão em "
            f"{len(favorite_groups)} deles."
        )
        if self.current_recommendations:
            self.status.configure(
                text=f"{len(self.current_recommendations)} recomendações por níveis da BFS. "
                + groups_text,
                fg=self.GREEN,
            )
        else:
            self.status.configure(
                text="Seus favoritos não têm vizinhos no grafo "
                f"(similaridade ≥ {SIMILARITY_THRESHOLD:.0%}). " + groups_text,
                fg=self.WARNING,
            )
        self._draw_graph()
        self._update_marathon()

    def _describe_connection(self, item: Recommendation) -> str:
        genres = sorted({genre for connection in item.reasons for genre in connection[1]})
        genres_text = ("Gêneros: " + ", ".join(genres)) if genres else ""
        if item.distance == 1:
            neighbors = [
                title
                for title in self.current_favorites
                if self.graph.has_edge(title, item.movie.title)
            ]
            text = "Vizinho direto de " + ", ".join(short_title(t) for t in neighbors)
        else:
            text = "Caminho: " + " → ".join(short_title(t, 18) for t in item.path)
        return text + (" • " + genres_text if genres_text else "")

    def _update_marathon(self) -> None:
        """Preenche a aba de maratona com a ordem topológica de cada franquia."""
        tree = self.marathon
        for row_id in tree.get_children():
            tree.delete(row_id)
        favorites = set(self.current_favorites)
        recommended = {item.movie.title for item in self.current_recommendations}
        related = self.current_favorites + [
            item.movie.title for item in self.current_recommendations
        ]
        franchises = list(
            dict.fromkeys(self.franchise_of[t] for t in related if t in self.franchise_of)
        )
        if not franchises:
            message = (
                "Nenhuma franquia entre seus favoritos e recomendações."
                if related
                else "Escolha favoritos para ver a ordem de maratona."
            )
            tree.insert("", tk.END, text=message)
            return

        for franchise in franchises:
            members = {title for edge in WATCH_ORDER[franchise] for title in edge}
            order = self.franchise_dag.topological_sort(members)
            parent = tree.insert(
                "",
                tk.END,
                text=franchise,
                values=("", f"{len(order)} filmes"),
                open=True,
                tags=("franchise",),
            )
            for step, title in enumerate(order, start=1):
                if title in favorites:
                    mark, tags = "★ favorito", ("favorite",)
                elif title in recommended:
                    mark, tags = "◆ recomendado", ("recommended",)
                else:
                    mark, tags = "", ()
                tree.insert(parent, tk.END, text=title, values=(step, mark), tags=tags)

    # ------------------------------------------------------------------ grafo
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
            left_x, 16, text="FAVORITOS", fill=self.GREEN, anchor="w",
            font=("Segoe UI", 8, "bold"),
        )
        canvas.create_text(
            right_x, 16, text="RECOMENDAÇÕES", fill=self.ACCENT, anchor="w",
            font=("Segoe UI", 8, "bold"),
        )

        for index, title in enumerate(favorites):
            favorite_positions[title] = (left_x, top + index * row_gap)
        for index, item in enumerate(recommendations):
            recommendation_positions[item.movie.title] = (right_x, top + index * row_gap)

        edge_labels: List[Tuple[float, float, str]] = []
        for item in recommendations:
            rec_title = item.movie.title
            rec_x, rec_y = recommendation_positions[rec_title]
            if item.distance == 1:
                # Arestas reais do grafo entre o favorito e a recomendação.
                edges = [
                    (title, self.graph.neighbors(title)[rec_title], None)
                    for title in favorites
                    if self.graph.has_edge(title, rec_title)
                ]
            else:
                # Distância 2: liga à origem do caminho da BFS, indicando o intermediário.
                edges = [(item.path[0], None, item.path[1])]
            for favorite_title, weight, via in edges:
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
                    width=1 + (weight or 0.3) * 4,
                    dash=(5, 3) if via else None,
                )
                label = f"{weight:.0%}" if via is None else f"via {short_title(via, 18)}"
                edge_labels.append(((start_x + end_x) / 2, (start_y + end_y) / 2, label))

        for x, y, text in edge_labels:
            self._draw_edge_label(x, y, text)

        for title, (x, y) in favorite_positions.items():
            self._draw_node(x, y, card_width, node_height, title, self.GREEN)
        for title, (x, y) in recommendation_positions.items():
            self._draw_node(x, y, card_width, node_height, title, self.ACCENT)

        needed_height = top + max(len(favorites), len(recommendations)) * row_gap + 18
        canvas.configure(scrollregion=(0, 0, width, max(needed_height, height)))

    def _draw_edge_label(self, x: float, y: float, text: str) -> None:
        canvas = self.graph_canvas
        label = canvas.create_text(x, y, text=text, fill=self.TEXT, font=("Segoe UI", 7, "bold"))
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
        canvas.create_rectangle(x, y, x + width, y + height, fill="#222938", outline=color, width=1)
        canvas.create_oval(x + 8, y + 11, x + 16, y + 19, fill=color, outline=color)
        max_chars = max(13, int((width - 34) / 7))
        label = title if len(title) <= max_chars else title[: max_chars - 1] + "…"
        canvas.create_text(
            x + 23, y + height / 2, text=label, fill=self.TEXT, anchor="w",
            font=("Segoe UI", 8),
        )


def main() -> None:
    root = tk.Tk()
    MovieRecommenderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
